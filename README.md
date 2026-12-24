# SDLC Skills 44.47.0 · Từ ý tưởng đến bảo trì và quản lý thay đổi

[Chuẩn viết skill 2.0](shared/skill-v2/README.md) · [Báo cáo v44.47.0](reports/v44.47.0/README.md) · [Gói skill đơn](dist/sdlc-unified-v44.47.0.zip)

[Ghi nhớ tự động v42 và tư vấn công nghệ v43](shared/advisory/README.md)

[Quản lý hội thoại, quyết định và bàn giao v44.47.0](shared/conversation/README.md)

[Cài trên Windows với WSL2 Ubuntu bằng một lệnh](INSTALL-WSL.md)

[Giám sát quota và tiếp tục phiên viết code](automation/README.md)

[Bảng điều khiển, phân việc, bộ nhớ và nâng cấp v39](examples/supervisor/PLATFORM.md) · Bản thử nghiệm, chờ nghiệm thu v40

[Quản lý AI, hạn mức và khôi phục](examples/supervisor/README.md) · `sdlc ai help`

[Cài đặt, nâng cấp và sử dụng v32](audit/GUIDE-v32.md) · [Báo cáo tái kiểm toán v32](audit/REPORT-v32.md)

[Kiểm toán gốc v31 và lệnh chạy](audit/README.md) · [Kết quả kiểm thử v30.0.0](audit/REPORT-v30.md)

[Điều phối v30.0.0 · Engineering Pack Orchestration & Optimization](engineering/packs/orchestration.md) · [Danh mục và cách nâng cấp](engineering/packs/README.md)

[Security & Privacy v17 · hướng dẫn và 7 gate](engineering/security/README.md) · [Ví dụ](examples/security/review.json)

[Global SDLC Orchestrator](skills/sdlc/README.md) và 120 skill tiếng Việt cho Phase 1–7, Skill Contract 2.0 cùng Task Contract 1.0 và Execution Contract 1.0. Bảy điểm vào lần lượt là sdlc-inception, sdlc-definition, sdlc-design, sdlc-planning, sdlc-implementation, sdlc-release và sdlc-maintenance. Khi đã có hồ sơ hợp lệ, bắt đầu ở bước cần thiết.

## Database & Data Engineering Pack v16.0.0 – v16.8.0

[Hướng dẫn 30 nhóm, 16 Data Contract và Cross-Pack Validation](engineering/database/README.md) · [Hồ sơ mẫu](examples/database/login-review.json) · [Kiểm tra SQLite](examples/database/sqlite_lab.py)

Bật database_review trong .spec/engineering.json khi dự án đã có bản đồ trường dữ liệu. Sau nâng cấp cần kiểm tra lại quyết định kỹ thuật theo basis mới.

## Frontend Engineering Pack v15.0.0 – v15.7.0

[Hướng dẫn, 24 nhóm và 180 mục](engineering/frontend/README.md) · [Modern Web Guidance](engineering/frontend/modern-web-guidance.md) · [Ví dụ review](examples/frontend/login-review.json)

## Backend Engineering Pack v14.0.0 – v14.6.0

[Hướng dẫn, 24 nhóm và 30 chủ đề](engineering/backend/README.md) · [Ví dụ review](examples/backend/login-review.json)

Chạy `python3 -B launch.py doctor` và `python3 -B examples/backend/demo.py`. Các tham số ví dụ chỉ phục vụ mô phỏng. Xem hướng dẫn trước khi bật backend_review cho dự án cũ.

## Engineering Knowledge & Technical Skills v13.0.0 – v13.6.0

[Hướng dẫn vận hành và nâng cấp](engineering/README.md) · [Danh mục chuyên ngành](engineering/registry/domains.json) · [Ví dụ quyết định](examples/engineering/demo.py)

