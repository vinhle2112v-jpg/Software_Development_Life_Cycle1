# Quy trình thiết kế và bàn giao

Các lệnh dưới đây chạy từ thư mục skills/sdlc-design bằng Python 3.10+ với thư viện chuẩn. D là thư mục .spec/design/<scope-id>/<version> và S là thư mục .spec/definition/<scope-id>/<version> chứa baseline/. Thay D, S bằng đường dẫn thật. Đọc contract.yaml của từng bước ngay khi dùng. Không ghi vào baseline.

## Khởi tạo và lựa chọn

1. Chạy python3 scripts/spec_gate.py verify S. Lấy mã sau VERIFIED làm spec_digest. Đọc dossier.json và spec.md trong S/baseline. Kiểm tra ID, quyết định còn hiệu lực, owner, điều kiện đến hạn và trạng thái chuyển tiếp. Khi cần đổi hành vi, chuyển sdlc-definition. Với phạm vi mới, chuyển sdlc-inception.
2. Sao chép templates/output.json thành D/design.json và templates/registry.json thành D/registry.json. Ghi scope_id, version thiết kế, spec_digest, approvers theo quyền thật, tóm tắt, decisions, conditions và omitted. Với điều kiện đóng cần id, status=closed, evidence. Điều kiện còn mở cần id, status=open, due_phase từ 4 đến 7, owner, due, pass_if, fallback. Không dời hạn để né kiểm tra.
3. Đọc system-analysis trước. Ưu tiên tái sử dụng. Nếu tính năng nhỏ và không đổi kiến trúc, chọn nhánh tác động, test, review và duyệt. Có giao diện thì UX trước UI. Có lưu trữ thì data-design. Đổi hợp đồng thì api-design. Với tính toán hoặc chuyển trạng thái phức tạp thì logic-design. Có bên thứ ba thì integration-design. Dùng component-design cho biên module. Đánh giá security và reliability từ đầu khi có tiền, quyền, lỗi phục hồi. Thêm infrastructure khi đổi tải, chi phí hoặc môi trường. Với phạm vi lớn, chọn technology-selection, architecture và ghi ADR cho quyết định quan trọng. Mỗi nhánh bỏ qua phải có omitted[tên skill đầy đủ] và lý do.
4. Chạy test-design sau khi đối chiếu luồng. Từng cases[] cần id, method, given, when, expected và acceptance_ids. Các AC phải có cả trong refs của test plan. Rà đủ yêu cầu must, mọi rule, NFR must, rủi ro HIGH/CRITICAL qua refs trực tiếp của artifact thiết kế. Truy vết rõ ràng không thay thế đánh giá ý nghĩa.

## Registry và Impact Analysis

Mỗi artifact có id bền vững, type trùng output trong contract của owner_skill, version, path riêng trong artifacts/, status=draft/ready/approved và freshness. refs là ID trong dossier đã duyệt. depends_on là ID tài liệu bắt buộc, checks là liên hệ mềm cần kiểm tra trực tiếp khi tài liệu kia đổi. decision_ids dẫn tới design.json. Chỉ dùng đường dẫn tương đối. JSON nội dung phải là object đã điền. Ngoài JSON có thể lưu Markdown, OpenAPI hoặc hình trong artifacts/ và đăng ký từng tệp. Đăng ký đầy đủ tài liệu có hiệu lực, seal chỉ sao chép nội dung đã đăng ký.

- python3 scripts/design.py registry D kiểm tra đồ thị ID, in chủ sở hữu và bên tiêu thụ trực tiếp. Lệnh này chỉ xét cấu trúc registry. Lệnh check đọc cả tài liệu.
- python3 scripts/design.py impact D FR-01 BRL-01 xem trước tác động.
- python3 scripts/design.py impact D FR-01 --apply CH-02 --actor PO --reason "Đổi quyền sửa" ghi trạng thái và lịch sử trên nháp. Dùng lại ID với cùng dữ liệu để thử lại. Trên bản đã duyệt, tạo thư mục phiên bản mới, sao chép tài liệu và registry, bỏ biên nhận cũ, cập nhật version rồi mới đánh dấu.
- Trực tiếp đổi → STALE. Phụ thuộc cứng nhiều tầng → REVIEW_REQUIRED. Liên hệ mềm → CHECK_IMPACT. Mục độc lập giữ nguyên. ID không ánh xạ cần kiểm tra thủ công và bổ sung liên kết. Nếu xóa ID, phân tích trước khi gỡ liên kết. Công cụ không tự đọc Git để đoán thay đổi.
- Khi xử lý xong, tăng version tài liệu thay đổi, ghi history gồm id, actor, at, reason, before, after, evidence_ref, rồi đặt CURRENT. Đổi source spec cần xác minh lại digest của toàn bộ bản mới. Khi nhiều tác nhân sửa, dùng một người ghi và kiểm soát phiên bản. Không tự xóa lock đang được sử dụng.

## Technical Decision Authority

Liệt kê mọi quyết định quan trọng trong decisions[] với id, choice, rationale, tags, status. Gọi python3 scripts/design.py authority reuse new_dependency để biết mức xử lý. Đọc authority.json trong thư mục skill. Thứ tự ưu tiên phase_1, phase_2, approval, agent. Tag không biết đi qua approval. Mỗi quyết định cần được gắn với artifact liên quan.

- agent chỉ cho phép lựa chọn nội bộ phù hợp quy ước. Ghi status=accepted sau khi có căn cứ.
- approval đòi hỏi by, at có múi giờ, confirmation_ref và người có quyền trong approvers. Hỏi rõ lựa chọn và hệ quả. Quyết định kiến trúc có ADR kèm phương án thay thế và tín hiệu cần xem lại.
- phase_1 hoặc phase_2 phải giải quyết ở giai đoạn sở hữu trước. Liên kết kết quả đã duyệt qua refs, giữ đề xuất cũ trong lịch sử. Quyền của tổ chức có thể chặt hơn, cần review thủ công nếu policy cục bộ khác.
- Công cụ phân loại theo tag đã khai báo. Reviewer xác minh tag, danh tính, thẩm quyền, tính đúng, bằng chứng, tài liệu bên ngoài và mọi thay đổi bị bỏ sót.

## Review và duyệt

1. python3 scripts/design.py check D S → digest. Skill design-review chỉ đọc nội dung. Khi đã review thật, ghi D/review.json từ template với status PASS, digest, reviewer, at và findings. Mỗi finding có id, severity, status, owner, evidence, impact, verification. Kiểm tra cú pháp OpenAPI và sơ đồ bằng công cụ dự án nếu có.
2. python3 scripts/design.py review D S → review_digest. Nêu các điều kiện và chờ xác nhận đúng phiên bản.
3. Chỉ khi đã được xác nhận, điền D/approval.json từ template với status approved, by, at, confirmation_ref, scope_id, version, spec_digest, digest và review_digest. Chạy python3 scripts/design.py seal D S. Lưu snapshot gồm tài liệu, registry, quyết định, policy và bằng chứng duyệt.
4. python3 scripts/design.py verify D S đọc lại snapshot và đối chiếu nguồn. Bàn giao checksum, đường dẫn, quyết định và điều kiện còn theo dõi. Nếu nguồn hoặc policy đổi, giữ bản cũ và đối chiếu lại. Dùng gói tương ứng khi kiểm chứng lịch sử. Checksum hỗ trợ phát hiện sai lệch, quyền ghi và xác thực biên nhận do môi trường quản lý.
