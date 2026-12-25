-- Mục tiêu: thêm department_id bắt buộc vào leave_requests khi hệ thống đang chạy.
-- Bước 1, mở rộng. Cột cho phép null nên bản ứng dụng cũ vẫn ghi được.
-- Quay lui: DROP COLUMN, chưa mất dữ liệu gốc.
BEGIN;
-- Lệnh này cần khóa toàn bảng trong chốc lát. Không lấy được khóa sau 2 giây thì
-- bỏ cuộc và thử lại sau, thay vì làm mọi truy vấn khác phải xếp hàng phía sau.
SET LOCAL lock_timeout = '2s';
ALTER TABLE leave_requests ADD COLUMN department_id text;
COMMIT;
-- Tiếp theo: phát hành bản ứng dụng ghi department_id cho mọi đơn mới, chờ bản cũ
-- dừng hẳn, rồi mới chạy ../backfill.ts.