Chạy `python3 -B launch.py doctor` và `python3 -B examples/engineering/demo.py`. Bản này giữ Skill Contract 2.0 và bổ sung liên kết Engineering 1.0. Đã có 20 chuyên ngành, 8 loại tài nguyên, 27 tài nguyên khởi đầu và 121 liên kết. Chỉ chạy engineering init khi sẵn sàng áp dụng kiểm soát cho dự án.

## Feature Specification & Contract Management v12.0.0 – v12.5.0

Đọc [hướng dẫn quản lý đặc tả từng chức năng](shared/feature/README.md). Có 36 nhóm, 24 cơ chế và liên kết Feature Contract 1.0 trong 121 skill. Chạy `python3 -B examples/feature/demo.py` để thử một thay đổi giới hạn gọi API. Các thông số trong ví dụ không phải mặc định của framework.

## Plugin & Agent Integration v11.0.0 – v11.4.0

Xem [cách cài, nâng cấp, kết nối MCP và giới hạn đã kiểm thử](integration/README.md). Chạy `python3 -B launch.py doctor` tại gốc gói. Thư mục dist/ có wheel cài ngoại tuyến. Mã nguồn và ví dụ dùng chung cho nhiều loại dự án.

## Báo cáo và nghiệm thu v10.3.0

Đọc [hướng dẫn đối chiếu và nghiệm thu](shared/reporting/README.md) và [báo cáo mẫu](examples/reporting/review.md). Thử `python3 -B examples/reporting/demo.py` tại gốc gói. Giữ nguyên sổ cũ, hoàn tất các phiên cũ trước khi nâng cấp.

## v10.1.0 và v10.2.0

Bản tích lũy tách dữ liệu mẫu khỏi quy trình, thêm 15 cơ chế điều chỉnh độ sâu và ngân sách. Xem [chính sách và hướng dẫn](skills/sdlc/OPT.md). Giữ nguyên 7 phase, 121 skill và 30 module Governance. Thư mục examples/ và các thư mục examples/ trong skill chỉ dùng để minh họa.

## Framework Core 10.3.0

Chạy `python3 -B skills/sdlc/sdlc.py doctor` và `python3 -B skills/sdlc/examples/demo.py`. Dùng `$sdlc` trên host có hỗ trợ. Đọc [hướng dẫn tích hợp](skills/sdlc/README.md) trước khi gửi sự kiện.

## Governance & Shared Services 1.0

Đọc [hướng dẫn 30 module](shared/governance-contract/README.md). Chạy `python3 examples/governance-trip/demo.py` từ gốc gói. Giữ nguyên dữ liệu .spec/ của dự án.

## Cài đặt và dùng thử

Dùng chế độ full nếu muốn gọi trực tiếp từng skill trong các ví dụ dưới đây. Chế độ standard cung cấp bộ điều phối và 7 đầu mối phase.

- `$sdlc-planning Dùng scope SCOPE-01, spec 1.0.0 và design 1.0.0 đã duyệt. Lập kế hoạch triển khai, nêu điểm chặn và dừng trước khi code.`
- `/sdlc-context-planning Chuẩn bị ngữ cảnh cho T01 trong kế hoạch đã duyệt, giữ quy tắc phân quyền và tiêu chí nghiệm thu.`
- `$sdlc-replanning Phân tích tác động khi đổi quyền FR-01. Trình chênh lệch trước khi thay đổi kế hoạch.`

Từ gốc gói, chạy với Python 3.10+ và thư viện chuẩn:

```bash
python3 -m unittest discover -s tests
python3 skills/sdlc-planning/scripts/plan.py graph examples/plan-trip
python3 skills/sdlc-planning/scripts/plan.py authority approved_implementation new_dependency
```

Ví dụ minh họa dùng dữ kiện mô phỏng. T01 và T02 có thể thực hiện cùng đợt, T03 chờ cả hai. Trong ví dụ tĩnh chỉ chạy graph và authority trước khi có xác nhận thật. Bộ kiểm thử dựng các baseline minh họa trong thư mục tạm rồi dọn dẹp. Không lấy các biên nhận minh họa làm phê duyệt cho sản phẩm.

