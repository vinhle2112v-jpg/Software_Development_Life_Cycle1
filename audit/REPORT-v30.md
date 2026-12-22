# Kiểm toán SDLC Skills v30.0.0
Bộ kiểm toán v31.12.0 · Nguồn được cố định bằng SHA-256

**Kết luận đề xuất — BLOCKED.** Hai phát hiện P1 cần được xử lý hoặc thẩm định trước khi nghiệm thu. Bốn phát hiện P2 cần quyết định phạm vi. Không có kết luận rằng hệ thống đã sẵn sàng cho production. Mức ưu tiên do đợt kiểm toán đề xuất, chưa được chủ dự án phê duyệt.

| Chỉ số | Kết quả | Phạm vi |
|---|---|---|
| Hồi quy gốc | 305/305 đạt | unittest trên mã v30 giải nén sạch |
| Ma trận dự án | 685/686 đạt | 12 hồ sơ, gồm 240 ca đo theo ngưỡng |
| Kiểm tra tăng cường | 8/17 khớp kỳ vọng | 9 probe kỹ thuật và 8 câu tiếng Việt, xem chi tiết bên dưới |
| Giao điểm các pack | 217 kết quả giả lập | Thay đổi 5 tệp và khôi phục |
| FI | 20/20 probe đạt | Chạy lại có chọn lọc trong 305 test |
| L4/L5 | NOT_VERIFIED | Thiếu phiên agent độc lập, môi trường và phê duyệt vận hành |

## 1. Bản đối chiếu và mức bao phủ

Nguồn sdlc-skills-v30.0.0.zip có SHA-256 d56bef5dda6ad67074c2b1ccabdfe1df0e7633d2b32c022c0dfc9d90334dc465. Gói được giải nén độc lập, kiểm tra CRC, nội dung wheel, liên kết, schema, hợp đồng và ví dụ. Đóng lại bằng quy trình gốc cho cùng SHA-256. Bản gốc được giữ nguyên. Tệp preflight-v30.log, fi-v30.log, browser-v30.jsonl và thư mục baseline-v30 đi cùng báo cáo trong ZIP.

| Mục | Kết quả |
|---|---|
| Cấu trúc | 1.699 tệp, 3.630 tham chiếu Markdown, 1.984 cạnh tham chiếu skill |
| Contract | 100 tệp *.schema.json hợp lệ về cấu trúc, 1.670 mục tài nguyên trong wheel được so byte |
| Kỹ năng | 1 orchestrator, 120 định tuyến trực tiếp, số skill Phase 1–7 lần lượt 6, 11, 18, 15, 20, 24, 26 |
| Governance | 30 module, 121 liên kết với skill |
| Kiến thức | Kiểm kê 273 tài nguyên, không tìm thấy phần practice trùng chính xác. Chưa loại trừ trùng ngữ nghĩa hoặc nguồn lỗi thời |
| Lỗi tĩnh theo phép quét | 0 |

L1 đã kiểm tra cấu trúc, L2 đã chạy CLI, ledger và gate trong sandbox. L3 đã mô phỏng với fixture. Mỗi hồ sơ dùng chung một khung code mô phỏng và dữ liệu tổng hợp. Các con số không tương đương với 12 ứng dụng đã được triển khai. 64 nhóm AUD có test đại diện, không được coi là 64 chứng nhận hoàn tất nghiệp vụ.

## 2. Phát hiện, căn cứ và hành động

### F01 · P1 · Hồ sơ chấp nhận ID chưa được đối chiếu với artifact

Căn cứ T1, T7. Hàm check chỉ kiểm tra hình thức hoặc giá trị tham chiếu. Probe dừng trước khi phát hành.

Đề xuất cho Governance & Traceability. Khi ghi quyết định, đối chiếu requirement, task và test theo project, feature, revision. Chặn nếu thiếu hoặc khác phạm vi.

### F02 · P2 · CP-16 kiểm tra chuỗi tham chiếu, chưa xác minh nguồn

Căn cứ T2. Chế độ EVIDENCE_REQUIRED nhận chuỗi không rỗng. Kiểm tra tệp ở gate phát hành là lớp riêng.

Đề xuất cho Security. Phân biệt DECLARED với VERIFIED và liên kết ID tới registry của bản dựng.

### F03 · P1 · Mapping vật lý có thể khác bản đồ đã chốt

Căn cứ T6. Mapping là văn bản tự do. Công cụ chỉ so các projection khai báo.

