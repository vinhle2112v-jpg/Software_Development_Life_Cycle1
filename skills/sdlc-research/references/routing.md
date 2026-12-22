# Chọn phạm vi theo quyết định

Đọc lần lượt yêu cầu, mục lục dự án, rồi bản ghi liên quan. Với dự án mới, xác định người dùng, thị trường, nền tảng, quy mô, dữ liệu và hành vi chính. Với tính năng mới, lấy phần khác biệt so với dự án và phân hệ. Với thay đổi, đọc yêu cầu đã duyệt, lịch sử quyết định, code và test liên quan.

**Bộ lọc** — “Nếu câu trả lời là A thay vì B thì yêu cầu hoặc tiêu chí nào sẽ thay đổi?”. Nếu chưa chỉ ra được, hoãn hoặc bỏ câu hỏi. Nếu hậu quả có thể nghiêm trọng nhưng phạm vi chưa biết, hỏi một câu phân loại trước khi loại bỏ.

| Dấu hiệu | Câu hỏi có thể đổi đặc tả | Căn cứ ưu tiên |
|---|---|---|
| Ý tưởng mới, chưa rõ đối tượng | Ai gặp vấn đề, đang xử lý ra sao, thế nào là thành công? | Phỏng vấn, quy trình thực, số liệu có quyền đọc |
| Chưa rõ giá trị hoặc khả năng đầu tư | Giải pháp hiện có thiếu gì, giới hạn chi phí nào làm đổi MVP? | Sản phẩm, phản hồi đa nguồn, giá chính thức |
| Web, app, thiết bị, người dùng đặc thù | Có yêu cầu tiếp cận, ngôn ngữ, offline hay gián đoạn thao tác nào? | Quan sát thực tế, chuẩn và chính sách nền tảng |
| Nghiệp vụ chuyên ngành | Quy tắc nào phải luôn đúng, trường hợp nào được ngoại lệ? | Quy trình, chuyên gia, ví dụ đối chứng |
| Tiền, số liệu, tối ưu | Đơn vị, làm tròn, sai số, tối ưu tuyệt đối hay gần đúng? | Phép tính, phản ví dụ, thử nghiệm có thể lặp |
| Thị trường, ngành, nội dung, giấy phép | Nghĩa vụ nào áp dụng cho chủ thể, khu vực và thời điểm này? | Văn bản đang áp dụng, điều khoản, người có chuyên môn |
| Thu thập, chia sẻ, xóa, xuất dữ liệu | Nguồn chuẩn, quyền sử dụng, mục đích, nơi nhận, thời hạn, bản sao? | Luồng dữ liệu, hợp đồng, chính sách hiện hành |
| Link mời, tài khoản, quyền, lạm dụng | Ai được làm gì, mất quyền hoặc mất thiết bị thì sao? | Ma trận quyền, quy tắc sản phẩm, kịch bản phòng vệ |
| Cộng tác, đồng bộ | Sửa đồng thời, gửi lặp, hủy, mất mạng, xung đột xử lý thế nào? | Mô phỏng trạng thái, hợp đồng, test |
| API, SDK, AI, bên thứ ba | Hạn mức, dữ liệu gửi đi, độ chính xác, chi phí, sự cố có đổi lời hứa với người dùng? | Tài liệu đúng gói và phiên bản, thử nghiệm |
| Code cũ, bug, migration, refactor | Hành vi chuẩn là gì, ai phụ thuộc, dữ liệu cũ có đọc được không? | Spec đã duyệt, code, test, lịch sử sự cố |
| Ràng buộc kiến trúc, độ trễ, khả năng phục hồi | Có cần thử nghiệm trước khi cam kết? | Số đo, tải đại diện, mục tiêu vận hành |
| Phát hành, bảo trì, ngừng dịch vụ | Có cần chuyển dữ liệu, tương thích, khôi phục hoặc thông báo? | Kế hoạch phát hành, hợp đồng, lịch sử triển khai |

Bổ sung lĩnh vực đặc thù khi có căn cứ. Ghi ngắn lý do bỏ qua nhánh dễ gây hiểu nhầm. Chuyển chi tiết công nghệ sang Plan trừ khi chúng quyết định tính khả thi.

## Chọn độ sâu cho từng câu

- **L0** — Dùng lại bằng chứng còn phù hợp. Ghi ID và kiểm tra ngày, phiên bản, thị trường.
- **L1** — Tra cứu đúng một chi tiết trong nguồn chuẩn hoặc code.
- **L2** — Đối chiếu nguồn với ngữ cảnh dự án và một ngoại lệ.
- **L3** — So sánh phương án, kiểm tra mâu thuẫn, tạo phản ví dụ hoặc thử nghiệm có giới hạn.
- **L4** — Xác minh kỹ nội dung có hậu quả nghiêm trọng, chuyển kết luận vượt thẩm quyền cho người phù hợp.

Tăng độ sâu khi độ bất định, phạm vi ảnh hưởng, hậu quả hoặc chi phí đảo ngược tăng. Độ sâu là lượng công việc. Ưu tiên P0–P3 là mức độ câu trả lời ảnh hưởng đến việc chốt spec. Một câu P0 có thể được giải quyết ở L0 bằng căn cứ còn hiệu lực.
