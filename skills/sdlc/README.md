# SDLC 43.23.0 · Framework Core

Xem [Plugin & Agent Integration](../../integration/README.md) trước khi dùng. Hướng dẫn bên dưới mô tả runtime tương thích v10.3.0.

Xem [hướng dẫn tài nguyên v10.2](OPT.md) để chọn độ sâu, giới hạn và cách nâng cấp.

Cài toàn bộ skills/ và shared/ cùng cấp. Giữ bản gốc v9 hoặc v10.0 và sao lưu dữ liệu dự án trước khi nâng cấp. Cập nhật quyền truy cập cho ID sdlc và các ID nghiệp vụ được cấp. Kiểm tra phiên bản policy vì đổi cấu hình làm mất hiệu lực của bằng chứng phụ thuộc. Không thay thế ledger hoặc nâng quyền tự động. Chỉ mục dùng phase 0 cho điểm vào toàn cục. Bảy phase nghiệp vụ giữ nguyên ID. Các skill có thể chạy độc lập với contract.yaml đã hợp nhất mặc định từ registry/defaults.json. Dùng [Skill Contract](contract.md), [quy tắc bàn giao](../../shared/mapping.md) và [Governance](../../shared/governance-contract/README.md).

## Báo cáo và nghiệm thu

Đọc [quy trình phiên bản 10.3](../../shared/reporting/README.md). Các thao tác báo cáo dùng sổ Governance.

## Chạy thử từ gốc gói

```bash
S=skills/sdlc
python3 -B "$S/sdlc.py" doctor
python3 -B "$S/sdlc.py" onboard . SCOPE-01
python3 -B "$S/sdlc.py" analyze "$S/examples/request.json"
python3 -B "$S/sdlc.py" plan "$S/examples/project.json" "$S/examples/request.json"
python3 -B "$S/sdlc.py" lookup producers review
python3 -B "$S/sdlc.py" reference sdlc-release sdlc-release-readiness missing sdlc-release 3
python3 -B "$S/examples/demo.py"
python3 -B "$S/sdlc.py" evaluate
python3 -B -m unittest discover -s tests
```

Demo tạo dữ liệu tạm, mô phỏng 1 bước research và dọn sạch. Dùng dữ liệu giả cho quyền, biên nhận, kết quả và bằng chứng. Không kết nối hạ tầng. Python 3.10+ dùng thư viện chuẩn. Lệnh plan và analyze chỉ đọc dữ liệu, kết quả là dự kiến. Host phải xác minh baseline bằng CLI phase và đối chiếu dữ liệu nghiệp vụ trước khi cho phép chạy. Trên host có nạp skill, có thể yêu cầu `$sdlc Chỉ phân tích ảnh hưởng khi cho vai trò được đề xuất sửa bản ghi. Chưa sửa code.`

## 16 thành phần

Mã điều phối nằm trong core/engine.py, điểm vào là sdlc.py. Sổ vận hành dùng chung giao dịch SQLite với Governance để tránh lệch trạng thái.

| Thành phần | Điểm tích hợp | Phạm vi |
|---|---|---|
| 01 Global SDLC Orchestrator | run, main | Nhận mục tiêu và quản lý một bước mỗi lần |
| 02 Intent & Request Analysis | analyze | Nhận diện tiếng Việt bằng quy tắc, trả ứng viên và giới hạn hành động |
| 03 Project Onboarding | onboard, revision | Quan sát dấu hiệu cấp gốc, phân loại new, existing, partial, legacy và đọc HEAD sạch nếu có Git |
| 04 State Resolver | resolve, status | Tách scope, kiểm tra chuỗi baseline và trạng thái run |
| 05 Project Profile | profile | Chọn mức cao hơn giữa dự án, tính năng và tín hiệu nhạy cảm |
| 06 Skill Registry | registry/, reg, references | Năng lực, đầu vào, đầu ra, authority, chế độ tham chiếu |
| 07 Adaptive Router | plan, change_route | Bỏ qua baseline đủ điều kiện, gọi lại route của Phase 7 |
| 08 Workflow Engine | graph, run | DAG theo thứ tự topo, chạy tuần tự và kiểm soát chuyển trạng thái |
| 09 Policy & Authority | Ledger.preflight, adapter | Kiểm tra quyền, phê duyệt, điều kiện và hook áp dụng |
| 10 Context & Token | context, usage | Chọn tham chiếu tối thiểu, khóa tái sử dụng theo phiên bản, ngân sách kế thừa |
| 11 Project Memory | memory | Lấy tối đa bốn ID tri thức và quyết định gần nhất còn hiệu lực theo scope |
| 12 Artifact & Traceability | artifact, verified, producer, trace | Kiểm tra chủ thể, liên kết, bản được duyệt và bằng chứng |
| 13 Execution Coordinator | dispatch, return, commit | Giữ khóa cho bước ghi, chuyển việc cho host và đối chiếu kết quả |
| 14 Adapter Layer | adapter, adapters/ | Manifest năng lực của Codex, Claude Code, Copilot và Generic mặc định tắt |
| 15 Checkpoint & Recovery | pause, resume, reconcile, abandon | Chặn khi đổi nguồn, quyền hoặc kết quả ngoài chưa rõ |
| 16 Evaluation & Observability | evaluate, doctor, metrics | Kiểm thử định tuyến, đối chiếu chỉ mục, lịch sử và mức dùng |

