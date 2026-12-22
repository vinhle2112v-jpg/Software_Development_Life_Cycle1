# Bản quản lý AI cục bộ 33.0.0

[Hướng dẫn dùng](../examples/supervisor/README.md) · [Báo cáo tái kiểm toán](README.md) · [Đối chứng v32](README-v32.md)

## Quyết định phạm vi

Đây là phiên bản đầu của supervisor cục bộ, tích hợp bằng lệnh sdlc ai. Cơ sở dữ liệu tách khỏi repo công khai. Supervisor điều phối yêu cầu tạo đề xuất có phê duyệt và lưu kết quả theo bước. Quyền ghi code, commit, deploy và nghiệm thu vẫn nằm ở quy trình dự án. Không tự bật dịch vụ trên máy người dùng.

| Phân hệ đề xuất | Phần dùng được ở bản này | Phần chưa xác minh hoặc còn thiếu |
|---|---|---|
| Provider | Cấu hình theo tài khoản, tên model, hash adapter, hai adapter mẫu | Tự phát hiện năng lực đa nhà cung cấp |
| Agent | Định danh lượt chạy, một worker hoạt động mỗi dự án | Phân vai và cộng tác nhiều agent |
| State | SQLite WAL, giao dịch và lịch sử chuyển trạng thái | Đồng bộ nhiều máy |
| Session | Khởi tạo phiên mới, đọc lại bước đã lưu | Nối phiên gốc của provider |
| Memory | Nạp skill, file chỉ định và hai kết quả gần nhất | Trí nhớ dài hạn và truy xuất ngữ nghĩa |
| Resources | Cap dự án và tài khoản, giữ chỗ, số token, micro USD, tín hiệu quota | Giá thực tế qua hóa đơn, dự báo, CPU và RAM |
| Execution | Phụ thuộc, ưu tiên, checkpoint theo bước, digest đầu vào | Áp dụng thay đổi vào source tự động |
| Scheduling | Watch, tick, thời điểm reset, service systemd mẫu | Dịch vụ từ xa khi tắt máy |
| Recovery | Lease, số lượt, từ chối worker cũ, chờ đối chiếu khi không rõ kết quả | Phục hồi tác dụng bên ngoài tự động |
| Security | Thư mục riêng, xác nhận digest, chặn đường dẫn nhạy cảm thường gặp | Cách ly OS và phân quyền nhiều người dùng cần thiết lập riêng |
| Monitoring | Dashboard terminal, overview, output và lịch sử | Cảnh báo ngoài hệ thống |
| Control | Phê duyệt thủ công, dừng dự án, đóng băng tài khoản, dừng toàn cục | Giao diện web, xác thực riêng người duyệt |

## Thử nghiệm tái hiện được

- 16 bài mới trong [test_supervisor.py](../tests/test_supervisor.py). Bài 100 task dùng đồng hồ và phản hồi giả lập. Hoàn thành 36 task, dừng ở T37, đóng rồi mở lại SQLite. Tệp đầu vào thay đổi khiến T37 thành STALE. Sau khi phục hồi nội dung và duyệt lại, hoàn thành 100 task với tổng 1.000 token giả lập. Đây là mô phỏng dependency và checkpoint, không phải 100 lượt gọi model thật.
- [watch_smoke.py](watch_smoke.py) dùng CLI đã cài từ wheel. Chạy từ gốc repo với lệnh `python3 reports/watch_smoke.py` trên Linux, đưa sdlc vào PATH trước. Tiến trình watch bị kill khi chờ quota rồi khởi động lại. Ba lượt gọi adapter giả gồm một lần từ chối và hai kết quả, tổng 40 token giả lập. Không khởi động lại máy vật lý.
- Xác nhận cập nhật dự án tạm từ 32.11.0 lên 33.0.0, doctor OK, rollback phục hồi framework.lock 32.11.0. Codex CLI nhận plugin 33.0.0 trong cấu hình cô lập.
- Kiểm tra trực tiếp account/rateLimits/read qua Codex CLI trả lỗi 401 nên không có dữ liệu hạn mức thật. Adapter phản ánh UNKNOWN. Đã kiểm thử dữ liệu giả cho hai cửa sổ bị giới hạn, mốc reset thiếu, và HTTP 429 ở adapter Ollama. Chưa chạy lượt sinh nội dung thật qua adapter. Chi phí và quota thật chưa được đo.
- F09 tiếp tục mở. Chưa có bằng chứng agent độc lập hoàn tất sản phẩm hoặc triển khai production. Trạng thái nghiệm thu PENDING, không có quyền release tự động.

Bản ZIP chứa mã, hướng dẫn, adapter và test. Các báo cáo gốc trong reports được lưu riêng trên Git để tránh tự tham chiếu khi băm nội dung. Chỉ dùng lệnh audit recheck với đúng bản tương ứng.
