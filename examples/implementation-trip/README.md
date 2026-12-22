# TRIP-01 · Chạy lại quá trình mở task và sửa lỗi

Từ gốc gói chạy lệnh bên dưới để dựng dữ liệu tạm, thử luồng và tự dọn.

    python3 -B -m unittest discover -s tests -p test_implementation.py -v

Trong test_trip, T01 và T02 hoàn thành. T03 ghi kết quả V03 thất bại. Hệ thống ghi DEF-001, từ chối mở lại T01 khi T03 chưa về READY, sau đó chấp nhận khi đã xử lý phụ thuộc. T01 được sửa, kiểm thử và review lại. T03 chạy lần hai. Gate từ chối trước khi đóng lỗi. Kiểm tra seal và verify sau khi có review và biên nhận giả lập, rồi thử thay nội dung baseline để chắc chắn bị chặn.

Xem [5 lần thực thi](executions.json), [truy vết](trace.json), các tệp events theo thứ tự, [bản tích hợp](release.json), [review](review.json) và [biên nhận](approval.json). ID có thể nhảy số vì giao dịch lỗi bị hủy. Muốn xuất toàn bộ log thử nghiệm, đặt SDLC_DEMO_EXPORT trỏ thư mục mới bên ngoài repo trước khi chạy test.

Tất cả dữ liệu ở đây chỉ là mẫu, gồm nội dung file giả, báo cáo, đường dẫn và actor giả. Test xác minh quy trình, không biên dịch app .NET. Không phát lại event nguyên trạng vào dự án. Thay ID, nguồn, quyền, đường dẫn, kết quả, hash, bằng chứng, mốc thời gian và xác nhận theo thực tế. Không sử dụng review hoặc approval mẫu để phát hành.
