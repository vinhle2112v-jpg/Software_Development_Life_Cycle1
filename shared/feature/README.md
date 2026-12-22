# Feature Specification & Contract Management · v31.12.0

Mỗi chức năng có một ID ổn định, phạm vi riêng, hai bản chốt và chuỗi bằng chứng. Skill Contract 1.8 giữ nguyên phiên bản và có thêm liên kết Feature Contract 1.0. Hồ sơ chức năng bổ sung cho hồ sơ phase. Cả hai lớp kiểm soát đều áp dụng.

| Mốc | Chức năng có thể kiểm tra |
|---|---|
| 12.0.0 | init, add, list, phân cấp module, parent, phụ thuộc và chống chu trình |
| 12.1.0 | Quy chuẩn theo nhóm, kế thừa, khóa trường, lý do ngoại lệ |
| 12.2.0 | Chọn 36 nhóm theo tín hiệu và rủi ro, tạo mẫu, phân loại câu hỏi |
| 12.3.0 | Schema API, data, validation, UI, logic, security, quota, routing, input và output |
| 12.4.0 | Kiểm tra thiếu, xung đột, hai bản chốt và quyền phê duyệt qua Governance |
| 12.5.0 | Truy vết, đối chiếu, lưu phiên bản, phân tích ảnh hưởng và chặn phát hành khi bằng chứng sai |

Xem [36 nhóm](catalog.json), [24 cơ chế và lệnh tương ứng](mechanisms.json), [ánh xạ skill](bindings.json), [schema sổ](registry.schema.json), [schema chức năng](feature.schema.json) và [schema bằng chứng](observation.schema.json).

## Thử trong một phút

Chạy tại gốc gói đã giải nén. Không cần kết nối mạng.

~~~sh
python3 -B launch.py doctor
python3 -B examples/feature/demo.py
~~~

Demo sử dụng sổ tạm và biên nhận giả lập. Kết quả lần lượt là READY, VIOLATED ở quota.limit, recheck giai đoạn 3 và BLOCKED STALE LOGIN/3. [Hồ sơ đăng nhập](../../examples/feature/registry.json) minh họa đường dẫn giao diện, API, POST, quota và tiêu chí. [Quan sát sai](../../examples/feature/mismatch.json) kiểm tra trường thừa, thiếu và khác giá trị. Không sử dụng chính sách hay biên nhận demo cho hệ thống thật.

## Tạo hồ sơ dự án

Sau khi [cài CLI](../../integration/README.md), chạy trong dự án. Bỏ qua init nếu đã có .spec/project.json đúng dự án. Với repo cũ chưa có hồ sơ, dùng onboard SCOPE.

~~~sh
sdlc init DEMO-01
sdlc feature init
sdlc feature add LOGIN AUTH login high credentials web api personal storage concurrent public
sdlc feature list
sdlc feature plan LOGIN
sdlc feature context LOGIN sdlc-api-design
sdlc feature check LOGIN
~~~

Lệnh cuối trả BLOCKED và mã thoát 2 cho mẫu chưa điền. Dùng template thay add để in mẫu không ghi tệp. add từ chối trùng ID. Chỉnh .spec/features.json bằng trình soạn thảo hoặc host được cấp quyền, lưu lại trước khi kiểm tra. Chỉ một người ghi cùng lúc. Không ghi mật khẩu, cookie, token hay dữ liệu người dùng thực vào hồ sơ. Dùng nhánh Git riêng, kiểm soát quyền ghi và review diff.

## Chọn nhóm và độ sâu

