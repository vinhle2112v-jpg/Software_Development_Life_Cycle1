# Nghiệm thu cục bộ 41.11.0

| Phạm vi | Kết quả |
|---|---|
| python3 -m unittest discover -s tests | 371 đạt, gồm 10 kiểm thử hội thoại |
| Hợp đồng | Đọc thành công 121 contract.yaml. Thử nhập cho từng skill trên 7 phase và bộ điều phối |
| Kiểm soát | Từ chối phê duyệt thiếu nguồn, nhập lô lỗi không ghi dở, phát hiện sửa DB, loại bỏ quyết định đã thay thế |
| Phân tách | Kiểm tra hai dự án, che dữ liệu mẫu, hết hạn, xóa bằng chứng, bàn giao đúng người nhận |
| Phân phối | SHA-256 ZIP và wheel khớp, ZIP đọc được, cài wheel trong venv sạch, doctor OK |
| Ví dụ CLI | Chạy các lệnh trong shared/conversation/README.md với wheel, 3 bản ghi, 6 sự kiện, 0 bản ghi thiếu liên kết |
| Nâng cấp | PowerShell 7 kiểm tra cú pháp, chạy payload Linux hai lần từ bản v39 thử nghiệm, plugin Codex 41.11.0 installed, enabled |

Dùng môi trường Linux, giả lập sudo apt và đăng nhập trong bài cài đặt, cấp commit qua Git cục bộ. Chưa kiểm thử Windows Task Scheduler, tài khoản thật hoặc kỳ hồi quota. Phân loại bằng quy tắc, tóm tắt trích đoạn, chưa đo độ chính xác ngữ nghĩa. Host phải chủ động gửi dữ liệu được phép. Không thu thập toàn bộ ứng dụng chat.