## Tài liệu

- [Hướng dẫn Phase 1–3](phase-1-3.md) và [danh mục 121 skill](registry.yaml).
- [Workflow Phase 4, CLI, chuyển trạng thái và phục hồi](skills/sdlc-planning/workflow.md).
- [Skill Contract 2.0](shared/contract.yaml), [quy ước gọi](skills/sdlc-planning/contract.md), [ánh xạ dữ liệu](shared/mapping.md).
- [Task Contract 1.0](shared/task-contract/schema.json), [mẫu task](shared/task-contract/task.json) và [kế hoạch minh họa](examples/plan-trip/plan.json).
- [Chính sách thực thi](shared/execution-policy.json) và [công cụ quản lý kế hoạch](skills/sdlc-planning/scripts/plan.py).


## Bắt đầu Phase 7

- [Hướng dẫn vận hành](skills/sdlc-maintenance/workflow.md) · [CLI](skills/sdlc-maintenance/scripts/maintenance.py) · [Ví dụ](examples/maintenance-trip/README.md)
- [Change Contract 1.0](shared/change-contract/schema.json) · [Maintenance Contract 1.0](shared/maintenance-contract/schema.json) · [16 cơ chế Phase 7](shared/mechanisms.json)
- `$sdlc-maintenance Đối chiếu phản hồi về quyền sửa bản ghi với BRL-01. Chỉ báo phạm vi ảnh hưởng và câu hỏi cần chốt.`
- `/sdlc-change-verification Kiểm tra hiệu quả CR-001 theo đúng phiên bản, báo tiêu chí chưa đủ bằng chứng.`

Từ thư mục gốc, chạy mô phỏng ngoại tuyến trong thư mục tạm.

    python3 -B examples/maintenance-trip/demo.py

Sao lưu tùy chỉnh trước khi thay skill. Giữ baseline, DB và hồ sơ cũ, không đổi version trong snapshot. Các contract nghiệp vụ trước vẫn ở 1.0. CLI dùng thư viện chuẩn, lưu hồ sơ tại máy cục bộ. Host xác minh danh tính, quyền, nội dung biên nhận, cung cấp scheduler, công cụ thực thi và môi trường cô lập. Không có tiến trình nền tự động.

## 26 skill Phase 7