## 6 Runtime Contract 1.0

Mỗi schema JSON theo Draft 2020-12 có ví dụ cùng tên. Dùng `check NAME FILE` để kiểm tra cấu trúc và `contract NAME` để xem schema. Dữ liệu được nối bằng ID và scope.

| Contract | Ví dụ | Nội dung |
|---|---|---|
| [Request](contracts/request.schema.json) | [request](examples/request.json) | Intent auto, lệnh tường minh hoặc ID nghiệp vụ, mode, hạn mức, thay đổi |
| [Project](contracts/project.schema.json) | [project](examples/project.json) | Môi trường, revision, profile, scope, quan sát và baseline |
| [Workflow](contracts/workflow.schema.json) | [workflow](examples/workflow.json) | Nút theo thứ tự phụ thuộc, lý do chọn, bước bỏ qua, điều kiện dừng |
| [Run](contracts/run.schema.json) | [run](examples/run.json) | Cursor, mã kiểm tra đầu vào, ID bàn giao, dư ngân sách, lịch sử |
| [Context](contracts/context.schema.json) | [context](examples/context.json) | Tham chiếu, tầng nạp, khóa và dự toán |
| [Adapter](contracts/adapter.schema.json) | [adapter](examples/adapter.json) | Danh tính do host xác thực, công cụ và quyền khả dụng |

## Giao thức host

Dùng một thư mục Governance cho mỗi dự án. Tạo scope riêng cho mỗi tổ hợp repo, tính năng, môi trường và thay đổi cần cô lập. Trong monorepo, host xác định thư mục ảnh hưởng. Với nhiều repo, dùng từng hồ sơ và liên kết qua ID được xác minh. Không suy diễn trạng thái hiện tại từ Git. Giá trị UNVERIFIED chặn chạy. Cung cấp revision đã xác minh từ host, gồm nguồn và cấu hình liên quan. Nếu code thay đổi có chủ đích, giữ revision của đầu vào gốc cho đến khi bàn giao, ghi digest mới vào artifact và dùng hồ sơ mới ở lần chạy tiếp.

- Xác nhận ý định và quyền. Chọn mode read, draft, write hoặc release. Phân tích chỉ đọc không được thay đổi sản phẩm. Sự kiện điều phối vẫn ghi sổ cục bộ. Nếu không được ghi bất cứ thứ gì chỉ dùng analyze, plan và lookup. Với nhiều mục tiêu hãy tách yêu cầu và phân bổ hạn mức tổng. Tra [intent](registry/intents.json) để chọn lệnh. Phân loại bằng từ khóa có thể hiểu sai, phải rà soát trước khi cho phép tác động.
- Truy vấn cục bộ dùng status, trace, history, metrics hoặc live. Với explain xem reason và skipped của plan. Với resume dùng sự kiện của run đang tạm dừng. Dùng `--help` xem cú pháp. Với workflow rỗng, xác minh các baseline cũ hoặc thực hiện truy vấn. Không tạo lượt thực thi giả.
- baselines là ánh xạ số phase dạng chuỗi sang ID sự kiện baseline. Cung cấp chuỗi liên tục từ 1. Các đầu ra đại diện lần lượt là handoff, baseline, design_baseline, plan_baseline, implementation_baseline, release_baseline. Mỗi ID phải có phê duyệt, gate và seal từ phase nguồn. Với dữ liệu thiếu hoặc không liên tục hãy đối soát trước hoặc gọi trực tiếp skill cần thiết. Không bỏ qua đặc tả vì đã có source code.
- Với change, fix hoặc feature chưa phân loại, dừng sau tiếp nhận. Dùng workflow mới với request.change chứa category, level, criteria và nếu cần release_required dạng chuỗi true hoặc false, additional_phases là chuỗi số phân cách bởi dấu phẩy. Sao chép từ hồ sơ Phase 7 đã xác minh. Đối chiếu trước khi thực thi. [Bộ tình huống](examples/cases.json) có các ví dụ.
- Đăng ký các tham chiếu đã lọc bằng govern.py theo [quy ước 30 module](../../shared/governance-contract/index.md). Cấp actor quyền trên scope, sdlc, skill đích và các operation cần thiết. Bắt buộc có constitution, profile, policy, quyền audit và usage, security khi ghi. Các hook bắt buộc do binding chọn, mở rộng bằng conditional trong dispatch. Host xử lý từng hook phù hợp, xác minh nội dung, kiểm tra quyền công cụ và ghi bằng chứng của quyết định. Sổ nằm tại ROOT/ledger.sqlite, bảng core_runs chỉ giữ tiến độ điều phối. Các sổ phase vẫn là nguồn chính thức.

