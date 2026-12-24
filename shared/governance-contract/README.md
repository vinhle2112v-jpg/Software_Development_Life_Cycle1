# Governance Contract 1.0 · SDLC Skills 10.3.0

[Tra cứu 30 module](index.md) · [Schema module](schema.json) · [Schema binding](binding-schema.json) · [Ví dụ 34 sự kiện](../../examples/governance-trip/events.json) · [Cấu hình mẫu](../../examples/governance-trip/policy.json)

## Cài và nâng cấp từ v8 hoặc v9

Giữ bản sao gói cũ, tùy chỉnh riêng và dữ liệu dự án. Thay đồng bộ skills/ và shared/ trong cùng thư mục cha. Không chép đè .spec/. Dùng Skill Contract 2.0 và các hợp đồng phase 1.0. Bản này thêm governance vào từng contract.yaml và governance_version vào registry.yaml. Trình đọc cũ kiểm tra tập khóa tuyệt đối cần cho phép hai trường mở rộng. Khi quay lại v8, khôi phục hai thư mục cùng phiên bản và giữ riêng sổ governance để đối soát. Chưa có nhập tự động lịch sử cũ.

Dùng Python 3.10 trở lên, thư viện chuẩn. Chạy từ gốc gói trong môi trường thử riêng.

```bash
python3 examples/governance-trip/demo.py
G=shared/governance-contract/govern.py
python3 "$G" describe sdlc-definition
python3 "$G" contract ART-03
T=$(mktemp -d)
cp examples/governance-trip/policy.json "$T/"
python3 "$G" event "$T" agent TRIP-01 examples/governance-trip/event.json
python3 "$G" history "$T" agent TRIP-01
python3 -B -m unittest discover -s tests
```

Demo dùng thư mục tạm và chạy tất cả module. Ví dụ dòng lệnh riêng chỉ mở workflow W. Dữ liệu mẫu, biên nhận, seal, mã băm, nguồn và vai trò đều giả lập. Không dùng cấu hình mẫu làm quyền thực tế.

## Tích hợp một skill

1. Host xác thực actor, xác định project, scope bao gồm tính năng hoặc change và môi trường cần tách biệt. Dùng một thư mục riêng cho từng dự án, thường là .spec/governance. Quản trị viên cấp policy.json có cấu trúc như mẫu và bảo vệ quyền ghi. Bỏ thư mục này khỏi Git khi có dữ liệu nội bộ. Tên actor truyền qua CLI chỉ là định danh, không chứng minh danh tính.
2. Đọc binding bằng describe. Các module required phải được xét tại hook liên quan. Tái sử dụng kết quả hợp lệ theo phạm vi. Chỉ tạo sự kiện khi có hoạt động thực tế. Ví dụ chỉ tạo baseline khi thật sự chốt bản, ghi lý do không áp dụng nếu cần. Với conditional, thêm GOV-05 khi cần duyệt, MEM khi thiếu ngữ cảnh, ART khi thay đổi hoặc phụ thuộc, QUA-05 khi có ngoại lệ, RUN-03 khi tạm dừng, RUN-05 khi tranh chấp tài nguyên, OBS khi đo lường hoặc đề xuất cải tiến. Luôn ưu tiên ràng buộc bắt buộc của phase.
3. Đăng ký tham chiếu constitution, profile, policy sau khi người phụ trách xác nhận. Ghi security và các điểm chưa rõ. Host xác minh nội dung nguồn, kiểu dữ liệu thực và quyền đọc. Gọi `preflight ROOT ACTOR SCOPE request.json` theo [mẫu hình dạng đầu vào](../../examples/governance-trip/preflight.json). Thay giá trị inputs bằng ID đã đăng ký cho từng đầu vào thực. Công cụ kiểm tra tên khóa và hiệu lực tham chiếu. Host chịu trách nhiệm đối chiếu ý nghĩa, tính đầy đủ và nội dung của tài liệu. Preflight tính thêm các phụ thuộc module và trả hook áp dụng. Dự toán chưa giữ chỗ ngân sách.
4. Trước mỗi tool, đọc hoặc ghi, kiểm tra chính sách host, quyền người dùng, giới hạn task, quy tắc phase và quyền cục bộ. Dùng authorize với read, draft, write hoặc release để ghi kết quả kiểm tra cục bộ. Quyền cuối cùng là giao của tất cả các cấp. Dừng nếu thiếu căn cứ. Các thao tác thực tế chạy qua host. Kiểm tra lại trước tác động bên ngoài. Không dùng LOCAL_CHECKS_PASSED làm phê duyệt.
5. Ghi từng sự kiện bằng `event ROOT ACTOR SCOPE file.json`. Trường id duy nhất trong scope, op theo bảng tra, cộng đúng các trường của thao tác. Nhận JSON có actor, scope, module, thời gian và hash policy. Khi lỗi CLI trả mã khác 0 và BLOCKED. Host ghi audit riêng cho từ chối và lỗi, kể cả lỗi trước khi ghi được sổ. Kiểm tra history trước khi thử lại một sự kiện có kết quả chưa rõ. Không tự cấp quyền hoặc tự duyệt.
6. Ghi artifact ứng với output khai báo, đặt source là tham chiếu ngoài có phiên bản. Tính digest SHA-256 chữ thường 64 ký tự trên byte thực của nguồn hoặc báo cáo. Ghi revision trỏ bản trước khi sửa, link và depends theo đúng chiều. Dùng evidence và gate trên từng bản. Để hoàn thành run, tạo link từ workflow đến đầu ra chính với relation=result. Chỉ chuyển VERIFYING sang COMPLETED sau khi kiểm tra đầy đủ các đầu ra phụ và gate nghiệp vụ. Với human=true cần approve còn hiệu lực trên đúng bản.
7. Ghi baseline sau khi chạy verify thành công ở phase nguồn và đối chiếu seal. Lịch sử baseline cũ được bảo toàn. Khi dùng lại, so sánh phiên bản hiện hành với phase nguồn, kiểm tra thu hồi, thời hạn, thay đổi chính sách và bằng chứng. Trả kết quả theo Skill Contract 2.0 kèm ID bằng chứng và blockers.

