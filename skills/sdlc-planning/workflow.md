# Vận hành Phase 4

Từ thư mục skills/sdlc-planning, gọi python3 scripts/plan.py. Dùng Python 3.10+ và cài sdlc-design cùng cấp. Các tên P, Q trong lệnh đại diện cho đường dẫn thư mục, thay bằng đường dẫn dự án thật. Công cụ dùng JSON UTF-8, SQLite và các snapshot đã duyệt. Không chạy code ứng dụng, test sản phẩm hoặc khởi chạy agent.

## 1. Đầu vào và phân rã

Tạo P tại .spec/planning/<scope_id>/<version>/. Tạo inputs.json với ba khóa scope, spec, design là đường dẫn tương đối từ P hoặc tuyệt đối. scope trỏ file JSON gồm scope_id, revision, state từ assessment.state và confirmation_ref đúng metadata.handoff_ref của đặc tả đã được xác nhận. Đối chiếu tham chiếu này tới biên nhận gốc. spec và design trỏ thư mục phiên bản chứa baseline/. Giữ các nguồn này để xác minh về sau. Chạy:

    python3 scripts/plan.py sources P

Đưa nguyên kết quả vào binding của plan.json. Mẫu templates/output.json của sdlc-planning mô phỏng quyền sửa chi phí. Thay dữ liệu demo, người duyệt và workspace_revision bằng giá trị thực. Mỗi story có epic, feature, outcome và token_limit. Mỗi milestone có exit và token_limit. Danh sách milestones xác định thứ tự, mọi task mốc trước phải hoàn tất. Công việc nhỏ có thể dùng một story, một task và một mốc. Giữ các ràng buộc và kiểm tra bắt buộc ở mọi mức.

Dùng mẫu của sdlc-task-definition. Đưa từng Task Contract 1.0 vào tasks[]. Các phần kết quả do bên điều phối hợp nhất theo ID, tuyệt đối không ghi đè snapshot. Tất cả danh sách đều khai báo tường minh, dùng [] cho phần tùy chọn. refs chứa ID trong dossier, artifacts chứa ID trong registry thiết kế. Mỗi verification có ID duy nhất, case trỏ ID test case đã thiết kế, refs phải chứa AC của case đó. Nếu một việc chỉ là hạ tầng, gắn phép kiểm nghiệm thu phù hợp đã được phê duyệt hoặc làm rõ phạm vi trước khi chốt. Phạm vi mặc định bao trọn bản thiết kế đã chọn. Nếu chỉ lập kế hoạch cho một lát cắt, dùng hồ sơ tương ứng.

## 2. Kiểm soát và phân công

    python3 scripts/plan.py graph P
    python3 scripts/plan.py authority approved_implementation new_dependency
    python3 scripts/plan.py check P

- graph trả sóng tuần tự theo milestone, xung đột, quan hệ ngược và đường găng chỉ tính phụ thuộc cứng theo minutes. wave_minutes là lịch theo heuristic, không phải tối ưu đảm bảo. prefers chỉ phá hòa, depends_on là bắt buộc. Cùng profile chiếm một slot. Tạo profile riêng cho các worker độc lập. Xét đường dẫn tương đối đúng chữ hoa, cha/con, tài nguyên khai báo và profile. Dùng resources cho cùng một database, migration, cổng hoặc alias dùng chung.
- execution-policy.json giới hạn hành động. Thay đổi phạm vi, hành vi hoặc thiết kế chuyển về phase_1, phase_2 hoặc phase_3. approval cần authorization_ref riêng đã xác minh. Thiếu tag quen thuộc cần người duyệt. Kiểm tra quyền thật và giới hạn môi trường trước khi giao.
- check kiểm tra baseline, phụ thuộc, quyền khai báo, nguồn, coverage, test, condition, ước lượng và gói ngữ cảnh. Ghi registry.json từ plan.json cùng digest trả về. Nếu còn điều kiện đến hạn trước hoặc trong Phase 4, ghi bằng chứng vào closed_conditions theo ID. Điều kiện sau đó phải gắn task. Nếu thay đổi phải chạy lại check.
- budget gồm input, output, review, retry tính theo token và tool_calls theo lượt. estimate_tokens gồm ba mốc thấp, dự kiến và cao. Cộng trần task theo story, milestone và tổng. Tổng ngân sách theo phiên bản kế hoạch. Cần cộng cả bản cũ khi quản lý chi phí dự án nhiều phiên bản. Ước tính gói JSON bằng byte UTF-8 chia ba, không bảo đảm khớp tokenizer. Cần dành chỗ cho prompt, tool và tệp đọc thêm. Context JSON gồm nguồn liên quan, quyết định, các tài liệu JSON đã chọn và danh mục tệp khác. Host đọc tệp nguồn theo nhu cầu và đo lại.
- Tệp việc phải có include, exclude, read, write, outputs, ready, done, escalate và checkpoint. Chỉ khai báo đường dẫn tương đối đã chuẩn hóa, không glob. Nêu lý do phụ thuộc trong dependencies_reason. Scope thực phải được reviewer so với diff.