- [sdlc-maintenance](skills/sdlc-maintenance/SKILL.md) — Điều phối bảo trì và thay đổi theo hiện trạng dự án
- [sdlc-feedback-management](skills/sdlc-feedback-management/SKILL.md) — Tiếp nhận phản hồi có nguồn và bảo vệ thông tin người gửi
- [sdlc-issue-triage](skills/sdlc-issue-triage/SKILL.md) — Đánh giá triệu chứng, mức độ và ưu tiên xử lý
- [sdlc-change-request](skills/sdlc-change-request/SKILL.md) — Chuẩn hóa một đề xuất thành Change Contract 1.0
- [sdlc-maintenance-analysis](skills/sdlc-maintenance-analysis/SKILL.md) — So sánh yêu cầu, thiết kế, mã và trạng thái đang chạy
- [sdlc-change-impact-analysis](skills/sdlc-change-impact-analysis/SKILL.md) — Truy ảnh hưởng xuôi và ngược qua sáu phase
- [sdlc-change-classification](skills/sdlc-change-classification/SKILL.md) — Chọn điểm vào và các bước cần thực hiện theo rủi ro
- [sdlc-change-approval](skills/sdlc-change-approval/SKILL.md) — Trình quyết định thay đổi theo loại và thẩm quyền
- [sdlc-backlog-management](skills/sdlc-backlog-management/SKILL.md) — Quản lý backlog qua nhiều phiên bản và đánh giá lại ưu tiên
- [sdlc-maintenance-planning](skills/sdlc-maintenance-planning/SKILL.md) — Lập Maintenance Contract cho một hoặc nhiều thay đổi đã duyệt
- [sdlc-change-orchestration](skills/sdlc-change-orchestration/SKILL.md) — Điều phối gọi lại các phase và ghi checkpoint theo từng thay đổi
- [sdlc-hotfix-management](skills/sdlc-hotfix-management/SKILL.md) — Điều phối sửa khẩn cấp và đối chiếu các nhánh sau phát hành
- [sdlc-problem-management](skills/sdlc-problem-management/SKILL.md) — Tìm nguyên nhân chung của nhiều incident hoặc defect
- [sdlc-postmortem](skills/sdlc-postmortem/SKILL.md) — Phân tích sau sự cố và theo dõi hành động phòng ngừa
- [sdlc-technical-debt](skills/sdlc-technical-debt/SKILL.md) — Quản lý nợ kỹ thuật và chi phí trì hoãn
- [sdlc-preventive-maintenance](skills/sdlc-preventive-maintenance/SKILL.md) — Xác định công việc bảo trì đến hạn và kiểm chứng phòng ngừa
- [sdlc-dependency-lifecycle](skills/sdlc-dependency-lifecycle/SKILL.md) — Đánh giá thời hạn hỗ trợ và đề xuất nâng cấp dependency
- [sdlc-adaptive-maintenance](skills/sdlc-adaptive-maintenance/SKILL.md) — Đánh giá thay đổi bên ngoài và xác minh lại research
- [sdlc-product-improvement](skills/sdlc-product-improvement/SKILL.md) — Đánh giá giả thuyết cải tiến sản phẩm bằng dữ liệu
- [sdlc-performance-optimization](skills/sdlc-performance-optimization/SKILL.md) — Tối ưu hiệu năng và chi phí có đo trước sau
- [sdlc-version-lifecycle](skills/sdlc-version-lifecycle/SKILL.md) — Quản lý nhiều phiên bản và bằng chứng tương thích
- [sdlc-deprecation](skills/sdlc-deprecation/SKILL.md) — Ngừng hỗ trợ tính năng, API hoặc phiên bản có lộ trình
- [sdlc-system-retirement](skills/sdlc-system-retirement/SKILL.md) — Chuẩn bị ngừng vận hành hệ thống và bảo toàn nghĩa vụ
- [sdlc-knowledge-management](skills/sdlc-knowledge-management/SKILL.md) — Lưu tri thức có phiên bản và truy xuất theo ngữ cảnh
- [sdlc-change-verification](skills/sdlc-change-verification/SKILL.md) — Xác minh hiệu quả so với vấn đề và mục tiêu ban đầu
- [sdlc-change-closure](skills/sdlc-change-closure/SKILL.md) — Đóng vòng thay đổi, chốt trước sau và giữ lịch sử mở lại

## Bắt đầu Phase 6

- [Hướng dẫn](skills/sdlc-release/workflow.md) · [CLI](skills/sdlc-release/scripts/release.py) · [Ví dụ](examples/release-trip/README.md)
- [Release Contract 1.0](shared/release-contract/schema.json) · [Deployment Contract 1.0](shared/deployment-contract/schema.json) · [14 cơ chế Phase 6](shared/mechanisms.json)
- `$sdlc-release Chuẩn bị phát hành SCOPE-01 từ bản chốt Phase 5. Báo rủi ro, kế hoạch khôi phục và dừng trước khi triển khai.`
- `/sdlc-release-impact-analysis So bản dự kiến với phiên bản đang phục vụ client cũ. Chỉ đọc.`

Giữ nguyên snapshot, Task Contract 1.0 và Execution Contract 1.0. Cài đồng bộ các thư mục từ ZIP, bảo toàn tùy chỉnh và dữ liệu dự án riêng. Phase 1–5 đọc được lời gọi thiếu trường 1.4 mà không mở rộng quyền. Dùng Python 3.10+ cho CLI. Bộ điều phối cục bộ không kết nối hạ tầng, xác thực tài khoản hoặc chạy nền. Đọc workflow trước khi dùng dữ liệu thật.

