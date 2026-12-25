import type { FieldError, LeaveType, NewLeaveRequest } from "./contract.ts";

const FIELDS = new Set(["type", "startDate", "endDate", "reason"]);

export type Validated =
  | { ok: true; value: NewLeaveRequest }
  | { ok: false; errors: FieldError[] };

/** Trả mọi lỗi trong một lần, để người dùng không phải sửa từng trường rồi gửi lại. */
export function validateNewLeaveRequest(body: unknown): Validated {
  if (typeof body !== "object" || body === null || Array.isArray(body)) {
    return { ok: false, errors: [error("", "invalid", "Cần một object JSON")] };
  }
  const input = body as Record<string, unknown>;
  const errors: FieldError[] = [];

  for (const name of Object.keys(input)) {
    if (!FIELDS.has(name)) {
      errors.push(error("/" + escapePointer(name), "unknown_field", "Trường không được hỗ trợ"));
    }
  }
  for (const name of ["type", "startDate", "endDate"]) {
    if (input[name] === undefined) errors.push(error("/" + name, "required", "Bắt buộc"));
  }
  if (input.type !== undefined && !isLeaveType(input.type)) {
    errors.push(error("/type", "invalid", "Chọn annual hoặc sick"));
  }
  for (const name of ["startDate", "endDate"]) {
    if (input[name] !== undefined && !isDate(input[name])) {
      errors.push(error("/" + name, "invalid", "Cần ngày có thật, dạng YYYY-MM-DD"));
    }
  }
  // Dạng YYYY-MM-DD so sánh chuỗi cho cùng kết quả với so sánh ngày.
  if (isDate(input.startDate) && isDate(input.endDate) && input.endDate < input.startDate) {
    errors.push(
      error("/endDate", "before_start", "Ngày kết thúc phải từ ngày bắt đầu trở đi"),
    );
  }
  const reason = input.reason ?? null;
  if (reason !== null && typeof reason !== "string") {
    errors.push(error("/reason", "invalid", "Cần chuỗi hoặc null"));
  } else if (reason?.includes("\0")) {
    // PostgreSQL không lưu được ký tự này. Báo ở đây thay vì để thành lỗi 500.
    errors.push(error("/reason", "invalid", "Có ký tự không hỗ trợ"));
  } else if (reason !== null && [...reason].length > 500) {
    errors.push(error("/reason", "too_long", "Tối đa 500 ký tự"));
  }

  if (errors.length > 0) return { ok: false, errors };
  return {
    ok: true,
    value: {
      type: input.type as LeaveType,
      startDate: input.startDate as string,
      endDate: input.endDate as string,
      reason: reason as string | null,
    },
  };
}

function isLeaveType(value: unknown): value is LeaveType {
  return value === "annual" || value === "sick";
}

function isDate(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  // Đổi ngược lại để loại ngày không có thật, như 2030-02-30.
  const date = new Date(value + "T00:00:00Z");
  return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value;
}

function escapePointer(name: string): string {
  return name.replaceAll("~", "~0").replaceAll("/", "~1");
}

function error(pointer: string, code: FieldError["code"], message: string): FieldError {
  return { pointer, code, message };
}
