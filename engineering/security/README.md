# Security & Privacy Engineering · 17.12.0

Gói dùng cùng [đặc tả](../../shared/feature/README.md), [phê duyệt quyết định](../README.md) và [Data Contract](../database/README.md). Dùng lệnh sdlc hoặc python3 launch.py từ gốc gói. Chạy python3 examples/security/demo.py để thử phê duyệt mô phỏng và bằng chứng bị sửa trong thư mục tạm.

## Nâng cấp và phạm vi

Sao lưu dự án, .spec, ledger và wheel đã dùng. Cài wheel mới trong môi trường riêng bằng python3 -m pip install --no-index dist/*.whl. Dùng sdlc --root PROJECT update --check rồi update và doctor. Với dự án mới dùng install --agent codex --mode full. Chạy lại route, duyệt lại nếu basis thay đổi. Muốn quay về phiên bản cũ cần khôi phục đồng bộ snapshot và wheel.

Khởi tạo engineering init nếu chưa có profile. Cờ security_review trong .spec/engineering.json mặc định tắt. Khi bật, mọi tính năng cần profile và các control được chọn. Để bắt buộc ở host, cấu hình feature_required và engineering_required cùng chính sách quyền ghi. Ba cờ frontend_review, backend_review và database_review độc lập. Skill Contract giữ 1.8. Không diễn giải việc cài wheel là chứng nhận bảo mật.

## Bảy điểm kiểm tra

1. Dùng sdlc security profile ID để lấy mẫu rồi lưu vào .spec/security/ID.json. Ghi owner, tài sản, nguồn kèm phạm vi và ngày kiểm tra, rủi ro 1–5, biện pháp, reviewBy dạng YYYY-MM-DD và câu hỏi chưa giải quyết. R1 tối thiểu, R2 thấp, R3 vừa, R4 cao, R5 đặc biệt nghiêm trọng. Mức do tín hiệu gợi ý là sàn nội bộ. Tăng mức nếu ảnh hưởng thực tế cao hơn. Xác nhận lại trước khi sử dụng cho quyết định pháp lý.
2. Chốt yêu cầu và baseline Phase 2. Tín hiệu mở rộng gồm privileged, multi-tenant, sso, mfa, token, consent, personal-data, sensitive-data, minor, health, location, third-party, file-upload, keys, production, cross-border, ai-processing. Ghi mục đích, căn cứ, thời hạn, cách xóa trong privacy của feature. Nếu là chuỗi, các giá trị này được kế thừa khi tạo hồ sơ. Ánh xạ tên ngoài sang tín hiệu chuẩn của framework, ví dụ financial thành finance.
3. Điền policy trong profile. Các tầng tự xuất tệp .spec/security-maps/ID/frontend.json, backend.json, database.json theo layers được chọn. Mỗi tệp là một object có khóa CP-xx và giá trị quan sát, chỉ gồm quy tắc của tầng đó. Tạo bằng adapter hoặc review độc lập. Đối chiếu API, form, SQL và hạ tầng ở dự án thật. CLI chỉ so dữ liệu khai báo. CP-03 là thời gian nghỉ tối đa theo giây, CP-11 là giới hạn lưu theo giây cho phạm vi đã chọn. CP-16 nhận ID bằng chứng, nội dung cần kiểm tra riêng. Giá trị false ở CP-05 và CP-10 nghĩa là không ghi bí mật. Đổi chính sách hay maps làm đổi basis.
4. Chạy sdlc security plan ID, cross-check ID, template ID, check ID FILE. Mỗi nhóm có task, test, reason, control và hợp đồng tương ứng. SC-07 idleTimeout ghi số giây dưới dạng chuỗi. Lệnh privacy dùng cùng hồ sơ. Đưa object vào trường security của engineering template ID. Dùng engineering check, record, phê duyệt Governance, bind và gate trước khi ghi có kiểm soát. REVIEW_REQUIRED không có quyền phát hành.
5. Thu bằng chứng đã lọc theo [schema](results.schema.json) tại .spec/security-results/ID.json. Dùng sdlc security verify ID FILE REVISION. Tệp bằng chứng nằm trong dự án, gắn đúng test, revision, decision_digest và SHA-256 byte. Những tệp chưa kiểm chứng giữ UNKNOWN. Không gửi dữ liệu thật, secret hay token vào hồ sơ.
6. Dùng sdlc security gate ID PHASE LEDGER ACTOR REVISION với PHASE từ 1 đến 7. Lệnh cộng dồn hồ sơ, baseline, quyết định, task và bằng chứng. Gate chuyên môn chỉ xác nhận phần security. Phase 6 thực thi qua bridge còn kiểm tra các pack đã duyệt và observations. Phases 1–3 và 7 cần host gọi gate tương ứng. Dùng sdlc security report ID FILE REVISION để xem 12 phần báo cáo riêng, gồm trạng thái kỹ thuật. Báo cáo offline không xác minh biên nhận người duyệt hoặc tự thực hiện kiểm thử.
7. Sau thay đổi, chạy impact ID và history ID để tìm quyết định cũ lệch basis. Giữ phiên bản trước, ghi change ID, người chịu trách nhiệm, mốc phát hiện, phạm vi, xử lý, khôi phục và review sau sự cố vào hệ thống Maintenance. Mọi ngoại lệ ghi owner, control, reason, expires, compensation, approval, task trong exceptions. Không tự miễn điều kiện bắt buộc. Người duyệt phải đối chiếu tham chiếu approval và phạm vi pháp lý, CLI kiểm tra cấu trúc và thời hạn. Không để nội dung phê duyệt giả lập vào sổ thật.

## Vận hành và giới hạn

Các cơ chế SM-01 đến SM-06 dựa trên profile, selection, rank, assets, registry và giá trị kế thừa. SM-07 đến SM-11 dùng SC-04, SC-02, SC-16 đến SC-21 và danh mục hợp đồng. Ghi phân loại D0 công khai, D1 nội bộ, D2 hạn chế, D3 nhạy cảm, D4 bí mật đặc biệt. Đánh giá quyền riêng tư cần xác định chủ thể, mục đích, căn cứ, bên nhận, rủi ro còn lại và người có thẩm quyền. SM-12 đến SM-16 dùng đối chiếu, bằng chứng, ngoại lệ, phê duyệt quyết định và kiểm tra lại digest. SM-17 đến SM-20 dùng impact, gate, reviewBy và context ID 0–4. Không tự kiểm tra văn bản pháp luật hay ngày hiệu lực nguồn bên ngoài.

Lệnh agent-check FILE đọc actor, revision và checks gồm AG-01 đến AG-12, mỗi mục có allowed boolean và evidence ID. Host phải áp quyền danh tính, danh sách công cụ, phạm vi thư mục, lọc context và bí mật, cô lập nội dung ngoài, xác minh nguồn skill và digest plugin, phê duyệt tác động ngoài, ghi audit, giới hạn ủy quyền và đích dữ liệu. Lệnh chỉ kiểm tra bản khai, không thay thế sandbox hoặc cấp quyền.

## Danh mục

17.0–17.10 bổ sung các nhóm dưới đây. 17.11 gắn contract và đối chiếu các tầng. 17.12 gắn skill, báo cáo và gate. Dùng security context ID 0 để tra chỉ mục trước khi tải hướng dẫn sâu.


### catalog

- sec-01 · [Security Fundamentals](sec-01.md) · SC-01 · 17.0.0
- sec-02 · [Security Requirements](sec-02.md) · SC-01 · 17.0.0
- sec-03 · [Risk Assessment](sec-03.md) · SC-03 · 17.1.0
- sec-04 · [Threat Modeling](sec-04.md) · SC-04 · 17.1.0
- sec-05 · [Identity Management](sec-05.md) · SC-02 · 17.2.0
- sec-06 · [Authentication](sec-06.md) · SC-05 · 17.2.0
- sec-07 · [Multi-Factor Authentication](sec-07.md) · SC-05 · 17.2.0
- sec-08 · [Federation & SSO](sec-08.md) · SC-05 · 17.2.0
- sec-09 · [Authorization Models](sec-09.md) · SC-06 · 17.2.0
- sec-10 · [Permission Management](sec-10.md) · SC-06 · 17.2.0
- sec-11 · [Resource Ownership](sec-11.md) · SC-06 · 17.2.0
- sec-12 · [Privileged Access Management](sec-12.md) · SC-06 · 17.2.0
- sec-13 · [Session Management](sec-13.md) · SC-07 · 17.3.0
- sec-14 · [Token Management](sec-14.md) · SC-08 · 17.3.0
- sec-15 · [Credential Protection](sec-15.md) · SC-09 · 17.3.0
- sec-16 · [Account Recovery & Revocation](sec-16.md) · SC-10 · 17.3.0
- sec-17 · [Input Validation & Output Encoding](sec-17.md) · SC-11 · 17.4.0
- sec-18 · [API Security](sec-18.md) · SC-11 · 17.4.0
- sec-19 · [Abuse Prevention](sec-19.md) · SC-11 · 17.4.0
- sec-20 · [File & Content Security](sec-20.md) · SC-11 · 17.4.0
- sec-21 · [Browser Security](sec-21.md) · SC-12 · 17.4.0
- sec-22 · [Client-Side Data Protection](sec-22.md) · SC-12 · 17.4.0
- sec-23 · [UI & Interaction Security](sec-23.md) · SC-12 · 17.4.0
- sec-24 · [Third-Party Client Security](sec-24.md) · SC-20 · 17.4.0
- sec-25 · [Data Classification & Handling](sec-25.md) · SC-02 · 17.5.0
- sec-26 · [Encryption & Transport Security](sec-26.md) · SC-14 · 17.5.0
- sec-27 · [Key Management](sec-27.md) · SC-14 · 17.5.0
- sec-28 · [Data Masking & Pseudonymization](sec-28.md) · SC-13 · 17.5.0
- sec-29 · [Personal Data Inventory](sec-29.md) · SC-16 · 17.6.0
- sec-30 · [Purpose & Data Minimization](sec-30.md) · SC-17 · 17.6.0
- sec-31 · [Consent & Preference Management](sec-31.md) · SC-18 · 17.6.0
- sec-32 · [Data Subject Rights](sec-32.md) · SC-16 · 17.6.0
- sec-33 · [Data Retention & Deletion](sec-33.md) · SC-19 · 17.7.0
- sec-34 · [Data Residency & Transfer](sec-34.md) · SC-21 · 17.7.0
- sec-35 · [Regulatory Compliance](sec-35.md) · SC-21 · 17.7.0
- sec-36 · [Third-Party Data Processing](sec-36.md) · SC-20 · 17.7.0
- sec-37 · [Infrastructure Security](sec-37.md) · SC-01 · 17.8.0
- sec-38 · [Secrets Management](sec-38.md) · SC-15 · 17.8.0
- sec-39 · [Environment Isolation](sec-39.md) · SC-01 · 17.8.0
- sec-40 · [Secure Configuration](sec-40.md) · SC-01 · 17.8.0
- sec-41 · [Secure Coding Standards](sec-41.md) · SC-22 · 17.9.0
- sec-42 · [Dependency Security](sec-42.md) · SC-22 · 17.9.0
- sec-43 · [Build & Supply Chain Security](sec-43.md) · SC-22 · 17.9.0
- sec-44 · [Security Testing & Verification](sec-44.md) · SC-22 · 17.9.0
- sec-45 · [Security Logging & Audit](sec-45.md) · SC-23 · 17.10.0
- sec-46 · [Security Monitoring & Detection](sec-46.md) · SC-23 · 17.10.0
- sec-47 · [Incident Response](sec-47.md) · SC-24 · 17.10.0
- sec-48 · [Security Maintenance & Continuous Review](sec-48.md) · SC-24 · 17.10.0

### cross

- CP-01 · authentication · EXACT
- CP-02 · permissions · SUBSET
- CP-03 · idleSeconds · AT_MOST
- CP-04 · tokenStorage · EXACT
- CP-05 · credentialLogging · PROHIBITED
- CP-06 · validation · EXACT
- CP-07 · responseFields · SUBSET
- CP-08 · classification · EXACT
- CP-09 · protection · REQUIRED
- CP-10 · secretLogging · PROHIBITED
- CP-11 · retentionSeconds · AT_MOST
- CP-12 · deletion · REQUIRED
- CP-13 · consent · REQUIRED
- CP-14 · sharedFields · SUBSET
- CP-15 · environment · EXACT
- CP-16 · verification · EVIDENCE_REQUIRED

### gates

- G-01 · Hồ sơ, tài sản, nguồn, câu hỏi
- G-02 · Yêu cầu và baseline
- G-03 · Hợp đồng, quyết định và các tầng
- G-04 · Task và test
- G-05 · Bằng chứng theo revision
- G-06 · Phát hành, quan sát và phê duyệt
- G-07 · Thay đổi và rủi ro còn lại

### reports

- SR-01 · Assessment
- SR-02 · Risk
- SR-03 · Threat model
- SR-04 · Requirements
- SR-05 · Access
- SR-06 · Protection
- SR-07 · Privacy
- SR-08 · Compliance
- SR-09 · Verification
- SR-10 · Cross-pack
- SR-11 · Release readiness
- SR-12 · Incident and remediation

### mechanisms

- SM-01 · Profile
- SM-02 · Applicability
- SM-03 · Risk classification
- SM-04 · Assets
- SM-05 · Controls
- SM-06 · Inheritance
- SM-07 · Threat model
- SM-08 · Classification
- SM-09 · Privacy impact
- SM-10 · Compliance
- SM-11 · Contracts
- SM-12 · Cross-pack
- SM-13 · Evidence
- SM-14 · Exceptions
- SM-15 · Risk acceptance
- SM-16 · Drift
- SM-17 · Impact
- SM-18 · Gates
- SM-19 · Freshness
- SM-20 · Budget

### agent

- AG-01 · Agent identity
- AG-02 · Tool allowlist
- AG-03 · Workspace scope
- AG-04 · Context filtering
- AG-05 · Secret redaction
- AG-06 · Untrusted content isolation
- AG-07 · Trusted skills
- AG-08 · Plugin integrity
- AG-09 · External approval
- AG-10 · Audit
- AG-11 · Delegation limits
- AG-12 · Egress limits
