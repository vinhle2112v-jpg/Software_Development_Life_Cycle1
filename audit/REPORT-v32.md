# SDLC Skills v32.11.0 · Báo cáo khắc phục và tái kiểm toán

**Đề xuất nghiệm thu PENDING.** Năm phát hiện đã được sửa và kiểm thử lại trong phạm vi bên dưới. F09 còn mở. Chưa cấp quyền triển khai. Bản gốc v31.12.0 nằm tại commit 8e34853b64d0e22b7523f2ff99e18e8d9b0f0930. Đợt kiểm toán cũ dùng v30.0.0 làm đối chứng. Xem [hướng dẫn](GUIDE-v32.md), [kết quả Click](pilots/click.json) và [kết quả Requests](pilots/requests.json).

## Phạm vi phiên bản

Các mốc được tích hợp trong một lần phát hành v32.11.0. Mỗi hàng mô tả phần việc, không phải bản phát hành độc lập.

| Mốc | Thực hiện | Kiểm chứng |
|---|---|---|
| 32.0 | Theo dõi F01–F05 và F09 từ baseline bất biến | audit recheck đọc archive, so ID đã mất, hồi quy và trạng thái |
| 32.1 | Kiểm tra nguồn theo project, scope, feature và version | Chặn nguồn sai phạm vi, sai phiên bản hoặc thiếu |
| 32.2 | Đưa loại, ID và digest của bản ghi vào basis | Thay đổi nội dung làm mất hiệu lực quyết định cũ |
| 32.3 | CP-16 kiểm tra nguồn và SHA-256 tệp | Sai loại, nguồn lạ và thay đổi tệp bị chặn |
| 32.4 | Kiểm tra khai báo length và thử snapshot SQLite | Giới hạn 100 đạt, 50 và 101 bị chặn, bản gốc nguyên vẹn |
| 32.5 | Thu hẹp định tuyến web tĩnh có quota rỗng | 55 dương đúng, 67 âm đúng trên 122 nhãn |
| 32.6 | Phân biệt yêu cầu đổi, thêm tính năng, giải thích, tạm dừng | 8/8 câu tiếng Việt đúng mục đích trên bộ mẫu |
| 32.7 | Hiệu chỉnh dự báo riêng trang tóm tắt, giữ mức dự phòng cũ | 20 trang, đo offline và tách phép tính chi phí theo biên nhận |
| 32.8 | Cài plugin Codex, CLI, MCP và kiểm tra biên nhận | Đã chạy host cục bộ. Chưa có phiên agent độc lập hoàn chỉnh |
| 32.9 | Chạy thử trên hai mã nguồn thật và 12 hồ sơ mô phỏng | Kết quả pilot bên dưới |
| 32.10 | Chạy hồi quy và tái kiểm toán | 324 kiểm thử, 16 báo cáo, đối chiếu baseline |
| 32.11 | Kiểm tra cài mới, nâng cấp, rollback, trạng thái nghiệm thu | doctor OK, khôi phục lock 31.12.0, chưa duyệt phát hành |

## Kết quả

| Phép đo | v30 | v32 |
|---|---:|---:|
| Kiểm thử hồi quy | 305/305 | 324/324 |
| Mô phỏng 12 hồ sơ | 685/686 | 686/686 |
| Kiểm tra bổ sung | 8/17 | 17/17 |
| Sai lệch định tuyến có nhãn | 1/122 | 0/122 |
| Ca biên chỉ số và bằng chứng, nằm trong mô phỏng | 240/240 | 240/240 |
| Tệp bằng chứng bị thay đổi được chặn | 5/5 | 5/5 |
| Ước tính token trên 20 trang | 58.405 | 43.807 |
| Đếm offline o200k_base | 43.952 | 43.952 |

Bộ test v31 có 314 bài. V32 bổ sung 10 bài. Các nhóm có giao nhau. Bài liên pack có 20 kết quả frontend, 17 backend, 22 database, 38 security và 120 chuyên môn khác. Tổng 217 kết quả giả lập. Các ngưỡng cố định và quyền phê duyệt vẫn được kiểm tra. Thay đổi basis theo phiên bản là dự kiến. Sai số ước lượng trên bộ hiệu chỉnh giảm từ +32,9% xuống −0,33%. Số token thật của các trang giữ nguyên. Chưa có bộ đo độc lập cho dạng nội dung khác.

