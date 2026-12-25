import type { LeaveRequest, LeaveStatus, NewLeaveRequest } from "./contract.ts";

export interface Position {
  createdAt: string;
  id: string;
}

export type CreateResult =
  | { kind: "saved"; request: LeaveRequest }
  | { kind: "key_reused" };

export type CancelResult =
  | { kind: "cancelled"; request: LeaveRequest }
  | { kind: "not_found" | "not_cancellable" | "version_mismatch" };

/** Mọi hàm nhận owner, nên không thể quên lọc theo người gọi. */
export interface LeaveStore {
  /**
   * Khóa và đơn phải được ghi trong cùng một giao dịch, với ràng buộc duy nhất
   * trên (owner, key). Hai lời gọi cùng lúc chỉ tạo một đơn.
   */
  create(
    owner: string,
    key: string,
    fingerprint: string,
    input: NewLeaveRequest,
  ): Promise<CreateResult>;
  find(owner: string, id: string): Promise<LeaveRequest | null>;
  /** Sắp theo createdAt giảm dần, rồi id giảm dần. Chỉ mục phải khớp thứ tự này. */
  list(
    owner: string,
    status: LeaveStatus | null,
    after: Position | null,
    limit: number,
  ): Promise<LeaveRequest[]>;
  /** Kiểm tra và cập nhật phải là một thao tác nguyên tử, không đọc rồi mới ghi. */
  cancel(owner: string, id: string, version: number): Promise<CancelResult>;
}

/**
 * Chỉ dùng cho ví dụ và test: mất dữ liệu khi khởi động lại và không dùng chung
 * giữa các tiến trình. Các hàm không có await ở giữa nên chạy trọn vẹn một lần.
 */
export class MemoryLeaveStore implements LeaveStore {
  readonly #rows = new Map<string, { owner: string; request: LeaveRequest }>();
  readonly #keys = new Map<string, { fingerprint: string; request: LeaveRequest }>();
  readonly #now: () => Date;
  readonly #newId: () => string;

  constructor(now = () => new Date(), newId = () => crypto.randomUUID() as string) {
    this.#now = now;
    this.#newId = newId;
  }

  async create(
    owner: string,
    key: string,
    fingerprint: string,
    input: NewLeaveRequest,
  ): Promise<CreateResult> {
    const scoped = JSON.stringify([owner, key]);
    const previous = this.#keys.get(scoped);
    if (previous) {
      return previous.fingerprint === fingerprint
        ? { kind: "saved", request: previous.request }
        : { kind: "key_reused" };
    }
    const request: LeaveRequest = {
      ...input,
      id: this.#newId(),
      status: "pending",
      version: 1,
      createdAt: this.#now().toISOString(),
    };
    this.#rows.set(request.id, { owner, request });
    this.#keys.set(scoped, { fingerprint, request });
    return { kind: "saved", request };
  }

  async find(owner: string, id: string): Promise<LeaveRequest | null> {
    const row = this.#rows.get(id);
    return row?.owner === owner ? row.request : null;
  }

  async list(
    owner: string,
    status: LeaveStatus | null,
    after: Position | null,
    limit: number,
  ): Promise<LeaveRequest[]> {
    return [...this.#rows.values()]
      .filter((row) => row.owner === owner)
      .map((row) => row.request)
      .filter((request) => status === null || request.status === status)
      .sort(newestFirst)
      .filter((request) => after === null || newestFirst(after, request) < 0)
      .slice(0, limit);
  }

  async cancel(owner: string, id: string, version: number): Promise<CancelResult> {
    const row = this.#rows.get(id);
    if (row?.owner !== owner) return { kind: "not_found" };
    // Đã ở trạng thái đích: trả kết quả hiện tại để client gửi lại an toàn.
    if (row.request.status === "cancelled") {
      return { kind: "cancelled", request: row.request };
    }
    if (row.request.version !== version) return { kind: "version_mismatch" };
    if (row.request.status !== "pending") return { kind: "not_cancellable" };
    row.request = { ...row.request, status: "cancelled", version: version + 1 };
    return { kind: "cancelled", request: row.request };
  }

  /** Chỉ cho test: giả lập việc quản lý duyệt đơn. */
  approve(id: string): void {
    const row = this.#rows.get(id);
    if (!row) throw new Error("unknown id");
    row.request = {
      ...row.request,
      status: "approved",
      version: row.request.version + 1,
    };
  }
}

function newestFirst(a: Position, b: Position): number {
  if (a.createdAt !== b.createdAt) return a.createdAt > b.createdAt ? -1 : 1;
  if (a.id !== b.id) return a.id > b.id ? -1 : 1;
  return 0;
}
