> Tài liệu lịch sử. Xem [hướng dẫn hiện hành](README.md) để cài v10.3.0.

# SDLC Skills 5.0.0 · Từ ý tưởng đến thiết kế đã duyệt

35 skill, Skill Contract 1.1. Ba điểm vào là sdlc-inception (phạm vi), sdlc-definition (đặc tả) và sdlc-design (thiết kế). Mỗi skill nghiệp vụ dùng được riêng với dữ kiện tương đương. Gói Markdown/YAML hướng dẫn agent. Tiện ích Python 3.10+ chạy tại máy, không cần cài thư viện ngoài.

## Cài và nâng cấp

Chép 50 thư mục con của skills/ vào .agents/skills/ của Codex hoặc .claude/skills/ của Claude Code. Sau khi cài, đường dẫn ví dụ là .agents/skills/sdlc-design/SKILL.md. Với v3, lưu bản tùy chỉnh và thay 17 thư mục cũ bằng bản mới, bổ sung 18 thư mục. Giữ một bản mỗi ID. Không đổi hồ sơ đã duyệt. Giữ thư mục gói giải nén để tra ví dụ, shared và chạy kiểm thử. Với plugin tự xây, dùng [danh mục](registry.yaml), [mẫu trao đổi](shared/contract.yaml) và contract.yaml bên cạnh từng skill.

- Codex — `$sdlc-design Đọc baseline SCOPE-01 v1.0.0, thiết kế quyền sửa bản ghi và trình duyệt trước khi lập task.`
- Claude Code — `/sdlc-api-design Thiết kế contract chỉnh sửa bản ghi dựa trên FR-01 và BRL-01.`
- Gọi lại từ bước khác — truyền ID liên quan, thay đổi, ngân sách còn lại và kết quả cần nhận. Áp dụng chính sách trước khi ghi quyết định.

## Điểm bắt đầu theo giai đoạn

1. [Discovery và đánh giá](skills/sdlc-inception/SKILL.md) → HANDOFF_READY.
2. [Phân tích và chốt đặc tả](skills/sdlc-definition/SKILL.md) → baseline đặc tả. Xem [hướng dẫn Phase 1–2](phase-1-2.md).
3. [Điều phối thiết kế](skills/sdlc-design/SKILL.md) → [hướng dẫn hồ sơ, Impact, Authority và lệnh CLI](skills/sdlc-design/references/workflow.md) → baseline thiết kế. Bàn giao hai phiên bản cho Phase 4.

## Chạy thử từ gốc gói

```bash
python3 -m unittest discover -s tests
python3 skills/sdlc-design/scripts/design.py impact examples/design-trip FR-01
python3 skills/sdlc-design/scripts/design.py authority reuse new_dependency
```

[Dữ liệu giả lập](examples/design-trip/design.json) nối với [đặc tả app minh họa](examples/trip/spec.md). Lệnh impact cho biết API-01 cần cập nhật, TD-01 cần review và UX-01 cần kiểm tra tác động. Ví dụ chưa chèn checksum thật. Bộ test tạo xác nhận giả trong thư mục tạm để đi trọn hai cổng duyệt. Không dùng chúng cho dự án thật.

## Tương thích Contract 1.1

Giữ các trường cấp cao inputs, outputs, writes và calls. execution chuyển từ chuỗi sang object có supports_incremental, supports_standalone, parallelizable và isolation. Thêm artifacts, approval, các trường trao đổi tùy chọn và [policy](shared/authority.json). Host tự viết đọc execution.supports_incremental thay vì so chuỗi. Mọi skill có policy và contract.md cục bộ để dùng riêng. Nếu tùy chỉnh chính sách, cập nhật đồng bộ và kiểm tra lại những quyết định bị ảnh hưởng.

Registry.yaml tại gốc liệt kê skill. Registry.json trong thư mục thiết kế của dự án theo dõi tài liệu thực, kể cả đầu ra Phase 1–2 được đăng ký dưới dạng bản tham chiếu. Kết quả phụ thuộc vào liên kết và loại quyết định đã khai báo. Luồng agent, phân quyền thật và đối chiếu ngữ nghĩa vẫn do host, người vận hành và reviewer chịu trách nhiệm.

## Danh mục


- [P2 · sdlc-acceptance](skills/sdlc-acceptance/SKILL.md)
- [P3 · sdlc-api-design](skills/sdlc-api-design/SKILL.md)
- [P3 · sdlc-architecture](skills/sdlc-architecture/SKILL.md)
- [P3 · sdlc-architecture-decision](skills/sdlc-architecture-decision/SKILL.md)
- [P2 · sdlc-business-rules](skills/sdlc-business-rules/SKILL.md)
- [P2 · sdlc-clarification](skills/sdlc-clarification/SKILL.md)
- [P3 · sdlc-component-design](skills/sdlc-component-design/SKILL.md)
- [P3 · sdlc-data-design](skills/sdlc-data-design/SKILL.md)
- [P2 · sdlc-definition](skills/sdlc-definition/SKILL.md)
- [P3 · sdlc-design](skills/sdlc-design/SKILL.md)
- [P3 · sdlc-design-approval](skills/sdlc-design-approval/SKILL.md)
- [P3 · sdlc-design-review](skills/sdlc-design-review/SKILL.md)
- [P1 · sdlc-discovery](skills/sdlc-discovery/SKILL.md)
- [P2 · sdlc-domain-modeling](skills/sdlc-domain-modeling/SKILL.md)
- [P1 · sdlc-feasibility](skills/sdlc-feasibility/SKILL.md)
- [P1 · sdlc-handoff](skills/sdlc-handoff/SKILL.md)
- [P1 · sdlc-inception](skills/sdlc-inception/SKILL.md)
- [P3 · sdlc-infrastructure-design](skills/sdlc-infrastructure-design/SKILL.md)
- [P3 · sdlc-integration-design](skills/sdlc-integration-design/SKILL.md)
- [P3 · sdlc-logic-design](skills/sdlc-logic-design/SKILL.md)
- [P2 · sdlc-nfr](skills/sdlc-nfr/SKILL.md)
- [P3 · sdlc-reliability-design](skills/sdlc-reliability-design/SKILL.md)
- [P2 · sdlc-requirements](skills/sdlc-requirements/SKILL.md)
- [P1 · sdlc-research](skills/sdlc-research/SKILL.md)
- [P1 · sdlc-risk](skills/sdlc-risk/SKILL.md)
- [P2 · sdlc-scenarios](skills/sdlc-scenarios/SKILL.md)
- [P3 · sdlc-security-design](skills/sdlc-security-design/SKILL.md)
- [P2 · sdlc-spec-approval](skills/sdlc-spec-approval/SKILL.md)
- [P2 · sdlc-spec-review](skills/sdlc-spec-review/SKILL.md)
- [P2 · sdlc-specification](skills/sdlc-specification/SKILL.md)
- [P3 · sdlc-system-analysis](skills/sdlc-system-analysis/SKILL.md)
- [P3 · sdlc-technology-selection](skills/sdlc-technology-selection/SKILL.md)
- [P3 · sdlc-test-design](skills/sdlc-test-design/SKILL.md)
- [P3 · sdlc-ui-design](skills/sdlc-ui-design/SKILL.md)
- [P3 · sdlc-ux-design](skills/sdlc-ux-design/SKILL.md)