## Phát hiện và giới hạn

- F01 P1 đã kiểm thử lại. Task và test của bảo mật, các tham chiếu chuyên môn, requirement của security và data contract phải có nguồn đúng loại. Hồ sơ cũ cần khai báo trace và trình lại quyết định. Không tự tạo dữ liệu để lấp chỗ thiếu. Mô tả tự do chưa được xác thực ngữ nghĩa.
- F02 P2 đã kiểm thử lại. CP-16 đối chiếu ID và tệp. Giá trị hash không xác nhận người phát hành hay tính đúng đắn của báo cáo.
- F03 P1 đã kiểm thử lại trong phạm vi chuỗi TEXT Unicode và SQLite. Lệnh physical độc lập kiểm tra biên của snapshot do người vận hành cung cấp. Chưa kiểm chứng migration thật của ứng dụng khác, kiểu dữ liệu khác, nhiều ràng buộc hoặc PostgreSQL/MySQL. Không suy ra mọi release đã có bằng chứng physical.
- F04 P2 đã kiểm thử lại. Bỏ kích hoạt Backend do quota rỗng ở web tĩnh. Các tín hiệu máy chủ, yêu cầu bắt buộc và phụ thuộc vẫn được xét.
- F05 P2 đã kiểm thử lại trên mẫu. Bộ định tuyến dựa trên mẫu câu, không chứng minh hiểu mọi cách diễn đạt. Xem trước không thực thi lệnh.
- F09 P2 còn mở. Cần một phiên agent độc lập trên dự án được phép, kết quả triển khai, rollback, theo dõi và phê duyệt độc lập cùng revision. Chưa có môi trường vận hành được chỉ định hoặc biên nhận nhà cung cấp. Chưa xác nhận L4/L5. Không tự động đóng phát hiện.

## Thử nghiệm trên dự án thật

Đã dùng hai checkout công khai do người thực hiện chọn để tránh thay đổi dự án của bên khác. Thực hiện onboard, install, doctor, MCP stdio initialize và tools/list, xem trước ba yêu cầu, chạy test có chọn lọc trong checkout và kiểm tra không đổi tệp Git theo dõi. Không gửi commit cho hai dự án. Các bài test đo hành vi mã nguồn gốc trong môi trường đã cài framework, không chứng minh framework cải thiện chất lượng code.

| Dự án | Commit | Kết quả | Token yêu cầu / trả về |
|---|---|---|---|
| pallets/click 8.2.1 | fd183b2ced1cb5857784fe7fb22f4982f671f098 | 101 đạt | 222 / 1.416 |
| psf/requests 2.32.5 | b25c87d7cb8d6a18a37fa12442b5f883f9e41741 | 208 đạt, 13 bỏ qua, 6 cảnh báo | 222 / 1.416 |

Lượt đầu Click gặp lỗi thu thập do pytest mới. Requests có 6 lỗi vì môi trường proxy. Lượt xác nhận dùng pytest 8, bỏ hai biến no_proxy và NO_PROXY riêng trong tiến trình test. Không sửa test của upstream. Thời gian trong JSON là thời gian thực thi tiến trình pytest, phụ thuộc máy chạy.

Codex CLI 0.172.0-alpha.2 đã cài plugin qua marketplace local trong CODEX_HOME biệt lập. Các cuộc gọi MCP do script kiểm tra gửi trực tiếp. Không có lượt sinh mã độc lập qua mô hình bên ngoài. Tổng 3.276 token là kích thước thông điệp JSON-RPC được đếm offline, không phải token tính tiền. Chi phí dịch vụ và tổng chi phí phiên chưa xác định. Giá trị null không có nghĩa là miễn phí.

## Truy vết

Các lượt trung gian phát hiện dữ liệu giả lập thiếu nguồn, digest cũ trong bài liên pack, lỗi trùng tên hàm route ở ask và trùng module khi chạy unittest chung. Đã sửa, chạy lại và giữ nguyên kỳ vọng nghiệp vụ. Thư mục reports/v32.11.0 trong Git lưu bằng chứng tái kiểm toán bản ZIP, tách khỏi nội dung được đo để tránh tự tham chiếu. Đối chiếu từ gốc repo bằng lệnh dưới.

```sh
python3 launch.py audit recheck reports/v32.11.0
```