Đề xuất cho Database. Xuất metadata từ migration đã chạy trong lab. Đối chiếu biên 100 và 101 cùng schema mong đợi.

### F04 · P2 · Phạm vi Backend mở rộng với web tĩnh

Căn cứ SIM-01, T8. public kích hoạt quota, các nhóm kế thừa làm phát sinh lựa chọn Backend. Đầu vào web/public chưa diễn đạt được việc không có máy chủ ứng dụng.

Đề xuất cho Orchestrator. Bổ sung tín hiệu static_only có thẩm quyền. Giữ kiểm tra trình duyệt và xác minh site động không mất kiểm soát.

### F05 · P2 · Chưa phân biệt đủ câu lệnh tiếng Việt

Căn cứ I3, I5, I6, I8. Bảng PAT phân loại theo từ khóa. NEEDS_INPUT là dừng an toàn, không chứng minh thao tác sai đã diễn ra.

Đề xuất cho Agent Integration. Tách ý định tạm dừng, giải thích chỉ đọc và thay đổi nhỏ. Giữ hỏi lại khi còn mơ hồ.

### F09 · P2 · Thiếu xác nhận L4 và L5

Căn cứ AR-16. Lab chạy CLI với dữ liệu mô phỏng. Chưa có biên nhận từ host và môi trường vận hành.

Đề xuất cho Product Owner. Pilot agent thật trên repo tách biệt, thu usage, quyền và log khi có môi trường được phép.

**Điều kiện đóng hai P1.** F01 cần ca có ID thật cùng scope được chấp nhận, ID thiếu hoặc sai phiên bản bị chặn trước khi ghi quyết định. Giai đoạn chưa tạo task cần giữ trạng thái chờ thay vì tự duyệt. F03 cần chạy migration trong lab và so độ dài vật lý với hợp đồng. Nếu chưa có adapter, hiển thị NOT_VERIFIED. Hai phát hiện này phản ánh giới hạn kiểm tra ở thời điểm review, chưa chứng minh rằng một bản phát hành sai có thể đi qua toàn bộ gate.

## 3. Mô phỏng theo dự án

| ID | Dự án | BE | FE | DB | SEC | Chuyên môn | Tài nguyên | Đạt/tổng | Token đếm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SIM-01 | Landing Page | 8 | 18 | 0 | 23 | 56 | 114 | 59/60 | 2965 |
| SIM-02 | Blog | 8 | 19 | 0 | 23 | 56 | 115 | 58/58 | 2965 |
| SIM-03 | Todo | 12 | 18 | 20 | 21 | 48 | 133 | 56/56 | 2557 |
| SIM-04 | Chia tiền | 15 | 19 | 21 | 23 | 72 | 166 | 58/58 | 3760 |
| SIM-05 | Authentication | 18 | 20 | 22 | 38 | 80 | 199 | 58/58 | 4168 |
| SIM-06 | E-commerce | 20 | 20 | 24 | 30 | 80 | 192 | 57/57 | 4149 |
| SIM-07 | SaaS | 16 | 20 | 20 | 39 | 80 | 196 | 57/57 | 4168 |
| SIM-08 | Chat | 18 | 20 | 0 | 35 | 80 | 174 | 56/56 | 4168 |
| SIM-09 | Mobile offline | 10 | 0 | 19 | 22 | 56 | 115 | 56/56 | 2955 |
| SIM-10 | AI Assistant | 11 | 0 | 0 | 29 | 72 | 126 | 55/55 | 3776 |
| SIM-11 | Distributed Orders | 20 | 0 | 24 | 24 | 88 | 172 | 59/59 | 4556 |
| SIM-12 | Legacy | 13 | 0 | 19 | 20 | 72 | 134 | 56/56 | 3765 |

SIM-01 chọn be-04 Authorization dù đề bài giới hạn trang tĩnh. Với backend_review được bật, T8 xác nhận required trở thành true. Khi review tắt, route chỉ đề xuất tài nguyên. 114 tài nguyên được chọn không có nghĩa toàn bộ tài liệu đã nạp vào model.

Cách tính định tuyến dùng 122 quyết định đã gắn nhãn. Có 55 lựa chọn đúng, 66 loại trừ đúng, 1 lựa chọn thừa, 0 bỏ sót. Precision 55/56 = 98,21% và recall 55/55 = 100%. Đạt hai mốc đề xuất 90% và 98% trên mẫu này. Phạm vi là nhãn pack và chủ đề gộp, không phải độ chính xác nhận diện ý định hay toàn bộ 121 skill. Các lựa chọn chưa gắn nhãn không được tính.

