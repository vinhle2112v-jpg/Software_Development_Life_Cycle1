> Tài liệu lịch sử. Xem [hướng dẫn hiện hành](README.md) để cài v10.3.0.

# SDLC Skills 4.0.0 · Khám phá và đặc tả phần mềm

[Ánh xạ đầu vào và xử lý kết quả](shared/mapping.md) · [Mẫu trao đổi](shared/contract.yaml)

17 skill cho hai giai đoạn đầu. [Danh mục](registry.yaml) · [Hợp đồng](skills/sdlc-definition/contract.md) · [Lời gọi mẫu](examples/exchange.yaml) · [Hồ sơ minh họa](examples/trip/dossier.json)

## Dùng ngay

Chép **các thư mục con** của skills/ vào .agents/skills/ cho Codex hoặc .claude/skills/ cho Claude Code ở gốc repo. Mỗi thư mục sdlc-* phải có SKILL.md ngay bên trong. Khi nâng từ v2, so sánh tùy chỉnh nội bộ trước khi thay sáu thư mục cũ. Tránh để hai bản cùng ID. Mọi đường dẫn ví dụ dưới đây tính từ gốc gói giải nén. Giữ gói gốc để chạy ca thử và tra mẫu.

- Khởi tạo — `$sdlc-inception Xác định MVP app minh họa cho nhóm bạn. Dừng trước Phase 2.`
- Tiếp tục — `$sdlc-definition Dùng hồ sơ SCOPE-01 revision 1 đã bàn giao. Trình đặc tả và chờ tôi duyệt.`
- Một bước riêng — `/sdlc-scenarios Phân tích trường hợp tác nhân mất quyền trước khi lưu.`
- Thay đổi — `$sdlc-definition Đánh giá thay đổi quyền sửa dữ liệu. Giữ baseline 1.0.0, tạo nháp mới và chỉ ra quyết định cần thay thế.`

Dùng $ với Codex, / với Claude Code. Host tự xây có thể đọc registry.yaml rồi nạp SKILL.md và contract.yaml của đúng bước. Bản này là bộ hướng dẫn agent và tiện ích kiểm tra cục bộ. Việc định tuyến, kiểm soát ngân sách, phân quyền và xác thực người duyệt thuộc host hoặc người vận hành.

## Quy trình và quyền ghi

| Skill | Nhiệm vụ |
|---|---|
| [sdlc-inception](skills/sdlc-inception/SKILL.md) | Phase 1 · phase_one, handoff |
| [sdlc-discovery](skills/sdlc-discovery/SKILL.md) | Phase 1 · discovery, open_questions |
| [sdlc-research](skills/sdlc-research/SKILL.md) | Phase 1 · research, findings, blockers |
| [sdlc-feasibility](skills/sdlc-feasibility/SKILL.md) | Phase 1 · options, feasibility, blockers |
| [sdlc-risk](skills/sdlc-risk/SKILL.md) | Phase 1 · risks, conditions |
| [sdlc-handoff](skills/sdlc-handoff/SKILL.md) | Phase 1 · handoff, assessment |
| [sdlc-definition](skills/sdlc-definition/SKILL.md) | Phase 2 · dossier, spec, review, approval |
| [sdlc-requirements](skills/sdlc-requirements/SKILL.md) | Phase 2 · requirements |
| [sdlc-domain-modeling](skills/sdlc-domain-modeling/SKILL.md) | Phase 2 · domain |
| [sdlc-business-rules](skills/sdlc-business-rules/SKILL.md) | Phase 2 · rules |
| [sdlc-scenarios](skills/sdlc-scenarios/SKILL.md) | Phase 2 · scenarios |
| [sdlc-clarification](skills/sdlc-clarification/SKILL.md) | Phase 2 · decisions, questions |
| [sdlc-nfr](skills/sdlc-nfr/SKILL.md) | Phase 2 · nfr |
| [sdlc-acceptance](skills/sdlc-acceptance/SKILL.md) | Phase 2 · acceptance |
| [sdlc-specification](skills/sdlc-specification/SKILL.md) | Phase 2 · spec, trace |
| [sdlc-spec-review](skills/sdlc-spec-review/SKILL.md) | Phase 2 · review, findings |
| [sdlc-spec-approval](skills/sdlc-spec-approval/SKILL.md) | Phase 2 · approval, baseline |

