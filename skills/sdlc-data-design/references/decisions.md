# Bảng quyết định cho dữ liệu

Mở đúng bảng đang cần. Quy ước đã duyệt của dự án luôn được ưu tiên. Phần khóa bảng viết theo PostgreSQL, database khác cần kiểm tra lại.

## Kiểu dữ liệu

| Dữ liệu | Gợi ý | Tránh |
|---|---|---|
| Tiền | Số nguyên theo đơn vị nhỏ nhất, hoặc `numeric` có độ chính xác cố định, kèm mã tiền tệ | Số thực |
| Thời điểm đã xảy ra | `timestamptz` | Thời gian không có múi giờ |
| Ngày theo lịch, như ngày nghỉ | `date` | Đổi thành thời điểm lúc nửa đêm |
| Lịch hẹn trong tương lai | Giờ địa phương kèm tên múi giờ | Chỉ lưu UTC, vì luật múi giờ có thể đổi |
| ID | `uuid` hoặc `bigint` tự tăng | Email, số điện thoại hoặc mã có thể đổi |
| Trạng thái | Chuỗi có CHECK, hoặc bảng danh mục | Số không có chú thích |
| Dữ liệu linh hoạt | `jsonb` cho phần không lọc và không ràng buộc | Đưa cả bản ghi vào `jsonb` để khỏi thiết kế |

## Chặn vi phạm ở đâu

| Điều luôn phải đúng | Nơi chặn |
|---|---|
| Một trường có giá trị hợp lệ | NOT NULL, CHECK |
| Không trùng | Ràng buộc duy nhất, có thể kèm điều kiện |
| Trỏ tới bản ghi có thật | Khóa ngoại |
| Khoảng thời gian không chồng nhau | Ràng buộc loại trừ (EXCLUDE) |
| Tổng nhiều dòng phải khớp | Giao dịch có khóa dòng cha, hoặc Serializable kèm thử lại |
| Liên quan hệ thống khác | Đối soát định kỳ. Database không bảo đảm được |

## Chống ghi đè

| Tình huống | Cách làm | Cái giá |
|---|---|---|
| Đổi một dòng theo trạng thái cũ | `UPDATE ... WHERE status = ...`, xét số dòng đã đổi | Không |
| Người dùng sửa biểu mẫu trong thời gian dài | Cột phiên bản | Người dùng phải xử lý xung đột |
| Nhiều bước trong một giao dịch, hay tranh chấp | `SELECT ... FOR UPDATE`, khóa theo thứ tự thống nhất | Phải chờ, có thể deadlock |
| Điều kiện trải trên nhiều dòng | Serializable | Phải chạy lại cả giao dịch khi bị từ chối |

## Đổi cấu trúc khi đang chạy

| Thay đổi | Cách an toàn |
|---|---|
| Thêm cột tùy chọn | Một bước. Vẫn cần khóa ngắn, nên đặt `lock_timeout` |
| Thêm cột bắt buộc | Cho phép null, ghi giá trị mới, điền theo lô, kiểm tra, rồi bắt buộc |
| Đổi tên hoặc đổi kiểu cột | Thêm cột mới, ghi cả hai, điền, đối chiếu, chuyển đọc, bỏ cột cũ |
| Bỏ cột | Ngừng đọc và ghi ở mọi bản đang chạy trước, xóa ở lần phát hành sau |
| Thêm chỉ mục | `CREATE INDEX CONCURRENTLY`, ngoài giao dịch |
| Thêm khóa ngoại hoặc CHECK | `NOT VALID`, rồi `VALIDATE CONSTRAINT` |
| Sửa nhiều dòng | Theo lô, đi theo khóa chính, dừng và chạy lại được |

Bước quay lui bằng cách đảo schema không lấy lại dữ liệu đã xóa. Với bước không đảo ngược được, ghi rõ và xin duyệt.

## Xóa dữ liệu

| Nhu cầu | Cách làm |
|---|---|
| Người dùng có thể đổi ý | Đánh dấu đã xóa, có thời hạn, mọi truy vấn phải lọc |
| Nghĩa vụ xóa dữ liệu cá nhân | Xóa thật hoặc ẩn danh, tính cả log, bản sao và bảng phụ |
| Phải giữ theo quy định | Giữ phần tối thiểu, tách quyền đọc, ghi căn cứ và ngày hết hạn |