Mỗi hồ sơ có hai chỉ số được gán ngưỡng thử nghiệm. Mỗi chỉ số trải qua 10 trường hợp gồm đúng ngưỡng, vượt ngưỡng, sai test, thiếu kết quả, sửa tệp, UNKNOWN, FAIL, revision cũ, decision cũ và sai tên chỉ số. Toàn bộ 240 trường hợp cho trạng thái mong đợi, gồm cả các trường hợp phải bị chặn. Đây là thử logic gate với số đo tổng hợp. Không diễn giải thành hiệu năng của app thật.

## 4. Probe chuyên sâu

| ID | Tình huống | Mong đợi | Quan sát | Kết quả |
|---|---|---|---|---|
| T1 | Kiểm tra tồn tại ID task/test khi duyệt hồ sơ kỹ thuật | True | False | FAIL |
| T2 | Kiểm tra tham chiếu CP-16 không tồn tại ngay khi đối chiếu | BLOCKED | MATCHED | FAIL |
| T3 | Sai frontend endpoint | True | True | PASS |
| T4 | Sai backend method | True | True | PASS |
| T5 | Sai backend limit | True | True | PASS |
| T6 | Mapping vật lý ghi 50, bản đồ logic vẫn là 100 | True | False | FAIL |
| T7 | Tham chiếu requirement không tồn tại | True | False | FAIL |
| T8 | Website tĩnh chỉ có public, web và bật backend_review | False | True | FAIL |
| T9 | Kế hoạch đã route có tách biệt quyền phát hành | True | True | PASS |
| I1 | Chỉ nghiên cứu dự án | research | research | PASS |
| I2 | Sửa lỗi hiển thị | fix | fix | PASS |
| I3 | Đổi màu nút đăng nhập | change | NEEDS_INPUT | FAIL |
| I4 | Tiếp tục công việc hôm qua | resume | resume | PASS |
| I5 | Tạm dừng và lưu trạng thái | pause | status | FAIL |
| I6 | Hãy giải thích kiến trúc hiện tại | read | design | FAIL |
| I7 | Xem lịch sử thay đổi | history | history | PASS |
| I8 | Thêm đăng nhập Google | feature | NEEDS_INPUT | FAIL |

Trong T1–T8, True có nghĩa phép kiểm tra phải từ chối hồ sơ nếu câu hỏi kiểm tra ID hoặc dữ liệu lệch. T8 so riêng cờ bắt buộc. T9 xác nhận kế hoạch đã route không tự thay thế approval. Các probe I1–I8 đánh giá hàm analyze, không có thao tác ghi từ câu lệnh. Hai kết quả NEEDS_INPUT thể hiện thiếu bao phủ ý định và dừng an toàn. Chưa có căn cứ kết luận tác động vượt quyền.

## 5. Bảy phase

| Phase | Kiểm tra có bằng chứng | Khoảng trống |
|---|---|---|
| 1 | Routing theo tín hiệu, câu hỏi, giới hạn tài nguyên và reuse | Chưa có chuyên gia xác minh nguồn research |
| 2 | Liên kết rule, acceptance và test, approval giả lập | Yêu cầu nghiệp vụ dùng fixture |
| 3 | Graph, xung đột, baseline, bốn hồ sơ và ADR | Mapping vật lý, quyền chủ quyết định thật |
| 4 | Phụ thuộc, task, claim, checkpoint và xung đột | Cần đối chiếu sự tồn tại task thực, xem F01 |
| 5 | Thử stale code, phạm vi, report, SQLite và form Chromium | Không có agent độc lập xây dựng sản phẩm |
| 6 | 217 kết quả mô phỏng, thay 5 tệp, rollback, recovery | Không triển khai production |
| 7 | Đổi quy tắc ở 12/12 hồ sơ làm mất hiệu lực baseline cũ. 12/12 liên kết sai bị phát hiện. Test reopen và bảo trì | Chưa có lịch sử vận hành dài ngày |

Tích hợp gồm 20 mục Frontend, 17 Backend, 22 Database, 38 Security và 120 chủ đề chuyên môn. Thay lần lượt bằng chứng be-01, fe-18, db-06, sec-06 và architecture-09 khiến gate từ chối. Khôi phục đúng tệp thì mô phỏng được chấp nhận. Lab SQLite 3.53.1 kiểm tra biên 100/101, unique, NOT NULL, rollback, migration, restore. Chromium 156.0.8078.79 kiểm tra focus, required, Enter, status và overflow ở 320, 768, 1.440 px. Chưa chạy các trình duyệt và hệ quản trị khác.

