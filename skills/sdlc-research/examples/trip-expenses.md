# Ví dụ giả lập · App chia tiền du lịch

Tình huống luyện tập. Mọi câu trả lời dưới đây đều giả lập. Chỉ dùng cách lập luận cho dự án khác.

> Ghi các khoản chi, chia đều hoặc chia theo số tiền, xem ai nợ ai và nên chuyển khoản thế nào cho ít lần nhất.

## 1. Hỏi để thu hẹp trước khi tìm

| Agent hỏi | Câu trả lời giả định | Nhánh được mở hoặc đóng |
|---|---|---|
| App chuyển tiền thật hay gợi ý? | Chỉ gợi ý | Bỏ tích hợp ngân hàng, giữ tính đúng công nợ |
| Ai ghi chi phí? | Mọi thành viên | Mở quyền sửa, xung đột, lịch sử |
| Tham gia thế nào? | Link mời, không tài khoản | Mở định danh, thu hồi quyền, mất thiết bị |
| Phạm vi MVP? | Web, VND, 20 người, online tại Việt Nam | Bỏ tỷ giá, cửa hàng ứng dụng và offline |

## 2. Chọn việc tiếp theo

| Câu | Ưu tiên | Phương pháp và điều kiện dừng |
|---|---|---|
| RQ-01. Ai nhận phần dư? | P1 L2 | Tính thử rồi hỏi chủ sản phẩm, dừng khi quy tắc xác định duy nhất kết quả |
| RQ-02. Ít nhất tuyệt đối hay gần tối ưu? | P1 L3 | Dùng phản ví dụ bên dưới để hỏi. Nếu có cam kết độ trễ, kiểm tra khả thi trước khi chốt |
| RQ-03. Ai sửa khoản chi? | P1 L1 | Dùng tình huống người tạo khác người trả và trưởng nhóm, chốt cả sửa lẫn xóa |
| RQ-04. Bình rời nhóm khi còn nợ? | P1 L2 | Chốt cả trường hợp sửa dữ liệu cũ sau khi Bình đã rời |
| RQ-05. Dữ liệu và thời hạn xóa? | P0 L4 | Xác định bên vận hành, dữ liệu, nơi xử lý, nguồn đang áp dụng và nghĩa vụ có thể đổi spec |
| RQ-06. Mất thiết bị thì sao? | P1 L2 | Chốt khôi phục định danh, thu hồi quyền cũ, trường hợp mất toàn bộ thông tin |
| RQ-07. Dùng database nào? | P2 | Chuyển sang Plan nếu không làm đổi cam kết hiện tại |

## 3. Kiểm tra rẻ trước khi mở thêm nguồn

- 100.000đ chia ba còn dư 1đ. Chủ sản phẩm giả định chọn thứ tự gia nhập trong số người tham gia khoản chi. AC-01 mong đợi 33.334đ, 33.333đ, 33.333đ.
- Số dư theo nghìn đồng là +80, +70, −70, −50, −30. Ghép bên nợ lớn nhất với bên nhận lớn nhất có thể cần 4 lần. Ghép 70 → 70, 50 → 80 và 30 → 80 chỉ cần 3 lần. Ba người nợ đều phải trả nên 3 là tối thiểu trong ví dụ. Hỏi “Nếu gợi ý 4 lần trong khi có cách 3 lần, bạn có chấp nhận không?”. Ví dụ này chưa chứng minh hiệu năng cho 20 người.
- Chủ sản phẩm giả định chọn chỉ người tạo được sửa. Hỏi tiếp “Bình đã rời nhóm với số dư 0. An sửa khoản cũ khiến Bình nợ lại thì sao?”. Nếu chọn khóa khoản liên quan, ghi ngoại lệ vào quyền sửa.

## 4. Báo cáo dừng

**BLOCKED** nếu RQ-05 chưa có căn cứ dù chủ sản phẩm muốn giữ dữ liệu 90 ngày. Dừng tìm khi hết ngân sách. Chuyển đúng câu còn thiếu cho người có thể xác minh, tiếp tục soạn các phần độc lập.

**READY** chỉ khi các câu P0/P1 đã thực sự đóng, đã kiểm tra chéo và giao RQ-07 cho bước Plan. Lưu xác nhận riêng khi chủ sản phẩm phê duyệt phiên bản cụ thể.

## 5. Khi người dùng đổi ý

“Cho trưởng nhóm sửa khoản chi” → mở lại RQ-03, kiểm tra ngoại lệ của RQ-04, ghi thay đổi quyền vào CR-01, cập nhật test cho trưởng nhóm và thành viên thường. Tái sử dụng kết quả chia tiền nếu phạm vi toán học vẫn giữ nguyên.
