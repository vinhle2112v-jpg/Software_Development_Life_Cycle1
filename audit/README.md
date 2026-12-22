# Framework Audit, Validation & Real-World Simulation · v31.12.0

Đọc [báo cáo v30](REPORT-v30.md) trước khi dùng. Bản v31 bổ sung công cụ kiểm tra. Các phát hiện trong v30 được giữ nguyên để so sánh hồi quy, không có sửa tự động hoặc phê duyệt tự động. Không dùng dữ liệu người dùng thật trong lab.

## Chạy từ ZIP

Dùng Python 3.10 trở lên trong môi trường riêng. Cài PyYAML và jsonschema phiên bản hỗ trợ Draft 2020-12 khi chạy inventory hoặc all. Bộ đếm tùy chọn cần Node và js-tiktoken 1.0.21 tìm được từ audit/measure.cjs hoặc NODE_PATH. Khi thiếu bộ đếm, chỉ trả ESTIMATED. Chỉ chạy trên cây nguồn tin cậy vì replay và bộ test thực thi Python của cây đó. Dùng thư mục mới cho mỗi lượt. Không đặt kho chứa kết quả lâu dài trong cây nguồn cần kiểm toán.

~~~sh
python3 -m pip install PyYAML jsonschema
python3 launch.py doctor
python3 launch.py audit report
python3 launch.py audit findings
python3 launch.py audit impact F01
python3 launch.py audit remediation F03
python3 launch.py audit acceptance
python3 launch.py simulation catalog
python3 launch.py simulation run SIM-01
python3 launch.py simulation run-all
python3 launch.py simulation failure FI-12
python3 launch.py simulation recovery-test
python3 launch.py benchmark routing
python3 launch.py benchmark tokens
python3 launch.py benchmark reuse
~~~

Mặc định report, acceptance và findings đọc ảnh chụp v30 trong baseline-v30, ngay cả khi CLI là v31. Để chạy lại từ đầu, giải nén cả hai phiên bản. Thay SOURCE30 bằng thư mục sdlc-skills của v30. Thay LAB bằng đường dẫn tuyệt đối tới thư mục trống đã tạo. Dùng cùng phiên bản Python, công cụ và tokenizer để so sánh. Không dùng thư mục đang chứa mã sản phẩm để chạy mô phỏng.

~~~sh
python3 audit/replay.py SOURCE30 LAB/run30
python3 launch.py --root LAB audit all run31
python3 launch.py --root LAB audit report run31 AR-13
python3 launch.py --root LAB audit findings run31
python3 launch.py --root LAB audit impact run31 F01
python3 launch.py --root LAB audit acceptance run31
python3 launch.py --root LAB benchmark compare run30 run31
python3 launch.py --root LAB simulation checkpoint cp.json 3
python3 launch.py --root LAB simulation resume cp.json
~~~

audit all chạy kiểm kê, unittest, 12 hồ sơ, probe chuyên sâu, thử nghiệm liên pack, đo token và xuất báo cáo. replay dùng mã kiểm toán hiện tại với framework đích tin cậy, cô lập import bằng tiến trình riêng. replay trả mã thành công khi tạo được hồ sơ. Đọc acceptance để biết quyết định. audit acceptance và audit all trả mã 2 khi BLOCKED, kể cả khi ghi báo cáo thành công. Các lệnh chẩn đoán trả dữ liệu riêng, không thay gate. Lệnh simulation failure chạy test bằng tên chính xác trong module được định tuyến và yêu cầu test đó đạt. FI là chỉ mục đến test hồi quy, không cộng một lần nữa vào tổng số test.

Các lệnh audit inventory, structure, skills, governance, contracts, dependencies và engineering dùng cùng lượt quét tĩnh. audit orchestrator chạy probe hành vi. audit regression chạy unittest. audit rules in 64 nhóm. benchmark context và tokens đo cùng nội dung items khi phân trang. benchmark reuse đếm trang trùng chính xác, không suy ra số lần trúng cache của nhà cung cấp.

## 13 mốc tích hợp