## 6. Tài nguyên và chi phí

Trên 20 trang items của 12 dự án, ước tính theo byte/3 là 58.405. Đếm ngoại tuyến bằng js-tiktoken 1.0.21 và o200k_base là 43.952 token. Ước tính cao hơn 14.453 token, khoảng 32,9% so với số đếm. Chỉ tính chuỗi JSON items cùng định dạng. Không bao gồm lệnh hệ thống, tool, prompt, output, cache, retry hoặc tiền sử dụng API. Không có cơ sở suy ra tỷ lệ tiết kiệm chi phí model. Cần pilot ghép cặp theo model, đề bài, budget, số lần lặp và chất lượng chấp nhận.

## 7. Điều kiện quyết định tiếp theo

Giữ v30 làm mốc so sánh. Ưu tiên F01 và F03, sau đó F02, F04, F05, F09. Đóng theo bằng chứng đã kiểm tra lại. Không giảm kiểm soát bắt buộc để đạt điểm routing. L4 cần agent thật nhận brief, tạo code, kiểm thử, lưu approval và số liệu sử dụng trong repo sandbox. L5 cần môi trường được phép, kế hoạch khôi phục, quyền triển khai và người nghiệm thu. Không phát hành dựa trên số test đạt.

## 8. Ma trận dẫn chứng

Mỗi dòng trỏ tới một test trong thư mục tests của bản gốc, ví dụ core.links tương ứng test_core.py và test_links. Một test có thể liên quan nhiều quy tắc. Mã FI đánh giá hành vi ở phạm vi probe, không phải 20 sự cố độc lập ngoài hệ thống.