## Quy ước dữ liệu và truy vấn

- `history ROOT ACTOR SCOPE`, `metrics ROOT ACTOR SCOPE`, `module ROOT ACTOR SCOPE GOV-01`. Metrics tổng hợp số sự kiện, điểm chặn và mức dùng. metric lưu các chỉ số nghiệp vụ bổ sung. Để tính tỷ lệ cần xác định mẫu số và khoảng thời gian từ history.
- `trace ROOT ACTOR SCOPE ID` duyệt liên thông hai chiều theo các cạnh có cấu trúc. `deps ROOT ACTOR SCOPE ID` trả tập phụ thuộc gồm cả gốc. Dùng link cho các liên hệ cần truy vấn, kể cả khi đã có ID trong văn bản. Thiếu liên kết là chưa biết. Liên kết giữa các scope cần nguồn ngoài đã xác minh và tham chiếu cục bộ.
- `live ROOT ACTOR SCOPE ID` kiểm tra riêng hạn Unix giây UTC, thu hồi và hash policy của bản ghi. Không suy ra snapshot đang được triển khai. Thay policy yêu cầu đánh giá lại. Bản ghi policy hay constitution mô tả quyết định, chỉ cấu hình policy.json do người quản trị kiểm soát mới thay đổi quyền máy.
- `status ROOT ACTOR SCOPE W` theo dõi PLANNED → RUNNING → VERIFYING → COMPLETED. Có thể chuyển RUNNING hoặc VERIFYING sang BLOCKED hoặc FAILED. Từ BLOCKED có thể về RUNNING. Dùng checkpoint để tạm dừng khi RUNNING. Nếu external=UNKNOWN, ghi audit có action bằng ID checkpoint, outcome=RECONCILED sau khi đối soát. Dùng ID audit làm receipt của resume. CLEAR cho phép receipt=none. So digest, chính sách, quyền, nguồn hiện thời trước resume.
- Context level 0–7 lần lượt là quy tắc lõi, hồ sơ, trạng thái, workflow, tính năng, task, code và lịch sử. Chỉ đưa các tóm tắt cần thiết vào prompt. Ghi alternatives cách nhau bởi dấu |. assumption dùng UNKNOWN, CONFLICTING hoặc RESOLVED theo cùng statement. Risk dùng LOW, MEDIUM, HIGH, CRITICAL và OPEN hoặc MITIGATED theo risk_id. Security dùng PASS, FAIL, UNKNOWN theo control.
- Gate lấy danh sách ID evidence hoặc waiver. Mỗi check bắt buộc phải có PASS mới nhất trên bản tương ứng hoặc ngoại lệ hợp lệ. Các check security, authority và approval không được miễn. Không cho phép miễn điều kiện bắt buộc khác trong policy. Kết quả nghiệp vụ của phase vẫn có thể chặn công việc. Phê duyệt không tự chuyển sang revision mới.
- Usage dùng số nguyên không âm. Chọn một đơn vị chi phí cố định cho dự án. Ghi một lần cho mỗi khoản sử dụng, measured nếu có số đo, estimated khi thiếu. Không ghi lại cùng khoản cho cả hai. Host chia hạn mức cho lời gọi con và giữ chỗ khi chạy song song. Nếu vượt hạn mức, dừng, ghi audit phần vượt và đối soát số thực ở host. Lock có hiệu lực giữa các scope cùng sổ, chỉ chủ khóa mở. Không tự phá khóa khi mất phiên.

## Nguồn dữ liệu chính thức và giới hạn

Phase 1 giữ hồ sơ phạm vi và research. Phase 2–4 giữ spec, thiết kế và kế hoạch đã chốt. Phase 5 giữ thực thi và bằng chứng code. Phase 6 giữ deployment, operations và release. Phase 7 giữ change, maintenance và kết quả đóng. Sổ này lưu tham chiếu và trạng thái workflow cục bộ. Không chỉnh sửa các snapshot đã niêm phong. Giữ nguyên writer của từng phase, kể cả việc Phase 5 tiếp quản ghi thực thi từ Phase 4.

Runtime hỗ trợ ghi nhận, kiểm tra và truy vấn cục bộ. Hook là giao diện tích hợp do host gọi, chưa có bộ tự động chặn mọi lệnh của agent. Không có tự động phân tích ngôn ngữ chính sách, kiểm chứng pháp lý, xác thực biên nhận, chạy test sản phẩm, gửi thông báo hay triển khai. Người có quyền sửa trực tiếp DB hoặc cấu hình có thể vượt kiểm soát cục bộ. Dùng dịch vụ xác thực và kho bất biến bên ngoài khi cần bảo đảm độc lập. SQLite dùng giao dịch ghi tuần tự và kiểm tra lại chuỗi băm khi đọc. Phù hợp sổ nhỏ trên máy cục bộ. Không dùng như khóa phân tán.

Lọc bí mật và dữ liệu cá nhân trước khi ghi. Lưu ID thay vì nội dung nhạy cảm. Sao lưu nhất quán SQLite và policy theo quy định lưu giữ, kiểm tra khả năng phục hồi định kỳ. Không sửa log tại chỗ. Lập sự kiện đính chính và gắn liên kết tới bản cũ. Quản trị viên phụ trách lưu trữ và xóa theo hạn, không có lịch xóa tự động.
