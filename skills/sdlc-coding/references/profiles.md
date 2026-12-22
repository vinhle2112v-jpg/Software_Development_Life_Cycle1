# Chọn hướng triển khai theo thay đổi

Chỉ nạp mục liên quan. Với mỗi mục, đọc contract đã duyệt, giữ hành vi cũ ngoài phạm vi và gắn kiểm tra với AC.

| Profile | Trước khi sửa | Xác minh sau thay đổi |
|---|---|---|
| Backend | Điểm kiểm tra quyền, biên transaction, lỗi | Thành công, từ chối, ghi dở dang, thực thi lặp |
| Frontend | Trạng thái tải, rỗng, lỗi và quyền | Điều hướng bàn phím, dữ liệu UI sau phản hồi, breakpoint |
| Mobile | Vòng đời, quyền thiết bị, dữ liệu cục bộ | Mất kết nối, resume, tương thích bản hỗ trợ |
| Database | Schema, phiên bản đọc/ghi, khả năng hoàn tác | Dữ liệu tổng hợp trước sau, ràng buộc, khôi phục trên bản thử |
| API | Kiểu, null, lỗi, quyền và tương thích | Contract test phía gọi và cung cấp, lỗi không ghi dữ liệu |
| Infrastructure | Tài nguyên, quyền, kế hoạch và chi phí | Review bản dự kiến trong môi trường được phép, không tự apply |
| Library | Public API, caller, dependency và giấy phép | Kiểm thử tương thích, đóng gói và sử dụng thử cục bộ |
| Configuration | Thứ tự ưu tiên, mặc định, tên biến bắt buộc | Giá trị sai hoặc thiếu, log đã che bí mật |

Dùng ATDD khi có AC rõ, TDD cho tính toán, BDD cho tình huống nhiều vai trò, contract-first khi nhiều bên phụ thuộc. Với legacy, ghi nhận hành vi cũ trước refactor. Được viết test sau khi phù hợp với task nhỏ, nhưng phải hoàn tất kiểm thử trước review. Thư viện mới, chuyển dữ liệu bên ngoài hoặc migration không đảo ngược cần phê duyệt đúng thẩm quyền.
