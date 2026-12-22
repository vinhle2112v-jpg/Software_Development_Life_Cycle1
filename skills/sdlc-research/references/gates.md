# Ngân sách, bằng chứng và điều kiện dừng

## Trước khi tìm

Viết mỗi câu theo mẫu “Cần biết ___ để quyết định ___. Đủ khi ___”. Chọn cách kiểm tra rẻ nhất có thể phân biệt các phương án. Tra mục lục trước, đọc đúng đoạn rồi mới mở rộng. Dùng ví dụ tự tính cho quy tắc logic, hỏi chủ sản phẩm về ý định, dùng nguồn chính thức cho cam kết của nhà cung cấp. Tìm kiếm chỉ giúp định vị nguồn.

| Mức tham khảo cho cả lượt | Lượt tìm ngoài | Tài liệu ngoài | Vòng tìm | Token đầu vào nghiên cứu ước tính |
|---|---:|---:|---:|---:|
| Tái sử dụng | 0 | 0 | 0 | Đọc đúng bản ghi |
| Nhanh | 2 | 3 | 1 | 5.000 |
| Thường | 5 | 8 | 2 | 15.000 |
| Sâu | 12 | 20 | 3 | 40.000 |

Đây là trần khởi điểm tùy chỉnh cho toàn bộ phạm vi, không nhân theo số câu. Một vòng gồm tìm, đọc và đánh giá lại. Ưu tiên giới hạn người dùng đã đặt. Theo dõi số lần gọi và tài liệu thực đọc. Nếu runtime thiếu số đo token, ghi ước tính hoặc unknown. Skill không tự cưỡng chế quota.

## Mức ảnh hưởng

- P0 — Có thể khiến tính năng bất khả thi, trái nghĩa vụ hoặc gây thiệt hại nghiêm trọng.
- P1 — Thay đổi hành vi, quyền, dữ liệu hoặc tiêu chí nghiệm thu cần chốt.
- P2 — Có thể để bước sau vì không làm đổi cam kết hiện tại. Ghi bước nhận và hạn kiểm tra.
- P3 — Bổ sung tùy chọn. Bỏ qua nếu ít giá trị.

## Dừng từng câu

1. Đủ bằng chứng đúng bối cảnh hoặc đã có quyết định đúng thẩm quyền → ghi căn cứ, tác động và đóng câu.
2. Chỉ còn quyết định sản phẩm → dừng tìm, hỏi người duyệt. Quyết định sản phẩm không chứng minh tính hợp pháp hay hiệu năng.
3. Nguồn mâu thuẫn → so ngày hiệu lực, phiên bản, khu vực, đối tượng. Nếu còn xung đột đáng kể, ghi cả hai và nêu ai có thể giải quyết.
4. Hết ngân sách, thiếu quyền truy cập hoặc nguồn mới chỉ lặp lại → dừng tìm. Nếu vẫn thiếu bằng chứng, ghi unresolved và bước kiểm tra nhỏ nhất tiếp theo.
5. Khi cần mở thêm một nguồn, nêu rõ thông tin nào có thể làm đổi kết luận. Ưu tiên nguồn gốc thay vì nhiều bài dẫn lại cùng một nguồn.

## Đánh giá cả phạm vi

**BLOCKED** nếu còn P0/P1 chưa giải quyết, thiếu xác minh bắt buộc hoặc mâu thuẫn ảnh hưởng spec. Có thể bàn giao bản nháp kèm điểm chặn. Không dùng phần trăm hoàn thành để bỏ qua điểm chặn.

**READY** khi các nhánh rủi ro cao đã xét, P0/P1 được giải quyết bằng căn cứ phù hợp, giả định quan trọng đã được chấp thuận, yêu cầu kiểm thử được và việc hoãn có nơi tiếp nhận. Trình đúng phiên bản để duyệt.

**APPROVED** thuộc trạng thái của đặc tả. Ghi người duyệt, thời điểm, phiên bản và bằng chứng xác nhận thực tế. Không tự phê duyệt thay người dùng.

## Khi có thay đổi

Giữ ID và lịch sử. Truy theo nguồn → phát hiện → quyết định → FR/NFR → AC → task, test và release nếu có. Khi nguồn hết hiệu lực, phạm vi thay đổi, sự cố xảy ra hoặc bằng chứng mới mâu thuẫn, đánh dấu bản ghi cần xem lại. Chỉ mở lại các liên kết bị ảnh hưởng. Nếu hành vi khác spec, kiểm tra lỗi triển khai. Nếu chủ sản phẩm muốn đổi hành vi, tạo đề xuất sửa spec, ghi trước/sau và giữ phiên bản đã duyệt.
