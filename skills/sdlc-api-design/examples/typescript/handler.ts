import type {
  FieldError,
  LeaveRequest,
  LeaveRequestPage,
  LeaveStatus,
  NewLeaveRequest,
  Problem,
  ProblemCode,
} from "./contract.ts";
import type { LeaveStore, Position } from "./store.ts";
import { validateNewLeaveRequest } from "./validate.ts";

const BASE = "/v1/leave-requests";
const STATUSES: readonly string[] = ["pending", "approved", "rejected", "cancelled"];

const PROBLEMS: Record<ProblemCode, [status: number, title: string]> = {
  malformed_json: [400, "Nội dung không phải JSON hợp lệ"],
  invalid_parameter: [400, "Tham số không hợp lệ"],
  invalid_cursor: [400, "Cursor không hợp lệ, hãy đọc lại từ trang đầu"],
  idempotency_key_required: [400, "Cần Idempotency-Key từ 8 đến 100 ký tự"],
  unauthenticated: [401, "Cần đăng nhập"],
  not_found: [404, "Không tìm thấy"],
  not_cancellable: [409, "Đơn đã được xử lý nên không hủy được"],
  version_mismatch: [412, "Đơn đã thay đổi, hãy tải lại"],
  unsupported_media_type: [415, "Cần Content-Type application/json"],
  validation_failed: [422, "Dữ liệu chưa hợp lệ"],
  idempotency_key_reused: [422, "Khóa đã dùng cho nội dung khác"],
  if_match_required: [428, "Cần If-Match"],
  internal_error: [500, "Lỗi hệ thống"],
};

class ApiError extends Error {
  readonly code: ProblemCode;
  readonly errors: FieldError[] | undefined;
  constructor(code: ProblemCode, errors?: FieldError[]) {
    super(code);
    this.code = code;
    this.errors = errors;
  }
}

export interface Dependencies {
  store: LeaveStore;
  /** Trả ID người dùng đã xác thực, hoặc null. Không lấy ID từ nội dung yêu cầu. */
  authenticate(request: Request): Promise<string | null>;
  logError(requestId: string, error: unknown): void;
}

/** Dùng Request và Response chuẩn Web, nên gắn được vào nhiều framework. */
export function createHandler(deps: Dependencies) {
  return async (request: Request): Promise<Response> => {
    const requestId = crypto.randomUUID();
    try {
      const owner = await deps.authenticate(request);
      if (owner === null) throw new ApiError("unauthenticated");
      return await route(request, owner, deps.store);
    } catch (error) {
      if (error instanceof ApiError) return problem(error.code, requestId, error.errors);
      // Chi tiết chỉ nằm trong log. Client nhận mã tra cứu.
      deps.logError(requestId, error);
      return problem("internal_error", requestId);
    }
  };
}

async function route(request: Request, owner: string, store: LeaveStore): Promise<Response> {
  const url = new URL(request.url);
  if (url.pathname === BASE) {
    if (request.method === "POST") return create(request, owner, store);
    if (request.method === "GET") return list(url.searchParams, owner, store);
  }
  const match = /^\/v1\/leave-requests\/([^/]+)(\/cancel)?$/.exec(url.pathname);
  if (match) {
    const id = match[1]!;
    if (!match[2] && request.method === "GET") {
      const found = await store.find(owner, id);
      if (!found) throw new ApiError("not_found");
      return resource(found, 200);
    }
    if (match[2] && request.method === "POST") return cancel(request, id, owner, store);
  }
  throw new ApiError("not_found");
}

async function create(request: Request, owner: string, store: LeaveStore): Promise<Response> {
  const key = request.headers.get("Idempotency-Key") ?? "";
  if (key.length < 8 || key.length > 100) throw new ApiError("idempotency_key_required");
  const mediaType = (request.headers.get("Content-Type") ?? "").split(";")[0]!;
  if (mediaType.trim().toLowerCase() !== "application/json") {
    throw new ApiError("unsupported_media_type");
  }
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    throw new ApiError("malformed_json");
  }
  const checked = validateNewLeaveRequest(body);
  if (!checked.ok) throw new ApiError("validation_failed", checked.errors);

  const result = await store.create(owner, key, fingerprint(checked.value), checked.value);
  if (result.kind === "key_reused") throw new ApiError("idempotency_key_reused");
  return resource(result.request, 201, { Location: `${BASE}/${result.request.id}` });
}

