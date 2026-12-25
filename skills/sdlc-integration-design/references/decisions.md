# Bảng quyết định cho tích hợp

Mở đúng bảng đang cần. Tài liệu nhà cung cấp đúng phiên bản luôn được ưu tiên hơn gợi ý ở đây.

## Lời gọi ra ngoài kết thúc thế nào

| Dấu hiệu | Bên kia đã làm chưa | Làm gì |
|---|---|---|
| 2xx, đọc được kết quả | Rồi | Lưu mã của bên kia |
| 2xx, không đọc được nội dung | Có thể rồi | Đối soát |
| 400, 422 | Chưa | Không thử lại, báo người sửa |
| 401, 403 | Chưa | Không thử lại, báo ngay vì mọi việc sau cũng sẽ lỗi |
| 429 | Chưa | Chờ theo `Retry-After`, giảm tốc độ chung |
| 408, 5xx | Không chắc | Thử lại cùng khóa, vẫn lỗi thì đối soát |
| Không kết nối được, lỗi DNS | Thường là chưa | Có thể coi là không rõ để an toàn |
| Hết hạn chờ, mất kết nối giữa chừng | Không chắc | Thử lại cùng khóa, vẫn lỗi thì đối soát |

Nếu bên kia không có khóa chống trùng, không tự động thử lại các dòng "không chắc". Hãy đối soát trước.

## Thử lại

| Câu hỏi | Gợi ý |
|---|---|
| Thử ở đâu | Chỉ một tầng. Tắt thử lại ngầm của thư viện nếu mình đã tự làm |
| Chờ bao lâu | Tăng dần, có yếu tố ngẫu nhiên để không dồn về cùng lúc |
| Khi nào dừng | Theo số lần và theo tổng thời gian người dùng hoặc tác vụ chịu được |
| Hết lượt | Đưa về hàng chờ hoặc danh sách cần người xử lý, không bỏ im lặng |
| Bên kia hỏng hẳn | Tạm ngừng gọi một lúc, thử một lời gọi trước khi mở lại |

## Nhận webhook

| Tình huống | Cách xử lý |
|---|---|
| Chữ ký sai hoặc thiếu | 401, không đọc nội dung |
| Chữ ký đúng nhưng thời điểm quá cũ | Từ chối, vì có thể là bản phát lại |
| Nhận trùng | Lưu mã sự kiện với ràng buộc duy nhất, trả thành công |
| Sai thứ tự | Chỉ cho trạng thái tiến, hoặc tra lại trạng thái hiện tại ở bên kia |
| Đến trước khi mình lưu xong | Trả lỗi để bên kia gửi lại |
| Loại chưa biết | Trả thành công và bỏ qua, có ghi đếm |
| Xử lý lâu | Lưu lại, trả lời ngay, xử lý sau |

Webhook có thể bị mất. Nếu trạng thái quan trọng, luôn có thêm đối soát.

## Đối soát

| Loại lệch | Nguyên nhân thường gặp | Làm gì |
|---|---|---|
| Mình không rõ, bên kia có | Mất phản hồi | Lưu mã của bên kia |
| Mình không rõ, bên kia không có | Chưa tới nơi, hoặc chưa kịp ghi nhận | Chờ qua độ trễ đã công bố, kiểm tra lại, rồi mới gửi lại |
| Mình có, bên kia không | Sai môi trường, hoặc bên kia đã xóa | Người xử lý |
| Cả hai có nhưng khác nội dung | Ánh xạ hoặc làm tròn sai | Dừng tự động, người xử lý |

## Khi bên kia gián đoạn

| Tầm quan trọng | Người dùng thấy |
|---|---|
| Không cần để hoàn thành việc | Làm xong bình thường, phần kia đến sau |
| Cần nhưng chờ được | "Đang xử lý", có nơi xem lại |
| Bắt buộc ngay | Báo rõ không làm được, giữ dữ liệu đã nhập, không báo thành công giả |