1. Agent đọc phạm vi, loại nghiệp vụ, giao diện và phụ thuộc. Gắn tín hiệu có căn cứ. kind là nhãn nghiệp vụ cho dự án. signals mới quyết định nhóm được chọn. Dùng include để bổ sung nhóm ngoài các tín hiệu. Xác minh cả nhóm NOT_APPLICABLE khi duyệt. Không bỏ tín hiệu chỉ để vượt gate.
2. Nhóm có dấu * luôn áp dụng. web kéo theo ui và user, credentials kéo theo auth, api kéo theo input và output. Rủi ro low và standard dùng các trường required. Rủi ro high hoặc auth, finance, regulated, critical yêu cầu cả deep. Dùng feature catalog để tra tên trường. Chỉ đọc context của skill hiện tại và các trường phụ thuộc.
3. Mỗi trường ghi dữ kiện cụ thể hoặc tham chiếu có phiên bản được host kiểm chứng. Dùng chuỗi, danh sách hoặc object có nội dung. quota.limit, quota.windowSeconds và api.timeoutMs là số nguyên dương. Trình kiểm tra cấu trúc không thể tự đánh giá mọi mệnh đề tự nhiên hoặc tài liệu ngoài.
4. Nhập rules.rules và acceptance.criteria dưới dạng object ánh xạ ID sang câu mô tả. Mỗi verification.tests.<ID> phải có rules và criteria trỏ đúng ID. Mỗi quy tắc và tiêu chí có ít nhất một test. Liên kết chi tiết qua feature trace ID.
5. Khi chưa đủ căn cứ, tạo issues với path, status và detail. Ví dụ {"path":"quota.limit","status":"NEEDS_RESEARCH","detail":"Cần xác minh giới hạn nhà cung cấp"}. check trả owner và next. Dùng sdlc-research để kiểm chứng nguồn, sdlc-clarification cho lựa chọn nghiệp vụ. Các trạng thái DRAFT, PARTIAL, PROPOSED, CONFLICTING, STALE cũng chặn bản chốt tương ứng. Lưu quyết định và căn cứ trong Governance trước khi xóa issue đã xử lý.

## Quy chuẩn và thẩm quyền

Đặt standards theo tên nhóm. Mỗi nhóm có version, values và locked. Trường bỏ trống hoặc null dùng chuẩn nếu có. Giá trị trùng chuẩn được ghi inherited. Muốn ghi đè trường không khóa, thêm overrides theo đường dẫn, ví dụ {"api.contentType":{"base":"<digest của chuẩn nhóm api>","reason":"Yêu cầu đối tác"}}. Tính base bằng hàm digest của core.engine trên object chuẩn, cùng quy ước SHA-256 JSON của Governance. Trường khóa chỉ đổi được qua duyệt lại chuẩn. Snapshot chứa cả chuẩn được áp dụng và ngoại lệ nên thay đổi chuẩn làm mất hiệu lực bản chốt liên quan.

Chủ sản phẩm quyết định hành vi, người có thẩm quyền kỹ thuật quyết định thiết kế và ngoại lệ theo chính sách. Agent chỉ tự xử lý trong phạm vi được giao, ghi nguồn quyết định. Sổ Governance kiểm tra quyền, bằng chứng và hiệu lực phê duyệt. Host phải xác minh danh tính, biên nhận, nội dung và phân vai ngoài tiến trình. Bảo vệ policy.json và sổ khỏi sửa trái quyền.

## Chốt hai lần trước khi thực hiện

~~~sh
sdlc feature snapshot LOGIN 2
sdlc feature snapshot LOGIN 3
sdlc feature gate LOGIN GOV ACTOR 2
sdlc feature gate LOGIN GOV ACTOR
~~~

GOV là thư mục Governance, ACTOR là danh tính đã xác minh trong đúng scope. Snapshot 2 chứa hành vi và tiêu chí. Snapshot 3 chứa kỹ thuật và digest của bản 2. Snapshot có thể dùng cho review trước khi có phê duyệt. DRAFT_COMPLETE chỉ xác nhận kiểm tra cấu trúc. Trình tự thực tế theo từng phase như sau.

