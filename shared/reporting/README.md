# Báo cáo, đối chiếu và nghiệm thu · v10.3.0

[Ví dụ qua các lần sửa](../../examples/reporting/review.md) · [16 phần báo cáo và 12 cơ chế](catalog.json) · [CLI](../../skills/sdlc/sdlc.py) · [Chạy thử](../../examples/reporting/demo.py)

Khi đọc báo cáo, kiểm tra đúng scope và phiên bản đầu tiên. Xem phần việc cần xem xét, các dòng VIOLATED, MISSING, PARTIAL, UNVERIFIED hoặc STALE và liên kết tới bằng chứng. Sau khi chỉnh sửa, xem delta rồi xác nhận đúng phiên bản mới. Chỉ người được ủy quyền mới ghi nhận quyết định.

## Nâng cấp

Sao lưu sổ SQLite và cấu hình, hoàn tất hoặc đối soát lượt v10.2 trước khi thay đồng bộ skills/ và shared/. Skill Contract 1.8 mở rộng trường báo cáo của 121 skill. Các hợp đồng nghiệp vụ, Governance và Runtime vẫn dùng 1.0. Không tự tạo báo cáo hồi tố cho các lượt trước v10.3 vì thiếu dữ liệu nguồn. Cấu hình policy mới làm thay đổi hash của policy, cần xác minh lại các hồ sơ phụ thuộc. Thử trong thư mục riêng trước khi dùng thật. Yêu cầu Python 3.10 trở lên.

Chạy từ gốc gói bằng `python3 -B examples/reporting/demo.py`. Chương trình dùng sổ tạm, dữ liệu giả lập, không gửi ra ngoài. Năm bản lần lượt ghi nhận sai lệch, yêu cầu sửa, kiểm chứng mới, đóng phản hồi và nghiệm thu. [Bản JSON cuối](../../examples/reporting/report.json) dùng cùng dữ liệu với [bảng đối chiếu](../../examples/reporting/compliance.json). ID và biên nhận minh họa không dùng được cho phiên thật.

## Bốn contract 1.0

| Schema | Cách dùng |
|---|---|
| [Report](report.schema.json) | Kết quả theo scope, ID, revision, digest, trạng thái, số liệu, delta và lịch sử |
| [Compliance](compliance.schema.json) | Ma trận rule và bằng chứng, mức bao phủ, phiên bản chốt và điểm chặn |
| [Feedback](feedback.schema.json) | Phản hồi của người duyệt, loại vấn đề, rule, lý do và biên nhận |
| [Acceptance](acceptance.schema.json) | Quyết định trên đúng bản đã xem và điều kiện đi kèm |

## Đưa các rule đã chốt vào sổ

1. Xác định toàn bộ yêu cầu, quy tắc, AC, chính sách và ràng buộc phạm vi áp dụng. Host lập danh sách theo [định dạng](rule-format.json), xem [mẫu](../../examples/reporting/rules.json). Mỗi rule có ID duy nhất, kind, text, skill tạo đầu ra và check là tên phép kiểm. Dùng * khi phép kiểm áp dụng cho mọi đầu ra chính. Không dùng * để tùy chọn bằng chứng tốt nhất.
2. Đặt danh sách vào policy.json dưới reporting, tiếp theo là khóa scope, sau đó là rules. Trong cùng cấu hình đặt baseline bằng ID dự kiến của sự kiện baseline. Chốt policy trước khi ghi sổ. Ghi artifact hợp lệ có digest của cả danh sách bằng hàm digest(rules) trong core/engine.py, sử dụng SHA-256 của JSON sắp xếp khóa, UTF-8 theo govern.encoded. Dùng nguồn thật cho artifact, kiểm tra, phê duyệt và niêm phong bằng Governance. Xem setup trong demo để biết thứ tự. Không dùng biên nhận giả cho dự án thật.
3. Các ngoại lệ về phạm vi cần nằm trong danh sách đã duyệt. disposition nhận NOT_APPLICABLE, SUPERSEDED, CONFLICTING hoặc OUT_OF_SCOPE cùng reason. Hai trạng thái đầu loại khỏi mẫu số. Hai trạng thái sau chặn nghiệm thu. Waiver phải còn hiệu lực trong gate, được phép trong chính sách và chỉ cho nghiệm thu có điều kiện. Không miễn kiểm soát bắt buộc.
4. Host ghi evidence gắn với đúng ID artifact và check. Phép kiểm mới nhất quyết định kết quả. Kiểm tra mọi đầu ra chính tương ứng. Thiếu bằng chứng khác với thiếu đầu ra. Có rule đã chốt nhưng không có đầu ra tương ứng thì MISSING. Có đầu ra mà không có rule áp dụng thì chặn OUT_OF_SCOPE. Chưa có baseline rule hợp lệ thì báo UNVERIFIED và không nhận nghiệm thu. Không dùng tỷ lệ pass chung để thay cho đối chiếu.
5. Host đối chiếu danh sách với nguồn và kiểm tra ý nghĩa của bằng chứng. Runtime không tự trích xuất toàn bộ rule từ văn bản, không chứng thực nội dung file ngoài, không tự nhận diện mọi thay đổi ngoài phạm vi code. Dùng sdlc-spec-compliance và review độc lập cho kiểm tra hai chiều. Tạo các phép kiểm về diff hoặc phạm vi khi cần. Đánh dấu dữ liệu của cả scope riêng với dữ liệu của từng lượt.