### Sự kiện

Dùng `event ROOT PROJECT REQUEST ADAPTER EVENT`. Bốn tham số cuối là đường dẫn JSON. Dùng cùng hồ sơ đầu vào trong một run. Mỗi sự kiện gửi seq bằng số mục history hiện tại. Khi mất phản hồi, tra status trước khi thử lại.

1. Gửi [create](examples/create.json) rồi [dispatch](examples/dispatch.json). inputs chứa ID sự kiện cho từng khóa bắt buộc của skill. estimate dự trù cả ngữ cảnh và các lời gọi con. Trừ toàn bộ dự toán một lần khi dispatch thành công. Không tính trùng bằng cách ghi thêm usage cho cùng khoản. Host chặn vượt dự toán và đối soát số thực qua metric. Ước lượng context dựa trên byte, chỉ tính gói tham chiếu. Bổ sung chi phí mở tài liệu và sinh kết quả trong estimate.
2. Với ghi ở mức HIGH_ASSURANCE, REGULATED hoặc hành động release, chạy `approval-key PROJECT REQUEST NODE_ID`. Đăng ký change có reason khớp mã này và tham chiếu tài liệu giải thích. Lấy ID approve do người có thẩm quyền xác nhận trên change, truyền trong authorization của dispatch. Xác thực thêm mọi grant đặc thù tại phase. Mode release cần adapter có external và công cụ deployment. Mẫu adapter mặc định không cấp quyền.
3. Host nhận node, context, governance, dispatch và giới hạn lượt. Dùng đúng SKILL.md, đối chiếu các quyền trước từng thao tác và xử lý các đầu ra phụ. Gắn artifact chính mới vào dispatch bằng link có relation=result. Kiểm tra bằng chứng, ghi gate. Khi chuyển phase, nếu đầu ra chính khác artifact được chốt, nối từ đầu ra chính tới artifact đó bằng relation=sealed. Gửi ID sự kiện baseline khi cần chuyển phase.
4. Gửi return với seq, dispatch, inputs gốc, status, domain_status, output và baseline nếu cần. Xem mã [demo](examples/demo.py). Host chỉ chuẩn hóa kết quả thành PASS, APPROVED, READY, VERIFIED hoặc SUCCESSFUL khi điều kiện nghiệp vụ thực sự đạt. CHANGES_REQUESTED chặn chuyển bước. Nếu WAITING_APPROVAL, bổ sung phê duyệt trên đúng output và gửi lại return với seq mới. Với BLOCKED hay WAITING_INPUT, cung cấp audit có action là ID run và outcome RESOLVED sau khi có bằng chứng mới. Truyền ID đó qua resolution ở dispatch kế tiếp.
5. Khi gián đoạn, gửi pause với external=CLEAR hoặc UNKNOWN. Dùng resume nếu CLEAR. Khi UNKNOWN hãy xác minh bên ngoài và ghi audit có action bằng ID checkpoint, outcome RECONCILED. Gửi reconcile với receipt là ID audit. Không lặp thao tác ngoài. Nếu hồ sơ thay đổi, đối soát rồi ghi audit mới với action bằng ID dispatch, outcome RECONCILED. Dùng abandon kèm receipt trên hồ sơ đầu vào gốc để kết thúc lượt đang giữ khóa. Dùng cancel cho lượt chưa có dispatch. Khởi tạo ID mới khi lập kế hoạch lại.
6. Đối chiếu lịch sử, kết quả và chi phí. Host ghi lỗi bị từ chối riêng vì giao dịch lỗi hoàn tác. Giữ dữ liệu nhạy cảm ngoài prompt, hồ sơ mẫu và log.

## Giới hạn

Công cụ chạy cục bộ theo sự kiện. Việc đọc code thực, chạy test sản phẩm, xác minh biên nhận, định tuyến ngôn ngữ tự nhiên phức tạp, gọi công cụ ngoài và thi hành hook ở cấp hệ điều hành do host thực hiện. Manifest là giao diện tích hợp. Không có plugin cài tự động hay kết nối trực tiếp CI/CD. Bộ điều phối chạy tuần tự, khóa ghi theo dự án và môi trường trong cùng sổ. Chưa hỗ trợ khóa phân tán. Kết quả đánh giá dùng dữ liệu mô phỏng, chưa đo chất lượng trên agent sản xuất.
