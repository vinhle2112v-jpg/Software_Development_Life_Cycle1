# Kết quả kiểm tra v42 và v43.23.0

| Phạm vi | Kết quả |
|---|---|
| python3 -m unittest discover -s tests | 389 đạt, gồm 18 kiểm thử mới trong test_runtime43.py |
| Registry và hợp đồng | 121 tệp YAML hợp lệ, 120 skill chuyên môn thuộc 7 phase và 1 điều phối, 36 nhóm tư vấn |
| Bộ nhớ | Mô phỏng 11 loại hook, giới hạn ghi theo dự án, chuyển feature khi đang trò chuyện, ngôn ngữ chung tùy chọn, chống ghi trùng, xóa, kiểm tra không chèn trực tiếp câu chưa duyệt |
| Tư vấn | Loại ứng viên vi phạm, chặn thiếu thông tin, hòa điểm, sai trọng số, chi phí, kiểm tra EOL, công nghệ xung đột, người duyệt, thay thế ADR và thay đổi bằng chứng |
| Worker | bash tests/coding-smoke.sh đạt với tài khoản và reset mô phỏng |
| Gói cài | SHA-256 ZIP và wheel khớp, unzip thành công. Cài wheel trong venv sạch, doctor OK. CLI nhận JSON từ hai phiên mô phỏng, trả hai ID cho phiên mới. ADR giả lập chuyển LOCKED sang BLOCKED khi sửa bằng chứng |
| Nâng cấp | Kiểm tra PowerShell 7 và Bash đạt. Chạy payload Linux từ v41 hai lần với sudo apt và đăng nhập giả lập, cấp commit qua Git cục bộ. Plugin Codex thật báo installed, enabled 43.23.0. Đã kiểm tra hooks.json trong cache |

Chưa xác minh giao diện /hooks bằng tài khoản người dùng, Windows Task Scheduler, phiên mô hình trực tiếp hay chu kỳ hồi quota thật. Quota môi trường kiểm thử UNKNOWN. Điểm tư vấn là dữ liệu đầu vào do người đánh giá cung cấp, không phải số liệu đo giữa các sản phẩm thực. Xem [hướng dẫn](../shared/advisory/README.md) để nghiệm thu thực tế.
