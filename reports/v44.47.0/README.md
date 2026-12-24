# Kết quả nghiệm thu v44.47.0

Đạt kiểm tra cấu trúc, định tuyến trong tập mẫu và đóng gói Linux. Chưa đạt kiểm tra phân loại tự do với mô hình nhỏ. Chưa chứng minh toàn bộ hành vi trên tài khoản Codex thật.

| Phạm vi | Kết quả |
|---|---|
| python3 -m unittest discover -s tests | 406 bài đạt trong 63,155 giây, gồm kiểm tra khóa knowledge không lặp |
| quick_validate.py của skill-creator và đọc YAML | 121/121 skill hợp lệ, giữ verify_source, có context_map và contract_version 2.0. Gói một skill cũng hợp lệ |
| [Kiểm kê](stocktake.json) | 1 điều phối, 6 + 11 + 18 + 15 + 20 + 24 + 26 skill. Không phát hiện skill ngoài danh mục hoặc bản trùng chính xác |
| [Định tuyến](router.json) | 11/11 đúng ý định và lựa chọn đầu tiên theo [bộ mẫu](../../shared/skill-v2/cases.json). Thời gian tính bằng ms, kích thước đầu vào theo byte |
| Wheel trong môi trường ảo mới, pip --no-index | doctor trả OK, 121 skill, 121 bản đồ, hợp đồng 2.0 |
| ZIP độc lập | Giải nén và chạy scripts/run.py với Python -I. version đúng, stocktake đạt. Ý tưởng HRM trả NEEDS_INPUT tại Phase 1, chọn sdlc-inception đầu tiên |

## Thử nghiệm mô hình cục bộ

Qwen2.5 0.5B lượng tử hóa, llama_cpp, temperature 0, tối đa 12 token trả lời. SHA-256 của GGUF là `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`. Bốn đầu vào theo thứ tự cần DISCOVERY, DISCOVERY, DISCOVERY và OTHER.

- [Lượt trực tiếp](model.jsonl) dùng 217 token. Đúng nguyên nhãn 0/4. Câu tiếng Anh đầu tiên đúng ý nhưng thừa văn bản. Hai câu tiếng Việt chọn IMPLEMENT. Yêu cầu dịch trả về tên đầy đủ.
- [Kèm kết quả điều phối](forward.jsonl) dùng 417 token. Đúng nguyên nhãn 0/4. Cả ba ý tưởng được gán IMPLEMENT và yêu cầu dịch vẫn trả về tên đầy đủ.

Không suy rộng từ bốn câu sang mô hình khác. Mô hình chỉ trả nhãn, chưa thực thi công cụ. Không dùng câu trả lời làm quyền ghi. Giữ cổng phê duyệt độc lập. Cần kiểm tra riêng xem host gọi đúng hook, giữ đúng phạm vi khi sang phiên và không sửa tệp trước phê duyệt. Xem [hướng dẫn](../../shared/skill-v2/README.md).

## Tái kiểm tra

Chạy từ gốc mã nguồn trong môi trường thử, không có dữ liệu khách hàng.

```bash
python3 -m unittest discover -s tests
python3 launch.py guide stocktake
python3 launch.py guide benchmark
python3 launch.py guide start 'Tôi muốn xây dựng HRM.'
sha256sum -c reports/SHA256SUMS
```

Kiểm tra hash cần bản checkout Git có đủ ba tệp dist. ZIP mã nguồn chứa wheel và loại trừ bộ cài WSL, checksum ngoài và hai ZIP để tránh tự đóng gói.

## Bộ cài

PowerShell đã qua kiểm tra cú pháp, chọn WSL và payload trong tests/install-wsl.tests.ps1. Trong HOME cô lập trên Linux, chạy phần Bash nâng cấp từ db87a02 rồi chạy lần thứ hai. Cả hai trả health OK, 121 context_maps và Codex CLI báo plugin installed, enabled 44.47.0. Mô phỏng sudo và đăng nhập. Quota trả UNKNOWN. Chưa chạy trên Windows qua khởi động lại, Task Scheduler hoặc một phiên tài khoản Codex thật.
