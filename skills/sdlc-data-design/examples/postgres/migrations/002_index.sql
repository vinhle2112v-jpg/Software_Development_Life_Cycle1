-- Bước 3, tạo chỉ mục sau khi điền dữ liệu. Tệp này phải chạy NGOÀI giao dịch.
-- CONCURRENTLY không chặn ghi nhưng chạy lâu hơn.
-- Nếu bị ngắt, chỉ mục còn lại ở trạng thái INVALID: DROP INDEX CONCURRENTLY rồi chạy lại.
-- Không dùng IF NOT EXISTS, vì nó sẽ bỏ qua cả chỉ mục INVALID.
CREATE INDEX CONCURRENTLY leave_requests_department
  ON leave_requests (department_id, created_at DESC, id DESC);
