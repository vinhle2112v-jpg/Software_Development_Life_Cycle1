# Database & Data Engineering · 16.8.0

Dùng cùng [Feature Specification](../../shared/feature/README.md), [Engineering](../README.md), [Frontend](../frontend/README.md) và [Backend](../backend/README.md). 30 nhóm là tài nguyên theo ngữ cảnh cho 121 skill. Tài liệu hướng dẫn quyết định và kiểm chứng, không cấp quyền sửa máy chủ hay thực thi migration.

## Cài đặt và nâng cấp

Giải nén, mở thư mục sdlc-skills. Chạy trong môi trường Python riêng. Có thể thay sdlc bằng python3 launch.py. Trước khi cập nhật dự án đã cài, sao lưu dự án, .spec, sổ Governance, bản cài và wheel cũ. Thay PROJECT bằng đường dẫn dự án. Đọc danh sách thay đổi trước khi áp dụng.

~~~sh
python3 -m pip install --no-index dist/*.whl
sdlc --root PROJECT update --check
sdlc --root PROJECT update
sdlc --root PROJECT doctor
~~~

Với dự án mới dùng sdlc --root PROJECT install --agent codex --mode full. Không ghi đè quyết định cũ. Sau nâng cấp, lập lại kế hoạch và trình duyệt lại khi basis thay đổi, kể cả dự án đã bật Engineering từ trước. Khi cần khôi phục, dùng snapshot và wheel cùng phiên bản. Việc hạ phiên bản framework không tự đảo migration của ứng dụng.

## Thử ngay trong gói

~~~sh
sdlc database catalog
sdlc database guide db-17
sdlc database contract field
sdlc database compare examples/database/entities.json examples/database/maps.json
sdlc database compare examples/database/entities.json examples/database/mismatch.json
python3 examples/database/demo.py
python3 examples/database/sqlite_lab.py
~~~

Lệnh compare thứ hai chủ ý trả mã 2. User.email yêu cầu 100 ký tự, database khai báo 50. Xem layer, field, property, expected, actual. Demo dùng phê duyệt và bằng chứng giả trong thư mục tạm. Lab chạy SQLite trong bộ nhớ để thử giới hạn chuỗi, khóa ngoại, rollback, migration và restore. Đây là hai kiểm tra độc lập. Không tái sử dụng bằng chứng giả cho dự án thật.

## Đưa vào 7 phase

| Phase | Việc cần làm | Bàn giao |
|---|---|---|
| 1 | Xác định chủ dữ liệu, mục đích, tải, nguồn, nơi lưu, ràng buộc pháp lý và điều chưa rõ | Nguồn, ngày tra cứu, giả định, câu hỏi có ảnh hưởng quyết định |
| 2 | Chốt trường, đơn vị, vòng đời, phạm vi chia sẻ, thao tác và điều kiện chấp nhận | Feature baseline và ID yêu cầu |
| 3 | Thiết kế ERD, dữ liệu vật lý, lựa chọn engine, contract và bản đồ từng tầng | So sánh phương án, cross-pack, quyết định kỹ thuật và phê duyệt |
| 4 | Chia task theo phụ thuộc, giao người kiểm tra và đặt tiêu chí dừng | Task migration, backfill, đối soát, restore, thử tải theo rủi ro |
| 5 | Triển khai, xuất lại bản đồ từ mã và schema, thử biên và lỗi | Commit, test ID và bằng chứng đã lọc |
| 6 | Đối chiếu revision, quyền, tính tương thích và diễn tập recovery | Kết quả từng nhóm và quyết định phát hành |
| 7 | Kiểm tra SLO, hạn lưu, dung lượng và dữ liệu lệch | Lịch sử thay đổi, đánh giá tác động và baseline mới |

## Cách chọn phạm vi

Dùng storage hoặc database cho tính năng lưu dữ liệu. Các tín hiệu orm, pipeline, cdc, migration kích hoạt storage. Với replica và shard, khai báo thêm storage để có data.entities. Chỉ chọn nhóm lưu trữ khi có tín hiệu tương ứng hoặc nhóm data. Từ khóa all trong catalog nghĩa là áp dụng khi đã chọn Database. Nhóm chuyên sâu còn phụ thuộc scale, analytics, concurrent, distributed, personal và các tín hiệu khác. Chỉ nạp chỉ mục L0, tóm tắt L1, quyết định L2, thực hành L3, nguồn L4 theo nhu cầu. Kiểm tra deferred khi vượt ngân sách.

Tại dự án, nếu chưa có profile thì chạy sdlc engineering init. Đặt "database_review" thành true trong .spec/engineering.json để bắt buộc đối chiếu cho tính năng có lưu trữ. Mặc định tắt để hỗ trợ chuyển đổi. Có thể bật frontend_review và backend_review độc lập. Bật cả ba nếu muốn đồng thời xét ba hồ sơ chuyên môn. Duy trì chính sách bắt buộc Feature và Engineering ở host theo hướng dẫn của framework.

## Nguồn đối chiếu và phạm vi

Trong .spec/features.json, đặt groups.data.entities của tính năng theo [ví dụ](../../examples/database/entities.json). Mỗi khóa là ID trường logic ổn định, tối đa 61 ký tự, bắt đầu bằng chữ Latin. layers liệt kê các tầng có trách nhiệm với trường, luôn bao gồm database. Chỉ thêm frontend nếu trường đi qua giao diện. Trường nội bộ có thể chỉ áp dụng ở database. Với giá trị nhạy cảm, chỉ dùng metadata và ID.

Chốt [rules](map.schema.json) theo ý nghĩa nghiệp vụ. type và nullable bắt buộc. maxLength cần unit để phân biệt byte, code point và đơn vị khác. Chỉ khai báo quy tắc mà mọi tầng tham gia phải đáp ứng, gồm cả normalization, format, uniqueScope, enum, precision, scale hoặc giới hạn số nếu áp dụng. Enum được so theo thứ tự, cần chuẩn hóa thứ tự trước. Kiểu vật lý và biến đổi riêng ghi trong Field Contract. Không so trực tiếp kiểu SQL với kiểu ngôn ngữ.

Mỗi nhóm phụ trách xuất độc lập một tệp .spec/data-maps/ID/frontend.json, backend.json hoặc database.json theo [schema](map.schema.json). Mỗi tệp là giá trị của khóa tương ứng trong [mẫu gộp](../../examples/database/maps.json). Chỉ tạo các tệp có trường thuộc phạm vi. Xuất lại từ form, API và schema thực tế bằng adapter hoặc quy trình review của dự án. Không sao chép đặc tả sang cả ba phía để làm bằng chứng.

CLI so khớp chính xác từng trường và thuộc tính đã khai báo. Thiếu, thừa, sai kiểu hoặc sai giá trị cần xử lý. Công cụ không tự phân tích mã nguồn, diễn giải văn bản tự do, tự dò database hoặc phát hiện một trường bị bỏ qua ở tất cả các đầu vào. Với biến đổi phức tạp, dùng thêm kiểm thử hành vi. Chuyển xung đột về người có thẩm quyền. Nếu thay đổi yêu cầu, ghi change ID, lý do, người duyệt và các đối tượng bị ảnh hưởng rồi lập lại baseline.

## Hồ sơ quyết định

~~~sh
sdlc database plan LOGIN
sdlc engineering context LOGIN sdlc-data-design 2
sdlc database template LOGIN > data-review.json
sdlc database check LOGIN data-review.json
sdlc engineering template LOGIN > proposal.json
~~~

Thay LOGIN bằng ID tính năng. Xử lý blockers trước khi điền mẫu. Điền groups, contracts và giữ crossDigest do công cụ tạo. [Mẫu hoàn chỉnh](../../examples/database/login-review.json) minh họa 16 loại. Mỗi loại là một danh sách để hỗ trợ nhiều đối tượng. Ghi version 1.0, id duy nhất trong hồ sơ, requirement tham chiếu yêu cầu đã duyệt và các trường chuyên biệt. Field cần đúng một mục mỗi ID trường. Kiểm tra thủ công sự tồn tại của yêu cầu và tính phù hợp của nội dung. Lưu sơ đồ, SQL và kế hoạch chi tiết ở artifact riêng có phiên bản.

- APPLY yêu cầu lý do, đủ tham số dạng chuỗi và test ID. Các khóa trùng giữa tham số và contract tương ứng phải khớp với một mục. Thời gian trong contract dùng số nguyên theo đơn vị ghi trong tên trường.
- EXCLUDE yêu cầu lý do, parameters chỉ chứa exception bằng đúng lý do và test bằng EXCLUDED. Không loại DB-01, 02, 04, 06, 10, 22 qua EXCLUDE. Chỉ giữ loại contract còn ít nhất một nhóm APPLY. Mọi ngoại lệ cần được xem xét cùng quyết định.
- REVIEW_REQUIRED là hồ sơ chờ duyệt. Đưa nội dung data-review.json vào trường database của proposal.json, hoàn thiện phần còn lại và chạy engineering check, record, phê duyệt Governance, bind, gate theo [quy trình chung](../README.md). Gắn feature, feature_digest và engineering_digest cho yêu cầu ghi có kiểm soát ở Phase 4–6.

## Bằng chứng và truy vết

Ở Phase 6, cung cấp .spec/database-results/ID.json theo [schema](results.schema.json) bên cạnh .spec/observations/ID.json và các pack đã duyệt. Mỗi nhóm APPLY cần test đúng kế hoạch, result, file tương đối trong dự án và sha256 byte tệp. Gắn feature, revision, decision_digest đúng bản. Nếu có nhiều bài thử, dùng tệp tổng hợp kèm kết quả từng bài và hash thành phần. Kiểm tra độc lập bằng sdlc database report ID FILE REVISION. UNVERIFIED nghĩa là báo cáo riêng chưa xác minh người phê duyệt.

Gate chặn khi hồ sơ lệch, test thiếu hoặc thừa, kết quả FAIL hay UNKNOWN, sai revision hoặc hash thay đổi. RPT-08 ghi quyết định và kết quả đối chiếu, RPT-10 ghi kiểm thử, RPT-13 liên kết ID contract, RPT-15 phản ánh tình trạng chặn theo cơ chế Reporting. Lưu snapshot từng revision của bản đồ, review, kết quả và bằng chứng trong kho phiên bản của dự án. Không sửa tệp lịch sử để hợp thức hóa quyết định cũ.

## Mốc phát hành

16.0.0 đặt registry, điều kiện chọn và quyền đọc. 16.1.0 đến 16.6.0 bổ sung sáu lĩnh vực theo bảng. 16.7.0 bổ sung 16 contract và kiểm tra chéo. 16.8.0 kết nối CLI, các skill, Governance, Reporting và gate phát hành.

| Mốc | Hướng dẫn | Contract | Tín hiệu |
|---|---|---|---|
| 16.1.0 | [DB-01 · Database Selection](db-01.md) | [database](contracts/database.schema.json) | all |
| 16.1.0 | [DB-02 · Data Modeling](db-02.md) | [entity](contracts/entity.schema.json) | all |
| 16.1.0 | [DB-03 · Entity & Relationship](db-03.md) | [relationship](contracts/relationship.schema.json) | all |
| 16.1.0 | [DB-04 · Schema Design](db-04.md) | [schema](contracts/schema.schema.json) | all |
| 16.1.0 | [DB-05 · Normalization & Denormalization](db-05.md) | [schema](contracts/schema.schema.json) | scale, analytics |
| 16.2.0 | [DB-06 · Data Types](db-06.md) | [field](contracts/field.schema.json) | all |
| 16.2.0 | [DB-07 · Keys & Identifiers](db-07.md) | [entity](contracts/entity.schema.json) | all |
| 16.2.0 | [DB-08 · Constraints & Validation](db-08.md) | [constraint](contracts/constraint.schema.json) | all |
| 16.2.0 | [DB-09 · Data Integrity](db-09.md) | [quality](contracts/quality.schema.json) | all |
| 16.2.0 | [DB-10 · Data Lifecycle](db-10.md) | [lifecycle](contracts/lifecycle.schema.json) | all |
| 16.3.0 | [DB-11 · Query Engineering](db-11.md) | [query](contracts/query.schema.json) | all |
| 16.3.0 | [DB-12 · Indexing](db-12.md) | [index](contracts/index.schema.json) | all |
| 16.3.0 | [DB-13 · Query Optimization](db-13.md) | [query](contracts/query.schema.json) | scale, analytics |
| 16.3.0 | [DB-14 · ORM & Data Access](db-14.md) | [access](contracts/access.schema.json) | orm |
| 16.3.0 | [DB-15 · Connection Management](db-15.md) | [database](contracts/database.schema.json) | scale, backend, api |
| 16.4.0 | [DB-16 · Transaction Management](db-16.md) | [transaction](contracts/transaction.schema.json) | transaction, mutation, concurrent, finance, outbox, saga |
| 16.4.0 | [DB-17 · Concurrency Control](db-17.md) | [transaction](contracts/transaction.schema.json) | transaction, concurrent, mutation, finance |
| 16.4.0 | [DB-18 · Consistency Models](db-18.md) | [transaction](contracts/transaction.schema.json) | distributed, replica, shard, saga, outbox |
| 16.4.0 | [DB-19 · Replication & Partitioning](db-19.md) | [database](contracts/database.schema.json) | replica, shard, scale |
| 16.4.0 | [DB-20 · Distributed Data Patterns](db-20.md) | [transaction](contracts/transaction.schema.json) | distributed, saga, outbox, cdc |
| 16.5.0 | [DB-21 · Data Classification](db-21.md) | [privacy](contracts/privacy.schema.json) | all |
| 16.5.0 | [DB-22 · Database Security](db-22.md) | [access](contracts/access.schema.json) | all |
| 16.5.0 | [DB-23 · Data Privacy](db-23.md) | [privacy](contracts/privacy.schema.json) | pii, regulated, credentials, auth, privacy |
| 16.5.0 | [DB-24 · Data Retention & Deletion](db-24.md) | [lifecycle](contracts/lifecycle.schema.json) | all |
| 16.5.0 | [DB-25 · Data Audit & Lineage](db-25.md) | [observability](contracts/observability.schema.json) | all |
| 16.6.0 | [DB-26 · Migration & Schema Evolution](db-26.md) | [migration](contracts/migration.schema.json) | migration, storage |
| 16.6.0 | [DB-27 · Backup & Disaster Recovery](db-27.md) | [recovery](contracts/recovery.schema.json) | all |
| 16.6.0 | [DB-28 · Database Observability](db-28.md) | [observability](contracts/observability.schema.json) | all |
| 16.6.0 | [DB-29 · Data Pipeline & Quality](db-29.md) | [quality](contracts/quality.schema.json) | pipeline, cdc, analytics |
| 16.6.0 | [DB-30 · Capacity & Cost Planning](db-30.md) | [database](contracts/database.schema.json) | scale, analytics |

## Danh mục contract 1.0

| Loại | Trường riêng |
|---|---|
| [access](contracts/access.schema.json) | principal, operation, scope, denyTest |
| [constraint](contracts/constraint.schema.json) | target, rule, enforcement |
| [database](contracts/database.schema.json) | engine, engineVersion, topology, owner |
| [entity](contracts/entity.schema.json) | identity, key, invariant |
| [field](contracts/field.schema.json) | name, physicalType, mapping |
| [index](contracts/index.schema.json) | target, columns, purpose, cost |
| [lifecycle](contracts/lifecycle.schema.json) | retention, trigger, expiry, holds |
| [migration](contracts/migration.schema.json) | fromVersion, toVersion, rollout, rollback, verification |
| [observability](contracts/observability.schema.json) | metric, alert, owner, runbook |
| [privacy](contracts/privacy.schema.json) | classification, purpose, basis, masking |
| [quality](contracts/quality.schema.json) | metric, threshold, remediation |
| [query](contracts/query.schema.json) | operation, projection, parameters, p95Ms |
| [recovery](contracts/recovery.schema.json) | rpoSeconds, rtoSeconds, backup, restoreTest |
| [relationship](contracts/relationship.schema.json) | source, target, cardinality, onDelete |
| [schema](contracts/schema.schema.json) | namespace, revision, compatibility |
| [transaction](contracts/transaction.schema.json) | boundary, isolation, failure, retryLimit |