## 12 cơ chế

| ID | Hoạt động |
|---|---|
| REP-01 | Tạo snapshot khi return kể cả chờ duyệt, pause, cancel, abandon hoặc reuse được commit. Lỗi giao dịch được hoàn tác và host cần ghi audit từ chối riêng. |
| REP-02 | Gộp những run được chỉ định trong một scope. Chọn một trong skill, task, execution, feature, phase, change, release, project. Host xác minh danh sách và phạm vi. Không tự đọc dự án khác. |
| REP-03 | Đối chiếu rule với đầu ra theo skill và tên check. |
| REP-04 | Thống kê từng trạng thái, tổng và số áp dụng. Đọc tỷ lệ cùng baseline_valid và blockers. |
| REP-05 | Gom thiếu sót vào RPT-15. Không tự suy diễn kết quả đạt. |
| REP-06 | Gắn ID bằng chứng và đầu ra vào từng dòng, tra nguồn qua RPT-10 và RPT-13. |
| REP-07 | Lưu bản JSON nối tiếp trong reports cùng SQLite với Governance. Không sửa, xóa qua API. Xác minh chuỗi digest qua report-history. |
| REP-08 | So rule thêm, bỏ, đổi trạng thái, thay bằng chứng, lượt thay thế và phản hồi giữa hai bản. |
| REP-09 | Phản hồi FIX, CHANGE, VERIFY và EXPLAIN lần lượt đề xuất sửa lỗi, quản lý thay đổi, kiểm chứng và tra quyết định. Chuyển ID tới skill đích qua host. |
| REP-10 | Kiểm tra vai trò, quyền, độc lập với người chạy, digest, revision, trạng thái, phản hồi và điều kiện nghiệm thu. |
| REP-11 | Thay lượt lỗi bằng lượt mới, kiểm chứng lại và đóng từng phản hồi bằng RESOLVE. |
| REP-12 | REP-0 chỉ trạng thái và digest. REP-1 thêm tổng quan. REP-2 có ma trận. REP-3 đủ 16 phần. Mặc định chọn 1–3 theo rủi ro và sai lệch. Mọi mức dùng cùng snapshot. |

## Các lệnh dành cho người duyệt

Đặt G là thư mục Governance chứa policy.json và ledger.sqlite. A là ID người được host xác thực, có quyền đọc sdlc trong scope S. ID là mã run do v10.3 tạo hoặc mã nhóm bắt đầu bằng @. Thay giá trị dưới đây bằng dữ liệu cục bộ.

```bash
CLI=skills/sdlc/sdlc.py
G=.spec/governance
A=reviewer
S=SCOPE-01
ID=RUN-01
python3 "$CLI" report "$G" "$A" "$S" "$ID" REP-2 > review.md
python3 "$CLI" report "$G" "$A" "$S" "$ID" json > review.json
python3 "$CLI" report "$G" "$A" "$S" "$ID" compliance
python3 "$CLI" report "$G" "$A" "$S" "$ID" RPT-15
python3 "$CLI" report "$G" "$A" "$S" "$ID" delta
python3 "$CLI" report-history "$G" "$A" "$S" "$ID"
python3 "$CLI" revision-report "$G" "$A" "$S" "$ID" 1
```

