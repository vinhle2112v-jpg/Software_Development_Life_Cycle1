# Bộ câu hỏi làm rõ yêu cầu

Dùng để tự rà soát. Chỉ hỏi nhóm có dấu hiệu chưa rõ, tối đa ba câu một lượt. Viết lại câu hỏi bằng từ ngữ và tình huống của dự án.

| # | Nhóm | Cần hỏi khi | Câu hỏi gợi ý | Ưu tiên thường gặp |
|---|---|---|---|---|
| 1 | Vấn đề | Yêu cầu chỉ nêu giải pháp | Ai đang gặp khó khăn gì, hiện xử lý ra sao? Không làm thì mất gì? | P0 |
| 2 | Kết quả | Có từ như "tốt hơn", "nhanh", "dễ dùng" | Con số hoặc hành vi nào thay đổi thì coi là thành công? | P0 |
| 3 | Ví dụ thật | Câu trả lời còn trừu tượng | Kể trường hợp gần nhất, từ lúc bắt đầu tới lúc xong | P1 |
| 4 | Phạm vi | Có "tất cả", "đầy đủ" hoặc nhiều tính năng | Chỉ được làm một phần thì chọn phần nào? Phần nào chắc chắn không làm? | P0 |
| 5 | Ngoại lệ | Mới mô tả trường hợp thuận lợi | Nhập sai, trùng, hủy giữa chừng, hết hạn hoặc mất mạng thì sao? | P1 |
| 6 | Quyền và dữ liệu | Có nhiều vai trò hoặc dữ liệu cá nhân, tiền | Ai được xem, tạo, sửa, duyệt, xóa? Dữ liệu nào không được lộ? | P1 |
| 7 | Ràng buộc | Chưa nêu giới hạn | Hạn chót, ngân sách, hệ thống phải kết nối, quy định bắt buộc? | P1 |
| 8 | Đánh đổi | Hai mong muốn kéo ngược nhau | Không thể có cả hai thì giữ điều nào? | P1 |
| 9 | Người quyết định | Nhiều bên có ý kiến khác nhau | Ai chốt? Ai phải được hỏi trước khi chốt? | P0 |
| 10 | Giả định | Câu có "chắc là", "như thường lệ" hoặc agent tự suy ra | Điều này đã được kiểm chứng chưa? Nếu sai thì đổi gì? | Theo hậu quả |

Mức ưu tiên trong bảng chỉ là điểm bắt đầu. Đặt lại theo hậu quả thật của dự án.

## Mẫu một câu hỏi

> **Tình huống:** một trường hợp cụ thể, có người, trạng thái và hành động.
> **A.** Phương án, được gì, mất gì.
> **B.** Phương án, được gì, mất gì.
> **Đề xuất:** A hoặc B, vì lý do gắn với mục tiêu.

Thêm phương án C khi thật sự khác. Nếu chỉ có một phương án hợp lý, nêu thành giả định và xin xác nhận.

## Mẫu đọc lại

> **Tôi hiểu:** mục tiêu và phạm vi trong một hoặc hai câu.
> **Đã quyết định:** ID và nội dung.
> **Đang giả định:** điều chưa được xác nhận và hậu quả nếu sai.
> **Còn mở:** câu hỏi, người trả lời, hạn.
> Có điểm nào sai hoặc thiếu không?

## Khi câu trả lời chưa dùng được

| Người dùng nói | Làm tiếp |
|---|---|
| "Tùy bạn" | Nêu lại đề xuất và hậu quả, xin xác nhận rõ. Chưa rõ thì ghi hoãn |
| "Cả hai" | Hỏi điều kiện nào dùng A, điều kiện nào dùng B |
| "Giống app X" | Hỏi đúng hành vi nào của app X, phần nào không cần |
| "Làm trước đi, tính sau" | Hoãn nếu là P2 hoặc P3. Với P0 hoặc P1, nêu phần phải làm lại nếu đoán sai |
| Trái với quyết định cũ | Nêu cả hai kèm ID và hỏi có thay thế không |