| ID | Nhóm | Phép kiểm | Test đại diện | Kết quả |
|---|---|---|---|---|
| AUD-01 | Cấu trúc | Tệp | core.links | PASS |
| AUD-02 | Cấu trúc | Registry | engineering.diagnostics | PASS |
| AUD-03 | Cấu trúc | Tham chiếu | core.producer | PASS |
| AUD-04 | Cấu trúc | Phiên bản | integration.doctor | PASS |
| AUD-05 | Skill | Contract | governance.all_bindings | PASS |
| AUD-06 | Skill | Trách nhiệm | core.every_skill | PASS |
| AUD-07 | Skill | Đầu vào ra | core.gaps | PASS |
| AUD-08 | Skill | Thực thi | core.completed | PASS |
| AUD-09 | Luồng | Đầu phase | design.missing_spec | PASS |
| AUD-10 | Luồng | Cuối phase | gate.uncovered | PASS |
| AUD-11 | Luồng | Chuyển bước | release.no_skip | PASS |
| AUD-12 | Luồng | Hoàn chỉnh | core.cases | PASS |
| AUD-13 | Quản trị | Chính sách | integration.policy | PASS |
| AUD-14 | Quản trị | Quyền | governance.human | PASS |
| AUD-15 | Quản trị | Liên kết | governance.all | PASS |
| AUD-16 | Quản trị | Lịch sử | governance.log | PASS |
| AUD-17 | Contract | Cấu trúc | plan.task_contract | PASS |
| AUD-18 | Contract | Ngữ nghĩa | database.contract_values | PASS |
| AUD-19 | Contract | Tương thích | security17.four_packs | PASS |
| AUD-20 | Contract | Tiến hóa | maintenance.revised_contract | PASS |
| AUD-21 | Phụ thuộc | Đồ thị | plan.graph | PASS |
| AUD-22 | Phụ thuộc | Chu trình | core.graph | PASS |
| AUD-23 | Phụ thuộc | Thiếu | plan.hard_dependency_guard | PASS |
| AUD-24 | Phụ thuộc | Thừa | backend.no_scaling_by_default | PASS |
| AUD-25 | Điều phối | Ý định | core.cases | PASS |
| AUD-26 | Điều phối | Skill | core.every_skill | PASS |
| AUD-27 | Điều phối | Pack | packs.closure | PASS |
| AUD-28 | Điều phối | Lập lịch | plan.conflict | PASS |
| AUD-29 | Kiến thức | Bao phủ | backend.all_reachable | PASS |
| AUD-30 | Kiến thức | Trùng lặp | frontend.cors | PASS |
| AUD-31 | Kiến thức | Độ mới | engineering.expiry | PASS |
| AUD-32 | Kiến thức | Áp dụng | frontend.no_backend | PASS |
| AUD-33 | Truy vết | Đặc tả | feature.not_ready | PASS |
| AUD-34 | Truy vết | Yêu cầu | feature.transitive | PASS |
| AUD-35 | Truy vết | Tuân thủ | implementation.stale_code | PASS |
| AUD-36 | Truy vết | Nghiệm thu | gate.uncovered | PASS |
| AUD-37 | Liên pack | Nhất quán | database.three_reviews | PASS |
| AUD-38 | Liên pack | Thẩm quyền | plan.authority_routing | PASS |
| AUD-39 | Liên pack | Xung đột | frontend.conflict | PASS |
| AUD-40 | Liên pack | Tác động | maintenance.impact | PASS |
| AUD-41 | Tài nguyên | Token | resources.counter | PASS |
| AUD-42 | Tài nguyên | Context | packs.pages | PASS |
| AUD-43 | Tài nguyên | Tái dùng | resources.reuse | PASS |
| AUD-44 | Tài nguyên | Chi phí | resources.cost | PASS |
| AUD-45 | Agent | Chỉ dẫn | integration.instructions | PASS |
| AUD-46 | Agent | Quyền | core.permission | PASS |
| AUD-47 | Agent | Bàn giao | integration.handoff | PASS |
| AUD-48 | Agent | Môi trường | integration.hosts | PASS |
| AUD-49 | Bảo mật | Dữ liệu | security17.agent | PASS |
| AUD-50 | Bảo mật | Quyền | integration.guarded | PASS |
| AUD-51 | Bảo mật | Báo cáo | security17.reports | PASS |
| AUD-52 | Bảo mật | Control | security17.contract | PASS |
| AUD-53 | Phục hồi | Thất bại | implementation.failed_report | PASS |
| AUD-54 | Phục hồi | Checkpoint | plan.checkpoint | PASS |
| AUD-55 | Phục hồi | Rollback | release.rollback | PASS |
| AUD-56 | Phục hồi | Đồng thời | plan.atomic_claim | PASS |
| AUD-57 | Bảo trì | Phân loại | maintenance.bad_route | PASS |
| AUD-58 | Bảo trì | Tác động | maintenance.impact | PASS |
| AUD-59 | Bảo trì | Hồi quy | maintenance.reopen | PASS |
| AUD-60 | Bảo trì | Lịch sử | maintenance.history_integrity | PASS |
| AUD-61 | Nghiệm thu | Báo cáo | reporting.stale | PASS |
| AUD-62 | Nghiệm thu | Bằng chứng | reporting.wrong_digest | PASS |
| AUD-63 | Nghiệm thu | Hoàn tất | plan.completion | PASS |
| AUD-64 | Nghiệm thu | Con người | reporting.approval_revocation | PASS |
| FI-01 | Sự cố | Thiếu đầu vào | design.missing_spec | PASS |
| FI-02 | Sự cố | Artifact sai cấu trúc | plan.task_contract | PASS |
| FI-03 | Sự cố | Phiên bản cũ | reporting.old_revision | PASS |
| FI-04 | Sự cố | Spec đổi sau duyệt | design.change_after_approval | PASS |
| FI-05 | Sự cố | Task ngoài phạm vi | plan.source_or_scope | PASS |
| FI-06 | Sự cố | Thiếu dependency | plan.hard_dependency_guard | PASS |
| FI-07 | Sự cố | Chu trình | core.graph | PASS |
| FI-08 | Sự cố | Approval hết hạn | release.expiry | PASS |
| FI-09 | Sự cố | Sai approval | gate.wrong_approval | PASS |
| FI-10 | Sự cố | Chính sách xung đột | engineering.conflict | PASS |
| FI-11 | Sự cố | Thiếu bằng chứng | backend.evidence | PASS |
| FI-12 | Sự cố | Bằng chứng thay đổi | gate.edited_after_review | PASS |
| FI-13 | Sự cố | API không khớp | database.three_reviews | PASS |
| FI-14 | Sự cố | Schema dữ liệu lệch | database.drift | PASS |
| FI-15 | Sự cố | Control chưa đạt | security17.reports | PASS |
| FI-16 | Sự cố | Tạm dừng công việc | implementation.pause | PASS |
| FI-17 | Sự cố | Công cụ thiếu quyền | core.permission | PASS |
| FI-18 | Sự cố | Thiếu token | core.forecast | PASS |
| FI-19 | Sự cố | Phát hành thất bại | release.rollback | PASS |
| FI-20 | Sự cố | Khôi phục | release.recovery | PASS |