report tính lại hiệu lực và ghi revision mới khi căn cứ thay đổi, kể cả khi có cập nhật trong scope. revision-report đọc bản lịch sử. Chỉ dùng bản hiện hành để quyết định. Các phần decisions, changes, resources, deviations, pending cũng có thể truy vấn riêng. Thông tin về quyết định, giả định, rủi ro và chính sách có nhãn context=scope, không nhất thiết do một run tạo ra.

### Yêu cầu sửa và nghiệm thu

Dùng cùng cú pháp `python3 "$CLI" LỆNH "$G" "$A" "$S" "$ID" FILE.json`.

- aggregate tạo báo cáo có ID như @F-01 với tệp `{"level":"feature","runs":["RUN-01","RUN-02"]}`. Mỗi run trong nhóm chỉ xuất hiện một lần. Nên dùng ID nhóm ổn định ngay từ đầu khi dự kiến sửa nhiều vòng.
- feedback nhận [mẫu](../../examples/reporting/feedback.json). Sao chép chính xác scope, report_id, revision và digest từ báo cáo vừa đọc. Dùng ID duy nhất, biên nhận xác thực, rule tương ứng hoặc * cho cả phạm vi. Dùng reference bằng NONE khi mở, ID phản hồi gốc khi đóng. FIX giữ nguyên rule. CHANGE yêu cầu quy trình duyệt baseline mới. Với câu hỏi chỉ cần giải thích, tra RPT-08 trước khi tạo phản hồi chính thức.
- rework chỉ dùng trên báo cáo nhóm. Gửi `{"digest":"<bản nhóm đang xem>","replace":"RUN-01","with":"RUN-03"}`. Lượt thay thế phải cùng intent, bắt đầu sau bản trước, đã hoàn thành và do host xác minh đúng phạm vi. Xem delta. Lượt gốc và report cũ vẫn được giữ nguyên. Quyết định trên báo cáo run và nhóm có phạm vi riêng, không dùng việc đổi ID để né phản hồi.
- feedback với action RESOLVE cần bằng chứng PASS được ghi sau phản hồi trên các rule liên quan. CHANGE cần có baseline hợp lệ mới. Nếu thay đổi danh sách rule trong policy, phải xác minh lại và tạo lượt thay thế. Không tự đóng phản hồi khi code vừa sửa xong.
- acceptance nhận [mẫu](../../examples/reporting/acceptance.json). Chỉ ACCEPTED khi COMPLETED và COMPLIANT, không còn phản hồi mở và không có miễn trừ. CONDITIONALLY_ACCEPTED cần danh sách điều kiện cụ thể. Từ chối bằng REJECTED, mở lại bằng REOPENED. CHANGES_REQUESTED cần có feedback. Các lệnh accept, reject, reopen, request-changes yêu cầu action trùng khớp. Mỗi lần gửi lại phải tra revision mới.
- Chỉ host được cung cấp danh tính. Cần human=true, quyền approve, quyền read đối với sdlc và người duyệt khác actor thực thi. Các bước rework, phản hồi, quyết định đều lưu phiên bản. Lệnh không gửi thông báo ra ngoài, không tự sửa code và không thay thế quyền triển khai.

## Giới hạn

Không đưa bí mật hay dữ liệu nhạy cảm vào request.text, rule, lý do, nguồn hoặc biên nhận. Các trường này có thể xuất hiện trong báo cáo. Sổ cục bộ phụ thuộc xác thực của host. Người có quyền trực tiếp trên SQLite hoặc policy có thể vượt qua kiểm soát. Dùng lưu trữ bất biến độc lập khi cần. Tổng hợp chỉ trên các run được chọn cùng scope. Không tự nhập sổ của host ngoài, không tự hợp nhất nhiều môi trường. Thống kê tài nguyên chỉ gồm sự kiện đã ghi. Khi có lỗi trước commit, dùng status và audit của host để tra tình trạng. Kết quả nghiệm thu không tự phê duyệt phát hành.


Đọc [Engineering Knowledge 13.6](../../engineering/README.md) để tra nguồn quyết định, phiên bản tài nguyên và điểm chặn của hồ sơ kỹ thuật.