async function list(
  query: URLSearchParams,
  owner: string,
  store: LeaveStore,
): Promise<Response> {
  const status = query.get("status");
  if (status !== null && !STATUSES.includes(status)) throw new ApiError("invalid_parameter");
  const rawLimit = query.get("limit") ?? "20";
  const limit = /^\d{1,3}$/.test(rawLimit) ? Number(rawLimit) : 0;
  if (limit < 1 || limit > 100) throw new ApiError("invalid_parameter");
  const cursor = query.get("cursor");
  const after = cursor === null ? null : decodeCursor(cursor, status);

  // Lấy dư một dòng để biết còn trang sau mà không cần đếm.
  const rows = await store.list(owner, status as LeaveStatus | null, after, limit + 1);
  const items = rows.slice(0, limit);
  const last = items.at(-1);
  const page: LeaveRequestPage = {
    items,
    nextCursor: rows.length > limit && last ? encodeCursor(last, status) : null,
  };
  return Response.json(page);
}

async function cancel(
  request: Request,
  id: string,
  owner: string,
  store: LeaveStore,
): Promise<Response> {
  const tag = request.headers.get("If-Match");
  if (tag === null) throw new ApiError("if_match_required");
  // ETag lạ được coi là phiên bản cũ. Số 0 không bao giờ là phiên bản thật.
  const version = Number(/^"v(\d{1,9})"$/.exec(tag)?.[1] ?? 0);
  const result = await store.cancel(owner, id, version);
  if (result.kind !== "cancelled") throw new ApiError(result.kind);
  return resource(result.request, 200);
}

function resource(
  request: LeaveRequest,
  status: number,
  headers: Record<string, string> = {},
): Response {
  return Response.json(request, {
    status,
    headers: { ...headers, ETag: `"v${request.version}"` },
  });
}

function problem(code: ProblemCode, requestId: string, errors?: FieldError[]): Response {
  const [status, title] = PROBLEMS[code];
  const body: Problem = {
    type: `https://api.example.com/problems/${code}`,
    title,
    status,
    code,
    requestId,
    ...(errors ? { errors } : {}),
  };
  const headers: Record<string, string> = { "Content-Type": "application/problem+json" };
  if (status === 401) headers["WWW-Authenticate"] = "Bearer";
  return new Response(JSON.stringify(body), { status, headers });
}

/** Tính từ dữ liệu đã kiểm tra, nên thứ tự trường trong JSON không ảnh hưởng. */
function fingerprint(input: NewLeaveRequest): string {
  return JSON.stringify([input.type, input.startDate, input.endDate, input.reason]);
}

/**
 * Cursor gắn với bộ lọc để không dùng nhầm. Không cần ký, vì dữ liệu luôn được
 * lọc theo người gọi, sửa cursor không mở thêm quyền nào.
 */
function encodeCursor(last: Position, status: string | null): string {
  return Buffer.from(JSON.stringify([last.createdAt, last.id, status])).toString("base64url");
}

function isTimestamp(value: string): boolean {
  const date = new Date(value);
  return !Number.isNaN(date.getTime()) && date.toISOString() === value;
}

function decodeCursor(cursor: string, status: string | null): Position {
  let parts: unknown;
  try {
    parts = JSON.parse(Buffer.from(cursor, "base64url").toString("utf8"));
  } catch {
    throw new ApiError("invalid_cursor");
  }
  if (Array.isArray(parts) && parts.length === 3 && parts[2] === status) {
    const [createdAt, id] = parts;
    if (
      typeof createdAt === "string" &&
      typeof id === "string" &&
      isTimestamp(createdAt)
    ) {
      return { createdAt, id };
    }
  }
  throw new ApiError("invalid_cursor");
}
