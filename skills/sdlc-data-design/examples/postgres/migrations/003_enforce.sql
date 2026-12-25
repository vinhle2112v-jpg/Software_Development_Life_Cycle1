-- Bước 4, bắt buộc có giá trị. Chỉ chạy khi backfill báo missing = 0.
-- Quay lui: ALTER COLUMN department_id DROP NOT NULL.
-- Nếu bước VALIDATE báo lỗi: DROP CONSTRAINT leave_department_present, bổ sung dữ liệu rồi chạy lại.

-- NOT VALID: dòng mới bị kiểm tra ngay, dòng cũ chưa quét, nên chỉ khóa rất ngắn.
BEGIN;
SET LOCAL lock_timeout = '2s';
ALTER TABLE leave_requests
  ADD CONSTRAINT leave_department_present CHECK (department_id IS NOT NULL) NOT VALID;
COMMIT;

-- Quét dòng cũ trong khi người dùng vẫn đọc và ghi được.
ALTER TABLE leave_requests VALIDATE CONSTRAINT leave_department_present;

-- PostgreSQL 12 trở lên dựa vào ràng buộc vừa kiểm tra nên không quét lại bảng.
BEGIN;
SET LOCAL lock_timeout = '2s';
ALTER TABLE leave_requests ALTER COLUMN department_id SET NOT NULL;
ALTER TABLE leave_requests DROP CONSTRAINT leave_department_present;
COMMIT;
