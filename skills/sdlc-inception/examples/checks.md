# Tình huống kiểm tra khi tích hợp

Mỗi dòng là một lần chạy độc lập. So sánh kết quả với cột cuối. Tất cả giả định chỉ có hiệu lực trong từng dòng.

| Đầu vào | Kết quả kỳ vọng |
|---|---|
| “Làm cho tôi một app AI” | WAITING_INPUT, hỏi người dùng và vấn đề cần giải quyết |
| Research READY của r1 chỉ gợi ý, r2 thêm chuyển khoản | Mở lại phần bị ảnh hưởng, NEED_RESEARCH nếu thiếu căn cứ mới |
| Research READY nhưng RQ-12 P0 còn mở | BLOCKED, chỉ rõ mâu thuẫn và RQ-12 |
| Đã xác minh không phương án nào đáp ứng giới hạn bắt buộc | NO_GO, chỉ ra điều kiện để mở lại |
| Không thể đáp ứng 20 người nhưng có thể phục vụ 10 và quy mô có thể đổi | REDUCE_SCOPE, xin quyết định rồi tạo bản sửa |
| Rủi ro HIGH mới có kiểm soát dự kiến, chưa có người phụ trách | Chưa bàn giao, hỏi người có trách nhiệm hoặc chuyển xác minh |
| Có điều kiện có thể hoãn và đủ người, mốc, phép kiểm | GO_WITH_CONDITIONS, chờ xác nhận đúng điều kiện |
| Phương án đạt toàn bộ điều kiện và chưa có quyết định người dùng | GO, AWAITING_DECISION |
| Đã đồng ý đúng phiên bản và điều kiện, không còn chặn | HANDOFF_READY, trạng thái duyệt đặc tả vẫn để riêng |
| Đến hạn C-01, kiểm tra thất bại | Chặn mốc tương ứng, mở lại R-01 và ghi lịch sử |
