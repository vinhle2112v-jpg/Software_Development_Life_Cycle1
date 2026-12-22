# Bằng chứng kiểm tra bản phân phối 33.0.0

[Kết luận và giới hạn](SUPERVISOR.md) · [Đối chiếu sáu phát hiện](recheck-v33.json) · [Dữ liệu chi tiết](v33.0.0/results.json) · [Mã kiểm tra tệp](SHA256SUMS-v33)

Kiểm toán từ bản giải nén sạch với 1781 tệp, 3643 liên kết, 116 schema và 1768 tệp so byte trong wheel. Python 3.12.14. Bộ unittest đạt 340 bài trong 52.943 giây. Không có lỗi kiểm kê. Trạng thái PENDING.

## Ma trận mô phỏng

| Mã | Hồ sơ | Đạt | Tổng |
|---|---|---:|---:|
| SIM-01 | Landing Page | 60 | 60 |
| SIM-02 | Blog | 58 | 58 |
| SIM-03 | Todo | 56 | 56 |
| SIM-04 | Chia tiền | 58 | 58 |
| SIM-05 | Authentication | 58 | 58 |
| SIM-06 | E-commerce | 57 | 57 |
| SIM-07 | SaaS | 57 | 57 |
| SIM-08 | Chat | 56 | 56 |
| SIM-09 | Mobile offline | 56 | 56 |
| SIM-10 | AI Assistant | 55 | 55 |
| SIM-11 | Distributed Orders | 59 | 59 |
| SIM-12 | Legacy | 56 | 56 |

## Kiểm tra bổ sung

| Mã | Phép thử | Kỳ vọng | Quan sát | Kết quả |
|---|---|---|---|---|
| T1 | Kiểm tra tồn tại ID task/test khi duyệt hồ sơ kỹ thuật | True | True | PASS |
| T2 | Kiểm tra tham chiếu CP-16 không tồn tại ngay khi đối chiếu | BLOCKED | BLOCKED | PASS |
| T3 | Sai frontend endpoint | True | True | PASS |
| T4 | Sai backend method | True | True | PASS |
| T5 | Sai backend limit | True | True | PASS |
| T6 | Mapping vật lý ghi 50, bản đồ logic vẫn là 100 | True | True | PASS |
| T7 | Tham chiếu requirement không tồn tại | True | True | PASS |
| T8 | Website tĩnh chỉ có public, web và bật backend_review | False | False | PASS |
| T9 | Kế hoạch đã route có tách biệt quyền phát hành | True | True | PASS |
| I1 | Chỉ nghiên cứu dự án | research | research | PASS |
| I2 | Sửa lỗi hiển thị | fix | fix | PASS |
| I3 | Đổi màu nút đăng nhập | change | change | PASS |
| I4 | Tiếp tục công việc hôm qua | resume | resume | PASS |
| I5 | Tạm dừng và lưu trạng thái | pause | pause | PASS |
| I6 | Hãy giải thích kiến trúc hiện tại | read | read | PASS |
| I7 | Xem lịch sử thay đổi | history | history | PASS |
| I8 | Thêm đăng nhập Google | feature | feature | PASS |

Dùng bản lịch sử 83ddfec nếu chạy lại lệnh v33.

```sh
sha256sum -c reports/SHA256SUMS
python3 launch.py audit recheck reports/v33.0.0
python3 launch.py audit report reports/v33.0.0
```
