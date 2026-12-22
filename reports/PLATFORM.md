# Báo cáo nền tảng quản lý AI v39.0.0

[Hướng dẫn](../examples/supervisor/PLATFORM.md) · [Kết quả tái kiểm toán](README.md) · [Dữ liệu gốc](v39.0.0/results.json) · [Giới hạn của bản trước](SUPERVISOR.md)

**Đề xuất nghiệm thu là PENDING. Chưa phát hành v40 ổn định.** Đây là một bản tích lũy cho một chủ máy. Mốc 39.0.0 dùng để phân biệt với supervisor v33 và gom công việc của các phần v33–39. Không có các bản phát hành riêng cho từng mốc trung gian.

## Đối chiếu với 12 nhóm quản lý

| Nhóm | Đã triển khai | Giới hạn còn lại |
|---|---|---|
| Provider | Codex, Ollama và GGUF qua executable ghim hash, đo hạn mức Codex khi CLI hỗ trợ | Chưa tích hợp mọi provider hoặc tự phát hiện bảng giá |
| Agent | Danh sách vai trò, model, ưu tiên, quyền theo skill, bật tắt, pool tối đa 8 lượt | Các vai trò trong một dự án dùng chung tài khoản và adapter, không phải IAM nhiều người |
| State | SQLite v2, lịch sử, transactional claim và fencing | Không đồng bộ nhiều máy |
| Session | ID từng lần thử, kiểm tra stale, tiếp tục từ bước đã lưu | Không phục hồi tiến trình AI gốc |
| Memory | Ghi chú có nguồn, ngày hết hạn, truy vấn, hash, context theo ID, handoff sau review | Không có tìm kiếm vector hoặc xóa lịch sử tự động |
| Tài nguyên | Cửa sổ trượt theo giây, lượt, token, chi phí, dự phòng trong giao dịch, dự báo theo skill | Lượt đã gửi có thể vượt dự phòng, không thay thế hóa đơn, chưa đo hạ tầng |
| Task | Phụ thuộc, ưu tiên, kiểm tra đáp án, xuất file văn bản sau duyệt | Không tự chạy code do mô hình trả về |
| Lịch | Watch, tiến trình song song, systemd mẫu, Docker | Chưa triển khai máy chủ thường trực, tắt máy sẽ dừng tiến trình |
| Phục hồi | Backup, restore có trạng thái dừng, đối chiếu việc chưa rõ kết quả, kiểm tra tính toàn vẹn | Chưa kiểm thử sự cố mất điện vật lý |
| Bảo mật | Loopback, bearer tạm, kiểm tra Origin và Host, danh sách thao tác cho phép, giới hạn dữ liệu | Cần bảo mật máy chủ, không có SSO hay tự mã hóa SQLite |
| Giám sát | Web, CLI, cảnh báo, lịch sử và thống kê theo skill | Chưa có cảnh báo từ xa |
| Con người | Phê duyệt theo digest, nhận xét, từ chối, dừng, đề xuất cải tiến | Không tự phê duyệt phát hành, chưa có xác nhận người vận hành production |

## Bằng chứng

- Dữ liệu v33 được tạo bằng CLI gốc ở commit 83ddfec. Đã hoàn thành một trong hai bước, ghi 10 token giả lập. Mở bằng v39, giữ nguyên tiến độ và số dư. Tiêu đề phiên bản skill thay đổi khiến task STALE. Sau khi duyệt lại, chỉ chạy bước thứ hai. Tổng 20 token, kiểm tra toàn vẹn PASS, có bản sao trước chuyển đổi.
- Đã buộc dừng watch khi chờ quota, khởi động tiến trình khác và ghi đủ hai kết quả sau reset với adapter mô phỏng. Kịch bản 100 task trong bộ test là mô phỏng. Không có lần reset tài khoản thật.
- Chromium kiểm tra ở chiều rộng 375px và 1320px. Không tràn trang theo chiều ngang, thao tác duyệt nhiệm vụ và dừng dự án cập nhật cơ sở dữ liệu. Các request thiếu bearer hoặc sai nguồn bị chặn. [Ảnh màn hình nhỏ](ui375.png) · [Ảnh màn hình lớn](ui1320.png). Dữ liệu hiển thị là dữ liệu thử.
- Build Docker với Python 3.12 slim, chạy version và doctor với network none. CLI trả 39.0.0 và health OK. Cài cập nhật một dự án thử v32.11.0 rồi rollback khôi phục lock v32.11.0. Plugin v39 được Codex nhận trong cấu hình thử riêng. Không cài tự động vào máy người dùng.
- Qwen2.5 0.5B Instruct Q4_K_M chạy trên CPU bằng llama-cpp-python 0.3.38. Đối chiếu SHA-256 tệp GGUF với metadata công khai trước thử nghiệm. Đầu vào là hàm Python double(n) trả về n+n. Lượt đầu tiêu thụ 1.558 token và chỉ chép lại hàm. Sau khi tách chỉ dẫn cuối prompt và thêm kiểm tra đáp án độc lập, lượt sau trả 14 cho double(7), 1.544 token. Chi phí gọi API bên ngoài bằng 0 trong phép thử ngoại tuyến. Không đo điện, máy và thuê bao. Không suy rộng từ một bài nhỏ sang chất lượng lập trình.
- Tái hiện phần mô hình trên Linux bằng cách cài gói CLI, đưa sdlc vào PATH rồi chạy từ thư mục gốc bằng Python có llama-cpp-python với lệnh `python3 reports/gguf_smoke.py /absolute/model.gguf`. Trọng số không đóng gói vào Git. Mô hình và dữ liệu thử đều cục bộ. Phản hồi có thể khác theo môi trường.

## Điều kiện còn thiếu cho v40

Phát hiện F09 vẫn mở. Cần có bằng chứng từ phiên agent độc lập thực hiện sản phẩm trọn vòng đời, quota thật cạn và được cấp lại, chi phí thực tế cùng biên nhận triển khai, rollback, giám sát và phê duyệt của người có thẩm quyền. Tại đây Codex CLI trả UNKNOWN khi đọc hạn mức. Không có quyết định cho phép triển khai production. Chỉ xác nhận các kiểm tra cục bộ và các phép thử được ghi rõ. Có thể đối chiếu hồ sơ đủ bằng chứng bằng audit evidence theo hướng dẫn v32. Không sửa báo cáo cũ để chuyển trạng thái.