## 3. Review và duyệt

    python3 scripts/plan.py review P
    python3 scripts/plan.py seal P
    python3 scripts/plan.py verify P

Sau khi kiểm tra ngữ nghĩa, điền review.json từ mẫu sdlc-plan-review với digest của check và thời gian ISO có múi giờ. Mỗi finding gồm id, severity, status, owner, evidence, impact và verification. Chỉ PASS khi không còn BLOCKER, CRITICAL, MAJOR mở. Sau review nhận review_digest. Trình người duyệt scope_id, version, hai digest và các cam kết. Sau xác nhận thực tế điền approval.json từ sdlc-plan-approval với status approved, by, at, confirmation_ref và các giá trị đã trình. seal tạo baseline/ riêng và chỉ cho phép thử lại cùng nội dung. verify đọc bản đã lưu, kiểm tra cả đầu vào Phase 1–3. Công cụ đối chiếu dữ liệu, không xác thực tài khoản hoặc nội dung bằng chứng. Dùng quyền repo và người duyệt độc lập bảo vệ hồ sơ.

## 4. Chuẩn bị và ghi nhận thực thi khi được giao

    python3 scripts/plan.py status P
    python3 scripts/plan.py context P T01
    python3 scripts/plan.py event P event.json
    python3 scripts/plan.py history P

status trả available, reservations, usage, checkpoints và trạng thái hiện tại tính từ log. context trả JSON để host nạp có chọn lọc. event nhận một sự kiện mỗi lần, ID duy nhất, ví dụ:

    {"id":"E1","task":"T01","actor":"dev-a","to":"ASSIGNED","profile":"backend","readiness_ref":"DoR-01"}
    {"id":"E2","task":"T01","actor":"dev-a","to":"IN_PROGRESS"}
    {"id":"E3","task":"T01","actor":"dev-a","to":"PAUSED","usage":{"tokens":850,"tool_calls":2,"basis":"measured"},"checkpoint":{"revision":"r1","files":["src/Component.ext"],"completed":["Đọc quy tắc"],"remaining":["Chạy test"],"issues":[],"verification":[],"next_action":"Kiểm tra diff"}}
    {"id":"E4","task":"T01","actor":"dev-b","to":"READY","workspace_revision":"r1","files":["src/Component.ext"],"reconciliation_ref":"diff-02"}

Sau READY cần claim lại qua ASSIGNED. Trước khi resume, đối chiếu cả nội dung diff, file mới và các kiểm tra thực tế. Nếu lệch, hòa giải ngoài công cụ và lập lại kế hoạch khi cần. Mốc bình thường:

    READY → ASSIGNED → IN_PROGRESS → IMPLEMENTED → VERIFYING → REVIEWING → COMPLETED

Khi chuyển REVIEWING, gửi scope_check_ref và evidence, ví dụ {"V01":{"result":"PASSED","ref":"report-01"}}. Khi chuyển COMPLETED, actor phải khác người thực hiện và cung cấp review_ref. Sau VERIFICATION_FAILED hoặc CHANGES_REQUESTED, quay lại READY rồi claim lại. Các sự kiện lỗi, hủy, mở lại cần reason. BLOCKED và PAUSED cần checkpoint. Thao tác gắn usage không kèm to là lần ghi chi phí phát sinh, có thể dùng basis estimated. Nếu vượt ngân sách, ghi usage riêng, lưu checkpoint và lập lại kế hoạch. Công cụ không tự đo token hay gọi model.

Các sự kiện được ghi nối tiếp trong P/execution/state.sqlite theo transaction. ID trùng cùng nội dung an toàn khi thử lại. Reservation có hiệu lực giữa những tiến trình dùng cùng DB trên máy cục bộ. Với nhiều máy hoặc nhiều phiên bản, host cần khóa liên kế hoạch và kiểm soát quyền thực tế. File SQLite không bảo vệ trước người có quyền sửa trực tiếp. Không ghi khóa bí mật vào sự kiện.

## 5. Khi thay đổi

    python3 scripts/plan.py impact P FR-01
    python3 scripts/plan.py delta P Q

Chạy impact với bản cũ còn nguyên, đọc thêm tác động mềm bằng công cụ design.py. Danh sách preserved_candidates cần người đối chiếu. Tạo Q với version khác, nhập binding mới và lịch sử gồm change_id, reason, previous_plan, before, after, actor. delta so hợp đồng theo ID và báo nguồn đổi. Không sao chép biên nhận, baseline hay execution DB từ bản cũ. Chỉ chuyển sau kiểm tra lại. Điều phối viên quyết định task nào cần kiểm chứng lại, không tự coi nhiệm vụ cũ là hoàn tất trên bản mới.
