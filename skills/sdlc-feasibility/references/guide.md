# 03 · Đánh giá tính khả thi

**Câu hỏi** — Với các giới hạn đã nêu, phương án nào có thể mang lại kết quả mong muốn và điều gì có thể làm khuyến nghị thay đổi?

## Trình tự

1. Liệt kê ràng buộc cứng trước. Ghi căn cứ và ID cho từng giới hạn. Một giới hạn bắt buộc bị vi phạm không thể bù bằng điểm cao ở tiêu chí khác.
2. Dùng cách làm hiện tại làm mốc. So sánh MVP dự kiến với ít nhất một phương án thu gọn nếu có lựa chọn thực sự. Với sửa lỗi nhỏ, so hành vi kỳ vọng và hậu quả nếu trì hoãn là đủ.
3. Chọn các chiều liên quan bên dưới. Với mỗi chiều ghi nhận xét, bằng chứng, độ chắc chắn, hệ quả và phép kiểm có thể thay đổi kết luận. Rà lại chiều tưởng như bỏ qua nếu vừa đổi phạm vi.
4. Ghi kết quả theo từng phương án. **PASS** đủ căn cứ. **CONDITIONAL** khả thi với việc cần làm sau có chủ trách nhiệm. **UNKNOWN** thiếu bằng chứng. **FAIL** mâu thuẫn với ràng buộc đã xác nhận. **NA** ngoài phạm vi, có lý do.
5. Đối chiếu phần rủi ro. Tính lại thời gian, nhân lực và chi phí sau khi đưa biện pháp giảm thiểu vào. Chọn phương án thỏa ràng buộc và giải thích đánh đổi. Khi chưa thể chọn, ghi câu làm thay đổi lựa chọn thay vì cho điểm tùy ý.

| Chiều | Phép kiểm gợi ý |
|---|---|
| Giá trị nghiệp vụ | Người dùng nào hưởng lợi so với cách làm hiện tại? Có tín hiệu nào cho thấy vấn đề đáng giải quyết? |
| Kỹ thuật | Có thể cho kết quả đúng ở quy mô cam kết? Phản ví dụ hoặc PoC nào có thể bác bỏ? |
| Chi phí | Chi phí xây dựng, duy trì, API và chi phí xử lý rủi ro có vượt trần ở tải thường hoặc tải cao? |
| Pháp lý và chính sách | Phạm vi, điều kiện áp dụng và nghĩa vụ nào đã được xác minh? Thiếu kết luận nào phải chuyển người có thẩm quyền? |
| Vận hành | Ai hỗ trợ khi lỗi, khôi phục thế nào, có thể dừng hoặc quay lại an toàn không? |
| Lịch trình | Chuỗi phụ thuộc dài nhất, thời gian chờ bên ngoài và dự phòng có khớp mốc bắt buộc? |
| Nhân lực và nguồn lực | Ai có năng lực, thời gian, thiết bị và quyền truy cập cần thiết? |
| Dữ liệu | Nguồn, quyền sử dụng, chất lượng, độ phủ và dữ liệu cũ có đủ? |
| Tích hợp | Phiên bản, hạn mức, cam kết của nhà cung cấp và phương án khi mất kết nối? |
| Trải nghiệm | Nhóm người dùng có hoàn thành hành trình chính trên thiết bị và môi trường thật? |

## Khi nào phải thử trước?

Nếu kết quả thử có thể khiến dự án phải bỏ cam kết chính, tạo phép kiểm trước khi khuyến nghị đi tiếp. Ghi giả thuyết, mẫu đại diện và trường hợp xấu, môi trường, thước đo, ngưỡng do ai đặt, ngân sách, người thực hiện và hành động nếu trượt. Khi chỉ còn lựa chọn thư viện đáp ứng một cam kết đã có căn cứ thì chuyển sang Plan.

Ví dụ chi phí tháng = chi phí cố định + lượng sử dụng × đơn giá + chi phí vận hành và dự phòng. Giữ cùng đơn vị, kỳ tính và giả định cho mọi phương án. Nếu thiếu giá, ghi khoảng có nguồn hoặc UNKNOWN. Đừng biến số chưa biết thành 0.

**Đầu ra** — phương án được đề xuất, phương án bị loại cùng lý do, điều kiện hoãn được có hạn xác minh và phần cần đổi phạm vi. Chuyển kết quả cho sdlc-handoff khi cần quyết định cuối Phase 1.