## 24 skill Phase 6

- [sdlc-release](skills/sdlc-release/SKILL.md) — Điều phối phát hành theo phạm vi được giao
- [sdlc-release-intake](skills/sdlc-release-intake/SKILL.md) — Tiếp nhận phiên bản đã nghiệm thu và các điều kiện đến hạn
- [sdlc-release-impact-analysis](skills/sdlc-release-impact-analysis/SKILL.md) — Ước lượng phạm vi ảnh hưởng và khả năng đảo ngược khi phát hành
- [sdlc-release-planning](skills/sdlc-release-planning/SKILL.md) — Lập kế hoạch phát hành, trình tự và điều kiện dừng
- [sdlc-release-packaging](skills/sdlc-release-packaging/SKILL.md) — Đóng gói và xác minh nguồn gốc artifact phát hành
- [sdlc-pipeline-management](skills/sdlc-pipeline-management/SKILL.md) — Kiểm tra pipeline CI/CD và thu biên nhận chạy
- [sdlc-environment-management](skills/sdlc-environment-management/SKILL.md) — Đối chiếu môi trường đích với thiết kế và trạng thái thực tế
- [sdlc-configuration-management](skills/sdlc-configuration-management/SKILL.md) — Kiểm tra phiên bản cấu hình và tham chiếu bí mật
- [sdlc-migration-management](skills/sdlc-migration-management/SKILL.md) — Đánh giá, điều phối và đối soát migration dữ liệu
- [sdlc-observability](skills/sdlc-observability/SKILL.md) — Xác định chỉ số kỹ thuật, nghiệp vụ và cảnh báo cho release
- [sdlc-recovery-planning](skills/sdlc-recovery-planning/SKILL.md) — Lập phương án rollback và khôi phục trước khi triển khai
- [sdlc-deployment-rehearsal](skills/sdlc-deployment-rehearsal/SKILL.md) — Diễn tập triển khai, gián đoạn và khôi phục trên bản thử
- [sdlc-release-readiness](skills/sdlc-release-readiness/SKILL.md) — Đánh giá sẵn sàng vận hành trước quyết định phát hành
- [sdlc-release-approval](skills/sdlc-release-approval/SKILL.md) — Đối chiếu thẩm quyền và lưu quyết định phát hành
- [sdlc-deployment](skills/sdlc-deployment/SKILL.md) — Điều phối một lần triển khai đã cấp quyền và đối chiếu kết quả
- [sdlc-deployment-verification](skills/sdlc-deployment-verification/SKILL.md) — Xác minh phiên bản vừa triển khai trên môi trường đích
- [sdlc-rollout-management](skills/sdlc-rollout-management/SKILL.md) — Quản lý từng đợt mở tính năng và điều kiện tăng phạm vi
- [sdlc-production-monitoring](skills/sdlc-production-monitoring/SKILL.md) — Đánh giá độ ổn định và chi phí từ tín hiệu vận hành
- [sdlc-incident-management](skills/sdlc-incident-management/SKILL.md) — Phân loại và điều phối giảm thiểu sự cố vận hành
- [sdlc-rollback](skills/sdlc-rollback/SKILL.md) — Điều phối quay lại phiên bản hoặc mức phát hành trước
- [sdlc-service-recovery](skills/sdlc-service-recovery/SKILL.md) — Phục hồi dịch vụ và đối soát dữ liệu sau sự cố
- [sdlc-release-documentation](skills/sdlc-release-documentation/SKILL.md) — Soạn release notes, changelog và runbook đúng phạm vi phát hành
- [sdlc-operational-handoff](skills/sdlc-operational-handoff/SKILL.md) — Bàn giao hệ thống cho người hoặc dịch vụ trực vận hành
- [sdlc-release-closure](skills/sdlc-release-closure/SKILL.md) — Nghiệm thu kết quả và chốt Release Baseline có thể truy vết

