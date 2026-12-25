# Bảng quyết định cho API

Mở đúng bảng đang cần. Quy ước đã duyệt của dự án luôn được ưu tiên hơn gợi ý ở đây.

## Giao thức

| Dấu hiệu | Gợi ý | Cái giá |
|---|---|---|
| Nhiều loại client, cần cache hoặc công khai | REST | Có thể cần nhiều lượt gọi cho một màn hình |
| Dịch vụ nội bộ, kiểu chặt, cần streaming | gRPC | Trình duyệt cần lớp chuyển đổi |
| Nhiều màn hình cần tập trường rất khác nhau | GraphQL | Phải giới hạn chi phí truy vấn và kiểm tra quyền từng trường |
| Bên nhận không cần phản hồi ngay | Event | Phải xử lý nhận trùng, sai thứ tự và đến muộn |

## Mã trạng thái

| Tình huống | Mã | Ghi chú |
|---|---|---|
| Đọc hoặc sửa thành công, có nội dung | 200 | |
| Tạo xong | 201 | Kèm `Location` |
| Đã nhận, sẽ xử lý sau | 202 | Kèm nơi xem tiến độ |
| Thành công, không có nội dung | 204 | |
| Sai cú pháp, thiếu header, cursor hỏng | 400 | Client phải sửa cách gọi |
| Chưa xác thực | 401 | Kèm `WWW-Authenticate` |
| Đã xác thực, không đủ quyền | 403 | Dùng khi việc tài nguyên tồn tại không phải thông tin nhạy cảm |
| Không tồn tại, hoặc không được biết là tồn tại | 404 | Hai trường hợp phải trả giống hệt nhau |
| Trạng thái hiện tại không cho phép | 409 | Ví dụ hủy đơn đã duyệt |
| Phiên bản trong `If-Match` đã cũ | 412 | Client tải lại rồi quyết định |
| Đúng cú pháp nhưng sai nội dung | 422 | Chỉ rõ từng trường |
| Thiếu `If-Match` khi bắt buộc | 428 | |
| Vượt giới hạn tần suất | 429 | Kèm `Retry-After` |
| Lỗi ngoài dự kiến | 500 | Chỉ trả mã tra cứu, ghi chi tiết ở log |
| Tạm quá tải hoặc bảo trì | 503 | Kèm `Retry-After` nếu biết |

Một số dự án dùng 400 cho mọi lỗi dữ liệu vào. Cả hai cách đều được, miễn thống nhất.

## Dạng lỗi

Dùng Problem Details (`application/problem+json`, [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)) cho API mới. Client dựa vào `code`, không dựa vào câu chữ trong `detail`. Đổi hoặc bỏ `code` là thay đổi phá vỡ.

## Phân trang

| Dấu hiệu | Gợi ý | Cái giá |
|---|---|---|
| Danh sách nhỏ, cần nhảy tới trang N | Offset | Chậm khi offset lớn, lệch dòng khi dữ liệu thay đổi |
| Danh sách lớn, cuộn liên tục, API công khai | Cursor | Không nhảy trang, đổi bộ lọc phải bắt đầu lại |

Với cursor, sắp theo trường chính rồi tới ID. Lấy dư một dòng để biết còn trang sau. Chỉ trả tổng số khi bên gọi cần, vì đếm có thể tốn kém.

## Gửi lại và sửa đồng thời

| Thao tác | Cách bảo vệ |
|---|---|
| Đọc | Gửi lại được, không cần thêm gì |
| Tạo mới | `Idempotency-Key`, hoặc khóa nghiệp vụ duy nhất nếu có |
| Sửa dữ liệu | `If-Match` với ETag hoặc số phiên bản |
| Chuyển trạng thái | Cập nhật có điều kiện theo trạng thái cũ, đã ở trạng thái đích thì trả kết quả hiện tại |
| Gọi hệ thống ngoài, như thanh toán | Ghi ý định trước, gửi khóa sang bên kia, đối soát khi không rõ kết quả |

Khóa gửi lại gắn với người gọi và operation. Lưu khóa và dữ liệu trong cùng một giao dịch. Chốt thời hạn giữ khóa dài hơn thời gian client còn thử lại.

## Thay đổi nào phá vỡ tương thích

| Thường an toàn | Cần duyệt | Phá vỡ |
|---|---|---|
| Thêm operation | Thêm giá trị enum trong phản hồi | Bỏ hoặc đổi tên trường |
| Thêm trường không bắt buộc ở đầu vào | Thêm mã lỗi mới | Đổi kiểu, đơn vị hoặc ý nghĩa |
| Thêm trường ở phản hồi | Đổi thứ tự sắp xếp mặc định | Thêm trường bắt buộc ở đầu vào |
| | Siết giới hạn tần suất | Siết điều kiện kiểm tra hoặc quyền |

"Thường an toàn" chỉ đúng khi client bỏ qua trường lạ. Kiểm tra bằng client thật còn được hỗ trợ.

## Ngừng một phiên bản

1. Đo ai còn gọi bản cũ.
2. Chạy bản mới song song và công bố cách chuyển.
3. Gửi header `Deprecation` ([RFC 9745](https://www.rfc-editor.org/rfc/rfc9745)) và `Sunset` ([RFC 8594](https://www.rfc-editor.org/rfc/rfc8594)). Thời hạn do chủ API duyệt.
4. Chỉ tắt khi không còn lượt gọi, hoặc người có quyền chấp nhận phần còn lại.