| Mốc | Đầu ra trong bản tích lũy |
|---|---|
| 31.0 | 16 schema, kiểm tra các trường lõi của từng loại bản ghi khi ghi archive |
| 31.1 | Kiểm kê file, SHA-256, Markdown, schema, wheel, registry |
| 31.2 | Kiểm tra hợp đồng, input/output tham chiếu và định tuyến trực tiếp 120 skill cùng một orchestrator |
| 31.3 | Đối chiếu binding Governance và test chuyển bước, vai trò, approval |
| 31.4 | Truy vết quy tắc, test, baseline và phụ thuộc |
| 31.5 | Ma trận intent, lựa chọn resource, đồ thị pack và phát hiện chọn thừa |
| 31.6 | Đếm token ngoại tuyến, context và trang tái sử dụng |
| 31.7 | Probe security, liên pack và test tích hợp host ở mức CLI |
| 31.8 | 12 hồ sơ và 240 ca biên theo chỉ số, cộng các ca điều phối và thay đổi |
| 31.9 | 20 chỉ mục FI, lưu và tiếp tục theo ranh giới dự án |
| 31.10 | So sánh kết quả theo ID, mất ca, đổi kỳ vọng và regression |
| 31.11 | AR-01 đến AR-16, nguyên nhân giả định, chủ xử lý và hướng sửa |
| 31.12 | Báo cáo tích lũy, kết luận có điều kiện và gói cài đặt |

## Cách đọc dữ liệu

- results.json là bản ghi đầy đủ. AR-01 đến AR-16 là các góc nhìn. metrics.json gồm M01 đến M12. contracts.json ghi số bản ghi đã đối chiếu theo VC. integrity.json kiểm tra thay đổi vô ý trong thư mục. Lưu digest gốc ở nơi riêng được kiểm soát nếu cần chống thay thế cả manifest.
- AUD-01 đến AUD-64 liên kết test đại diện. PASS ở mức probe chỉ có nghĩa test liên kết đạt. Độ mới nguồn, chất lượng chuyên môn, privacy thực tế và hành vi của mô hình cần người có thẩm quyền đánh giá tiếp. Kiểm kê định tuyến và đọc contract không chứng minh từng skill đã thực hiện xong nghiệp vụ.
- Fixture trong simulation/projects chứa kỳ vọng độc lập. required và excluded là nhãn cấp pack. controls và avoid là nhãn cấp tài nguyên. Mục ngoài nhãn chưa chấm. Các rule thay đổi cần phê duyệt trước khi cập nhật fixture. Không lấy kết quả thực tế làm kỳ vọng. Fixture chỉ dùng tên LOGIN làm khóa kỹ thuật cho helper baseline có sẵn. Tham số quy trình sử dụng ID riêng cho từng hồ sơ. Các nội dung filler không phải đặc tả sản phẩm.
- Checkpoint lưu các dự án đã hoàn tất, chỉ mục kế tiếp, dấu phiên bản và digest. Resume kiểm tra lại trước khi chạy tiếp. Chức năng này không khởi động tiến trình nền khi đóng phiên.
- L1 kiểm tra tĩnh, L2 CLI/runtime, L3 mô phỏng, L4 agent tự thực hiện end-to-end và L5 vận hành được phép. Trạng thái của quy tắc tăng từ DOCUMENTED qua CONFIGURED, IMPLEMENTED, ENFORCED đến VERIFIED theo bằng chứng. Không suy ra mức thực thi từ số tệp.
- Ưu tiên P0 cho mất quyền kiểm soát hoặc dữ liệu, P1 cho thiếu điều kiện trọng yếu, P2 cho chất lượng, P3 cho vấn đề nhỏ, P4 cho cải tiến. Kết luận BLOCKED khi có P0/P1 và PENDING khi cần duyệt. Không có thao tác tự chuyển sang ACCEPTED. Giữ chính sách và quyết định chốt của dự án trong Governance.
- Với P0/P1, mở Change Request, xác nhận phạm vi và tái hiện theo evidence. Lập test âm và dương, xin duyệt nếu thay policy, sửa trên nhánh riêng rồi chạy lại cả suite. Đóng khi người có thẩm quyền xác nhận, lưu bằng chứng cũ và mới. Các lệnh impact và remediation chỉ đọc hồ sơ đề xuất.