## Bắt đầu Phase 5

- [Workflow và các cổng kiểm soát](skills/sdlc-implementation/workflow.md) · [CLI](skills/sdlc-implementation/scripts/run.py) · [Execution Contract](shared/execution-contract/schema.json) · [ví dụ](shared/execution-contract/execution.json)
- [Mô phỏng app minh họa](examples/implementation-trip/README.md) · [10 cơ chế Phase 5](shared/mechanisms.json)
- `$sdlc-implementation Xác minh kế hoạch SCOPE-01, triển khai task đủ điều kiện trong workspace được giao, ghi bằng chứng, dừng chờ review độc lập.`
- `/sdlc-spec-compliance Đối chiếu FR-01 với thay đổi, báo AC còn thiếu và kết quả đã hết hiệu lực.`

Giữ nguyên registry thiết kế 1.1, Task Contract 1.0 và các bản chốt cũ. Không nâng phiên bản bên trong snapshot. Dùng kế hoạch đã seal chưa có lịch sử thực thi hoặc lập phiên bản kế hoạch mới nếu v5 đã chạy. Đối chiếu công việc đã làm, không tự chuyển bằng chứng. Dữ liệu đầu vào 1.2 vẫn đọc được theo quy ước. Không trộn hai công cụ ghi trạng thái khi đã bắt đầu Phase 5.

CLI Python cục bộ và chỉ dẫn cho agent. Host chịu trách nhiệm thực thi code, sandbox, danh tính, phê duyệt thật và nội dung báo cáo. Phase 6 quản lý hồ sơ phát hành. Host thực hiện tác động thật. Phase 7 quản lý thay đổi sau phát hành. Tài liệu phase-1-2.md và phase-1-3.md là hướng dẫn lịch sử.

## 20 skill Phase 5

- [sdlc-implementation](skills/sdlc-implementation/SKILL.md) — Điều phối triển khai và xác minh kế hoạch đã chốt
- [sdlc-task-intake](skills/sdlc-task-intake/SKILL.md) — Kiểm tra task trước khi nhận hoặc tiếp tục
- [sdlc-codebase-analysis](skills/sdlc-codebase-analysis/SKILL.md) — Khoanh vùng mã nguồn và thành phần tái sử dụng cho task
- [sdlc-environment-readiness](skills/sdlc-environment-readiness/SKILL.md) — Xác minh môi trường và đo trạng thái trước thay đổi
- [sdlc-test-implementation](skills/sdlc-test-implementation/SKILL.md) — Viết kiểm thử chạy được từ AC và test design
- [sdlc-coding](skills/sdlc-coding/SKILL.md) — Triển khai thay đổi mã nguồn trong phạm vi task và thiết kế
- [sdlc-refactoring](skills/sdlc-refactoring/SKILL.md) — Cải tiến cấu trúc và chứng minh bảo toàn hành vi
- [sdlc-integration](skills/sdlc-integration/SKILL.md) — Xác minh tích hợp giữa các thành phần đã triển khai
- [sdlc-test-execution](skills/sdlc-test-execution/SKILL.md) — Chạy test được phép và thu thập bằng chứng thực tế
- [sdlc-security-verification](skills/sdlc-security-verification/SKILL.md) — Đối chiếu biện pháp bảo vệ dữ liệu và quyền với thiết kế
- [sdlc-quality-verification](skills/sdlc-quality-verification/SKILL.md) — Đo chất lượng kỹ thuật và NFR theo tiêu chuẩn dự án
- [sdlc-regression-testing](skills/sdlc-regression-testing/SKILL.md) — Chọn và chạy kiểm thử hồi quy theo ảnh hưởng thực tế
- [sdlc-spec-compliance](skills/sdlc-spec-compliance/SKILL.md) — Đối chiếu hai chiều đặc tả và thay đổi thực tế
- [sdlc-debugging](skills/sdlc-debugging/SKILL.md) — Điều tra nguyên nhân lỗi có bằng chứng và phân tuyến
- [sdlc-defect-resolution](skills/sdlc-defect-resolution/SKILL.md) — Khắc phục lỗi đã xác nhận và chứng minh kết quả sửa
- [sdlc-code-review](skills/sdlc-code-review/SKILL.md) — Review độc lập mã nguồn, kiểm thử và phạm vi thay đổi
- [sdlc-change-tracking](skills/sdlc-change-tracking/SKILL.md) — Ghi lịch sử thay đổi nối tiếp và liên kết nguyên nhân
- [sdlc-implementation-documentation](skills/sdlc-implementation-documentation/SKILL.md) — Đồng bộ tài liệu triển khai và ghi giới hạn bàn giao
- [sdlc-task-completion](skills/sdlc-task-completion/SKILL.md) — Xác minh Definition of Done và ghi nhận hoàn thành task
- [sdlc-implementation-approval](skills/sdlc-implementation-approval/SKILL.md) — Nghiệm thu bản triển khai tích hợp và bàn giao Phase 6