1. Lưu snapshot kèm ID, phiên bản, nguồn và digest mà CLI trả về. Đăng ký artifact bằng [Governance](../governance-contract/README.md) với đúng digest của trường snapshot. Phase 2 dùng sdlc-spec-approval và output baseline. Phase 3 dùng sdlc-design-approval và output design_baseline. Chọn revision duy nhất gồm ID tính năng và số lần sửa.
2. Ghi evidence thực tế cho mọi kiểm tra bắt buộc rồi ghi gate. Người có thẩm quyền xem đúng nội dung và ghi approve kèm biên nhận. Tạo baseline liên kết artifact và approval. Lưu ID sự kiện baseline vào seals dưới khóa "2" hoặc "3". Xem [demo vòng đời sự kiện](../../examples/feature/demo.py) để biết thứ tự và định dạng. Không tự tạo phê duyệt từ trạng thái check.
3. Chạy gate 2 trước khi chốt thiết kế. Chạy gate đầy đủ trước Phase 4. Việc thu hồi phê duyệt, thay đổi nội dung, thiếu phụ thuộc, xung đột hoặc hết hiệu lực sẽ chặn. Các baseline của dự án trong project.json vẫn phải đúng với phase tương ứng.
4. Trong request của bridge, đặt feature bằng ID và feature_digest bằng digest của bản kỹ thuật. Mỗi lượt xử lý một chức năng. Với Phase 4–6 có thao tác thay đổi, bridge xác minh lại trước thực thi và khi trả kết quả. Bật feature_required bằng true trong policy trước khi khởi tạo sổ để tránh mất kiểm soát khi xóa registry. Với dự án cũ chưa bật và chưa có registry, luồng cũ được giữ nguyên. Dùng CLI launch.py hoặc sdlc, không dựa vào lệnh gọi độc lập bên ngoài bridge để cưỡng chế quyền.

## Đối chiếu và nghiệm thu

~~~sh
sdlc feature rules LOGIN
sdlc feature trace LOGIN
sdlc feature report LOGIN .spec/observations/LOGIN.json
sdlc feature archive
sdlc feature history
sdlc feature impact OLD_REGISTRY.json
~~~

rules xuất quy tắc và tiêu chí theo định dạng [Reporting](../reporting/README.md). Người duyệt rà soát danh sách, ánh xạ đúng skill và phép kiểm trước khi chốt policy. trace liên kết test, rule và tiêu chí. report nhận feature, revision của bản dựng, digest kỹ thuật và observations theo đường dẫn nhóm.trường. Mỗi mục có value, task, test, file tương đối trong dự án và sha256 của byte tệp bằng chứng. Host tạo bằng chứng từ kết quả kiểm thử hoặc review độc lập. Mọi trường đang áp dụng và mọi test phải được đối chiếu. Giá trị có cấu trúc được so toàn bộ, thứ tự mảng có ý nghĩa.

MISSING là thiếu quan sát, UNVERIFIED là chưa có căn cứ hợp lệ, VIOLATED là khác giá trị, STALE là tệp đã đổi, OUT_OF_SCOPE là trường ngoài phạm vi. MATCHED chỉ xác nhận khớp dữ liệu và dấu kiểm tra. Host phải kiểm tra ý nghĩa của bằng chứng. Không suy ra đã test từ việc file tồn tại. Khi ghi hoặc phát hành Phase 6, bridge yêu cầu .spec/observations/ID.json khớp revision dự án và mọi trường đạt. Quyết định nghiệm thu vẫn thuộc người được ủy quyền.

Trước khi sửa hãy archive, lưu đường dẫn được trả về và ghi Change Request. Sau khi sửa dùng impact với đường dẫn đó. Kiểm tra cả parent và depends, cập nhật phiên bản khi phát hành, mở lại phần bị ảnh hưởng và chạy regression. history kiểm tra dấu của những bản còn lưu. Kho snapshot cục bộ không thay thế lịch sử Git và sổ kiểm toán. Không tự động xóa hoặc sửa baseline cũ.

## Nâng cấp từ 11.4.0

Sao lưu dữ liệu và hoàn tất hoặc đối soát lượt cũ. Cài wheel 31.12.0, chạy update --check rồi update ở repo đã cài theo dự án. Với plugin gốc, cập nhật nguồn marketplace và plugin theo hướng dẫn host. Chạy doctor. Tạo sổ chức năng khi sẵn sàng quản lý các thao tác Phase 4–6. Không dùng lại biên nhận giả lập hay chuyển lượt đang dở giữa phiên bản.


Đọc [Engineering Knowledge 13.6](../../engineering/README.md) để tra nguồn quyết định, phiên bản tài nguyên và điểm chặn của hồ sơ kỹ thuật.
