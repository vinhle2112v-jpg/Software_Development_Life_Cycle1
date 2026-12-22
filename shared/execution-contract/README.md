# Execution Contract 1.0

Mỗi object do lệnh executions tạo từ start và lịch sử, không phải file cần sửa bằng tay. execution_id duy nhất trong plan_checksum. attempt đếm lần nhận của cùng task, gồm cả resume. before và after là SHA-256 của manifest đường dẫn, băm nội dung và mode. after có thể null nếu chưa chụp mốc sau thay đổi. changes chứa ID các mốc chụp. event_refs nối về history gồm task, input, actor, at và các chuyển trạng thái. evidence chứa ID phiên verify, nối với khóa phép kiểm bằng dấu /. usage chỉ chứa phần đã báo, không tự ước lượng giá trị còn thiếu. status là kết quả lần thực thi, trạng thái task hiện tại xem status kể cả sau reopen. Không dùng bản ghi cũ cho lần mới.

Tra task trong baseline theo plan_checksum và task_id để lấy refs, artifacts, ràng buộc, điều kiện, ngân sách. Mỗi skill có output nghiệp vụ riêng và có thể liên kết execution_ref. Mẫu dùng dữ liệu mô phỏng. Dùng JSON Schema Draft 2020-12 khi tích hợp validator ngoài.