## Danh mục Phase 4



- [sdlc-planning-analysis](skills/sdlc-planning-analysis/SKILL.md) — Xác định phạm vi triển khai và kiểm tra đầu vào trước khi lập kế hoạch.
- [sdlc-work-breakdown](skills/sdlc-work-breakdown/SKILL.md) — Phân rã MVP thành epic, feature, story và lát cắt có thể nghiệm thu.
- [sdlc-task-definition](skills/sdlc-task-definition/SKILL.md) — Viết Task Contract 1.0 cho từng đơn vị công việc trước khi giao agent.
- [sdlc-dependency-planning](skills/sdlc-dependency-planning/SKILL.md) — Lập DAG phụ thuộc, phát hiện chu trình, xung đột tệp và đường găng.
- [sdlc-prioritization](skills/sdlc-prioritization/SKILL.md) — Xếp ưu tiên triển khai theo giá trị, rủi ro và thứ tự mở khóa.
- [sdlc-estimation](skills/sdlc-estimation/SKILL.md) — Ước lượng effort, thời lượng, token, công cụ và chi phí theo khoảng.
- [sdlc-execution-planning](skills/sdlc-execution-planning/SKILL.md) — Sắp milestone, wave và chiến lược triển khai có xét năng lực thực tế.
- [sdlc-agent-assignment](skills/sdlc-agent-assignment/SKILL.md) — Chọn vai trò đủ năng lực và lập kế hoạch đặt chỗ tài nguyên.
- [sdlc-context-planning](skills/sdlc-context-planning/SKILL.md) — Chọn đúng ngữ cảnh cho một task và kiểm soát ngân sách context.
- [sdlc-verification-planning](skills/sdlc-verification-planning/SKILL.md) — Định nghĩa DoR, DoD và bằng chứng xác minh cụ thể theo AC.
- [sdlc-checkpoint-planning](skills/sdlc-checkpoint-planning/SKILL.md) — Lập điểm lưu, điều kiện rollback và quy trình khôi phục sau gián đoạn.
- [sdlc-replanning](skills/sdlc-replanning/SKILL.md) — Phân tích thay đổi, giữ lịch sử và lập lại đúng phần kế hoạch bị ảnh hưởng.
- [sdlc-plan-review](skills/sdlc-plan-review/SKILL.md) — Review tính đầy đủ, khả thi, truy vết và điều kiện bắt đầu của kế hoạch.
- [sdlc-plan-approval](skills/sdlc-plan-approval/SKILL.md) — Trình duyệt đúng phiên bản kế hoạch, lưu Plan Baseline và bàn giao trạng thái thực thi.
- [sdlc-planning](skills/sdlc-planning/SKILL.md) — Điều phối Phase 4 từ ba baseline tới kế hoạch triển khai đã duyệt.
