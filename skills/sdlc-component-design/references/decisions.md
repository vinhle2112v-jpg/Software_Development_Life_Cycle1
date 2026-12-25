# Bảng quyết định cho component

Mở đúng bảng đang cần. Cách tổ chức đang có của dự án luôn được ưu tiên.

## Đoạn code này thuộc loại nào

| Câu hỏi | Nếu đúng | Đặt ở |
|---|---|---|
| Bỏ HTTP, đổi sang dòng lệnh thì đoạn này còn cần không? | Không | Lớp chuyển đổi đầu vào |
| Người làm nghiệp vụ có hiểu và tranh luận được không? | Có | Quy tắc nghiệp vụ |
| Đoạn này đổi khi đổi database hoặc nhà cung cấp? | Có | Lớp nói chuyện với bên ngoài |
| Đoạn này chỉ để nối các phần lại lúc khởi động? | Có | Một nơi lắp ráp duy nhất |

## Có nên tạo interface

| Tình huống | Tạo | Lý do |
|---|---|---|
| Có hai bản cài đặt thật, hoặc một bản thật và một bản cho test | Có | Đang có hai nơi dùng |
| Che một dịch vụ ngoài | Có | Bên ngoài đổi không theo lịch của mình |
| Hàm tính toán thuần túy | Không | Gọi thẳng, thử thẳng |
| "Sau này có thể cần" | Không | Thêm sau rẻ hơn gỡ bỏ |

## Có nên tách hoặc gộp

| Dấu hiệu | Làm |
|---|---|
| Hai phần luôn sửa cùng lúc | Gộp |
| Một phần đổi vì nhiều lý do không liên quan | Tách theo lý do đổi |
| Lớp trung gian chỉ chuyển tiếp lời gọi | Bỏ lớp |
| Hai đoạn giống nhau nhưng đổi vì lý do khác nhau | Để riêng |
| File dài nhưng chỉ làm một việc | Có thể giữ nguyên |

## Báo lỗi

| Loại | Cách trả | Ví dụ |
|---|---|---|
| Kết quả nghiệp vụ đã lường trước | Giá trị có tên | Đơn không còn hủy được |
| Nơi gọi dùng sai interface | Ném lỗi ngay | Thiếu tham số bắt buộc |
| Hạ tầng lỗi | Ném lỗi, xử lý ở biên ngoài | Mất kết nối database |

## Thử bằng gì

| Phần | Loại test | Dùng thật hay giả |
|---|---|---|
| Quy tắc nghiệp vụ | Unit | Bản giả đơn giản, không cần thư viện mock |
| Lớp lưu trữ | Integration | Database thật cùng loại |
| Lớp gọi dịch vụ ngoài | Contract | Server giả theo hợp đồng, thêm một lần gọi sandbox |
| Ghép các phần | Vài ca đầu cuối | Càng thật càng tốt |

Nếu bản giả và bản thật cùng một interface, chạy cùng một bộ test cho cả hai để bản giả không nói dối.