Mỗi skill có contract.yaml khai báo đầu vào, đầu ra, quyền ghi, điều kiện tham chiếu, trạng thái và lý do mất hiệu lực. contract.md có cùng nội dung trong từng thư mục để dùng riêng. Chỉ thay đổi một nguồn khi tích hợp và đồng bộ các bản khi phát hành. Hãy áp dụng [quy tắc gọi](skills/sdlc-definition/contract.md) khi dùng từng bước riêng lẻ.

## Dữ liệu dự án

1. Tiếp nhận .spec/phase-one/<scope-id>/phase-one.yaml và .spec/research/<scope-id>/record.yaml từ Phase 1. Hồ sơ v2 đọc được theo các khóa cũ. Với hồ sơ thiếu revision hoặc xác nhận thì đối chiếu nguồn thật trước khi nâng trạng thái.
2. Tạo .spec/definition/<scope-id>/<version>/ từ [mẫu dossier](skills/sdlc-definition/templates/dossier.json). metadata.handoff_state lấy từ assessment.state, confirmed_revision từ decision.scope_revision, handoff_ref trỏ hồ sơ đã xác nhận. Ghi người có quyền duyệt vào approvers theo phân quyền dự án. Không tự cấp quyền.
3. Tất cả bản ghi trong danh sách nghiệp vụ có id duy nhất, text và refs trỏ ID nội bộ. Với nguồn ngoài dùng sources kèm locator và status=verified sau khi kiểm chứng. Dùng [ví dụ đầy đủ theo lát cắt quyền sửa](examples/trip/spec.md) và [dữ liệu](examples/trip/dossier.json) để xem dạng risks, conditions, decisions và AC. Với assumptions/questions đang dùng, ghi confirmed/resolved cùng refs, hoặc deferred kèm priority P2/P3, owner, due. Với history ghi thêm before, after, actor, at, reason. Điều kiện closed cần evidence, điều kiện open cần due_phase dạng số 3–7, owner, due, pass_if và fallback.
4. Tạo spec.md, review.json theo [mẫu](skills/sdlc-spec-review/templates/output.json). Mỗi finding có id, severity, status, evidence, impact, owner và verification. Khi PASS, trình đúng digest và version. Chỉ sau xác nhận thật mới lập approval.json theo [mẫu](skills/sdlc-spec-approval/templates/output.json).

## Kiểm tra và lưu phiên bản

Python 3.10+ với thư viện chuẩn. Thay đường dẫn hồ sơ ví dụ bằng thư mục làm việc thực cho từng lệnh. Ví dụ kèm theo chỉ có dossier và spec, do đó chỉ chạy được check trước khi bổ sung review và xác nhận.

```bash
python3 skills/sdlc-spec-review/scripts/gate.py check examples/trip
python3 skills/sdlc-spec-review/scripts/gate.py review examples/trip
python3 skills/sdlc-spec-approval/scripts/gate.py seal examples/trip
python3 skills/sdlc-spec-approval/scripts/gate.py verify examples/trip
```

- check kiểm tra dữ liệu, in digest của dossier.json và spec.md. Điền digest vào review.json khi đã đọc và review thực tế.
- review kiểm tra PASS, lỗi còn mở và liên kết nội dung. Điền review_digest vào approval.json cùng digest sau xác nhận. Thời gian ISO 8601 có múi giờ.
- seal kiểm tra điều kiện kỹ thuật, tạo baseline/ gồm bốn tệp và checksum. Chạy lại cùng dữ liệu sẽ kiểm tra bản đã lưu. Khi đổi nội dung, tạo thư mục version mới.
- verify đọc lại baseline tại thư mục phiên bản. Checksum chỉ giúp phát hiện thay đổi so với dấu kiểm đã lưu. Cần dùng cơ chế quyền ghi và lịch sử của repo để bảo vệ hồ sơ. Người review kiểm tra ý nghĩa, nguồn thật, trạng thái bàn giao và thẩm quyền phê duyệt. Không dùng dữ liệu giả lập để duyệt công việc thật.

Chạy `python3 tests/test_gate.py` để thử bằng thư mục tạm. Hướng dẫn điều phối và chống vòng lặp được thực thi bởi agent hoặc host. Các ca này kiểm tra công cụ quản lý hồ sơ.
