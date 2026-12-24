# Chuyển dữ liệu qua Skill Contract 2.0

Dùng [khung trao đổi](contract.yaml) và [ví dụ](../examples/exchange.yaml). Bên gọi trích đúng dữ liệu cần thiết. Tên input là vai trò nghiệp vụ, có thể ánh xạ từ hồ sơ hoặc câu trả lời. Kiểm tra cả status, domain_status và blockers trước khi chuyển bước. Nếu thiếu dữ liệu, chỉ yêu cầu đúng phần thiếu.

| Input | Nguồn có thể dùng |
|---|---|
| request, question_or_idea, question, task | Yêu cầu gốc, câu còn mở hoặc chênh lệch cần kiểm chứng |
| scope, constraints | discovery.in_scope, hard_constraints và điều kiện đã được duyệt |
| discovery, feasibility, risks, options | Các khóa tương ứng trong phase-one.yaml |
| option | Phần tử options có ID bằng assessment.selected_option hoặc phương án đang so sánh |
| evidence, research, findings | research_input.record_ref trỏ tới record.yaml, lấy evidence, decisions, readiness và questions bằng ID |
| handoff | phase-one.yaml cùng handoff.md, lấy assessment.state, revision, decision và conditions |
| context | Câu hỏi, đối tượng, hệ quả, ID quyết định và nguồn liên quan |
| requirements, rules, domain, scenarios, nfr, decisions | Các danh sách cùng tên trong dossier.json |
| dossier, spec, review | dossier.json, spec.md, review.json cùng thư mục version |
| approval, baseline | approval.json và thư mục baseline của đúng phiên bản |

## Xử lý kết quả

- WAITING_INPUT hoặc PENDING_APPROVAL → hỏi người có thẩm quyền rồi dừng. Không suy ra đồng ý.
- BLOCKED hoặc NEED_RESEARCH → giữ điểm chặn, chỉ chuyển câu cần xác minh cho sdlc-research nếu còn ngân sách và đúng phạm vi. Nếu chưa có dữ kiện mới, trả tình trạng cho người gọi.
- REDUCE_SCOPE hoặc NO_GO → trả điều phối Phase 1 để xin quyết định. GO chỉ là đề xuất. HANDOFF_READY mới cho phép chuyển sang Phase 2.
- CHANGES_REQUESTED → điều phối viên đọc owner trong finding, chuyển cho skill đó sửa rồi tạo lại spec và review. Nếu owner nằm trong stack, kết thúc lượt con trước.
- PASS → trình phê duyệt. BASELINED → chuyển liên kết snapshot cùng điều kiện tới bước sau.

## Ví dụ thay đổi có giới hạn

Thay đổi tập vai trò được phép thực hiện một thao tác. Từ FR-01 truy DEC-01, R-01, BRL-01, SCN-01, SEC-01 và AC-02. Xin lựa chọn sản phẩm qua sdlc-clarification, đánh giá lại nguy cơ theo sdlc-risk. Nếu vượt giới hạn đã duyệt, chuyển sdlc-handoff thay vì tự sửa phạm vi. Giữ bản gốc. Khi được phép, tạo version khác, cập nhật bảng quyền và bổ sung ca từ chối cho thành viên thường. Đối chiếu cả điều kiện khóa và nhóm đã kết thúc. Dùng lại bằng chứng minh họa còn hiệu lực.

## Phase 3 · Định tuyến theo dữ liệu

| Trường | Đọc từ |
|---|---|
| baseline_spec | S/baseline/ đã qua verify của sdlc-spec-approval. spec_digest lấy từ checksum của cả snapshot |
| system_profile, architecture, ux_flows | registry.artifacts theo type, đọc đúng path có freshness CURRENT |
| requirements, domain, rules, nfr, scenarios, acceptance, risks | S/baseline/dossier.json theo ID. Giữ nguyên số phiên bản và căn cứ |
| decision_context | ID và quyết định đang xét, lựa chọn thay thế, ràng buộc và người có thẩm quyền |
| design | D/design.json, D/registry.json và tài liệu có path trong registry |
| design_review | D/review.json gắn đúng digest |
| design_baseline | D/baseline/ đã qua verify với S tương ứng |

Trước khi gọi, đối chiếu contract.yaml và chuyển artifact_refs dưới dạng danh sách ID. Bên nhận trả updated_artifacts, impact và authority. Với thay đổi xuyên giai đoạn, lưu bản đề xuất trước rồi quay lại đúng chủ sở hữu. Sau khi duyệt thay đổi, tính lại tác động theo ID và review bản mới. Nếu bảng quan hệ hoặc bằng chứng không đủ, ghi rõ phần phải kiểm tra thủ công.


## Phase 4

Xem [ánh xạ CLI và hồ sơ](../skills/sdlc-planning/workflow.md). Sự kiện mà skill gửi host khác với sự kiện đổi tiến độ task trong SQLite. Ví dụ trao đổi 1.1 vẫn hợp lệ nhờ các trường bổ sung tùy chọn.


## Phase 5

plan_baseline và task_contract lấy từ plan.json đã seal. plan_status lấy bằng status. history lấy bằng history. workspace_ref do host cấp, interface_refs tra registry thiết kế. test_plan và security_controls tra test-design và security-design. diff_ref, execution_ref và defect_id lấy theo ID trong history của run.py. failure_ref và expected lấy từ evidence và verification. completions lấy từ trạng thái COMPLETED cùng review. integrated_evidence là báo cáo ở release.json. Mẫu của từng skill là đầu ra trao đổi với điều phối viên, không truyền trực tiếp thay lệnh CLI. Trường dùng chung được ánh xạ theo ID ổn định.

## Phase 6

implementation_baseline lấy từ I/baseline, previous_release từ Release Baseline trước hoặc khai báo lần đầu. target từ người giao và registry môi trường. pipeline_ref, configuration_ref, authorization_ref là các tham chiếu có quyền tại host. design_baseline, data_model, acceptance và nfr lấy từ Phase 2–3 theo ID. rollout_policy lấy từ stages và limits, deployment_contract từ begin. symptom lấy từ tín hiệu đã lọc. Các input khác tra outputs trong registry.yaml, ghép đúng release_id, environment và digest. Output template cho trao đổi giữa skill khác với event JSON của CLI. Giữ lịch sử qua deployment ID, task ID, execution ID và source revision.

## Phase 7

project_state lấy từ status và release.py runtime. baseline_refs lấy từ bản chốt P1–6 theo version. origin_ref, feedback_source và request từ sự kiện đầu vào đã lọc. inventory, release_refs, indicators, incident_refs và usage_refs từ Phase 6. external_source, research_refs và policy_ref từ research hoặc nguồn có thẩm quyền. nfr từ dossier, evidence_refs từ registry tương ứng. Các vai trò dữ liệu khác dùng outputs của skill trong registry.yaml. Mẫu output của skill là hợp đồng trao đổi với điều phối, khác JSON sự kiện CLI. ID cần kèm project, revision và cycle khi nối qua phiên bản.

