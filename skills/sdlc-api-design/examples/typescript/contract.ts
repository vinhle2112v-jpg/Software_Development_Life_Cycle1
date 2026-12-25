// Kiểu dữ liệu của ../openapi.yaml. Trong dự án thật, sinh tệp này từ hợp đồng
// (ví dụ bằng openapi-typescript) thay vì viết tay, để không có bản mô tả thứ hai.

export type LeaveType = "annual" | "sick";
export type LeaveStatus = "pending" | "approved" | "rejected" | "cancelled";

export interface NewLeaveRequest {
  type: LeaveType;
  startDate: string;
  endDate: string;
  reason: string | null;
}

export interface LeaveRequest extends NewLeaveRequest {
  id: string;
  status: LeaveStatus;
  version: number;
  createdAt: string;
}

export interface LeaveRequestPage {
  items: LeaveRequest[];
  nextCursor: string | null;
}

export interface FieldError {
  pointer: string;
  code: "required" | "invalid" | "too_long" | "unknown_field" | "before_start";
  message: string;
}

export type ProblemCode =
  | "malformed_json"
  | "invalid_parameter"
  | "invalid_cursor"
  | "idempotency_key_required"
  | "unauthenticated"
  | "not_found"
  | "not_cancellable"
  | "version_mismatch"
  | "unsupported_media_type"
  | "validation_failed"
  | "idempotency_key_reused"
  | "if_match_required"
  | "internal_error";

export interface Problem {
  type: string;
  title: string;
  status: number;
  code: ProblemCode;
  requestId: string;
  errors?: FieldError[];
}
