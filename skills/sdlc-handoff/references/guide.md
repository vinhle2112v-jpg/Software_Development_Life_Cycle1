# 02 · Nhận Research và quyết định cuối Phase 1

## Điểm nối với sdlc-research v10.3.0 (đọc được hồ sơ v1 đến v3)

Chuyển sang bước Research bản tóm tắt Discovery, scope_id, baseline_spec, phần thay đổi, quyết định phụ thuộc và câu chưa có căn cứ. Đọc kết quả hiện có tại đường dẫn do dự án cung cấp hoặc `.spec/research/<scope-id>/record.yaml`. Chỉ lưu đường dẫn, phiên bản và ID liên quan trong hồ sơ Phase 1.

| Trường đầu vào | Cách dùng |
|---|---|
| scope_id, baseline_spec, context.changed | Kiểm tra đúng đối tượng và xem điều gì đã đổi |
| readiness.status, readiness.blockers | Đọc READY, BLOCKED hoặc DRAFT. Kiểm tra cả các câu hỏi bên dưới |
| questions[].priority, status, evidence_ids, decision_ids | P0/P1 chưa giải quyết, căn cứ hết hạn hoặc mâu thuẫn → mở lại câu liên quan |
| evidence, decisions, assumptions | Phân biệt kết quả kiểm chứng, lựa chọn có xác nhận và giả định |
| readiness.deferred, trace, history | Kế thừa việc hoãn và liên kết thay đổi, giữ phiên bản cũ |

Nếu thiếu hồ sơ, không tự ghi READY. Việc nhỏ có đủ bằng chứng nội bộ có thể dùng bản ghi ngắn với trạng thái LOCAL_EVIDENCE kèm đường dẫn và lý do, chỉ khi dự án cho phép. Khi hồ sơ bắt buộc bị thiếu, sai phạm vi hoặc BLOCKED, giữ điểm chặn và phát yêu cầu bổ sung đúng phần thiếu. Không sử dụng LOCAL_EVIDENCE để vượt qua một điểm chặn đang mở.

Mẫu chuyển lại — “RQ-12 · Cần xác định thời hạn lưu lịch sử chi tiêu áp dụng cho bên vận hành để chọn quy tắc xóa. Thiếu căn cứ về phạm vi áp dụng. Đủ khi có nguồn phù hợp, ngày hiệu lực và kết luận đã xác minh. Liên quan F-04, R-03.”

## Chọn kết quả

Đầu tiên kiểm tra đủ thông tin xác định mục tiêu và người hưởng lợi. Nếu chưa, đặt trạng thái tiến trình WAITING_INPUT, chưa đưa khuyến nghị. Sau đó xét từ trên xuống, dừng ở dòng đầu áp dụng. Mọi kết luận đều chỉ có hiệu lực cho phạm vi và phiên bản đang xét.

| Điều kiện | Khuyến nghị | Hành động |
|---|---|---|
| Căn cứ đã xác minh loại toàn bộ phương án thỏa mục tiêu bắt buộc | NO_GO | Ghi giới hạn, căn cứ và điều kiện mở lại |
| Phạm vi hiện tại vi phạm giới hạn đã biết hoặc có rủi ro chặn có thể loại bỏ bằng phương án nhỏ hơn | REDUCE_SCOPE | Trình thay đổi, giữ bản cũ, quay lại Discovery khi người dùng chọn |
| Thiếu căn cứ có thể đổi quyết định, Research bị chặn hoặc chưa rõ biện pháp xử lý rủi ro lớn | NEED_RESEARCH | Chỉ mở lại câu liên quan, nêu chủ thể và tiêu chí đủ |
| Còn điều kiện có thể để sau, có chủ trách nhiệm, hạn, cách kiểm và phương án khi trượt | GO_WITH_CONDITIONS | Trình cả điều kiện cùng phạm vi. Chuyển theo dõi sang Phase 2 |
| Mục tiêu khả thi, còn lại là rủi ro đã xử lý hoặc được chấp nhận hợp lệ | GO | Trình phạm vi để chuyển Phase 2 |

Nếu thiếu lựa chọn của chủ sản phẩm, dùng WAITING_INPUT thay vì tìm trên web. Nếu một khuyến nghị đi tiếp còn thiếu chủ trách nhiệm, hạn hoặc tiêu chí, bổ sung thông tin trước khi bàn giao. Thiếu chứng cứ chưa đủ để kết luận NO_GO. Nếu đã có căn cứ dừng hoặc thu hẹp thì có thể dừng sớm và ghi lại cả các điểm chưa biết.

## Quyền quyết định và vòng đời

- Khuyến nghị GO hoặc GO_WITH_CONDITIONS → AWAITING_DECISION. Chỉ chuyển HANDOFF_READY khi người có quyền xác nhận đúng phiên bản phạm vi và điều kiện, căn cứ còn hiệu lực, không có điểm chặn. Ghi xác nhận trước đó nếu đã bao phủ chính xác nội dung này.
- NEED_RESEARCH → BLOCKED. REDUCE_SCOPE → REVISION_REQUESTED. NO_GO → STOP_RECOMMENDED. Lưu quyết định thực tế riêng, cùng lý do nếu khác khuyến nghị. Nếu người dùng muốn đi tiếp khi còn điểm chặn, nêu rõ điểm chưa giải quyết và phương án khả thi.
- Bàn giao cho Phase 2 bản tóm tắt Discovery, ID nguồn, giới hạn, lựa chọn, rủi ro, tiêu chí dự kiến và câu hỏi chi tiết. HANDOFF_READY chỉ cho phép bắt đầu phân tích yêu cầu. Quyền duyệt spec thuộc bước sau.
- Đổi mục tiêu, phiên bản, bằng chứng hoặc ràng buộc → tạo bản ghi thay đổi, đánh dấu xác nhận bị ảnh hưởng cần xem lại, chỉ chạy lại các bước phụ thuộc. Nếu điều kiện đến hạn chưa đạt, dừng tại mốc tương ứng. Không tự động áp dụng lựa chọn thay thế chưa được duyệt.
