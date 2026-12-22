# Tra cứu theo thao tác

| Module | Hook | Thao tác và trường bắt buộc theo thứ tự | Quy tắc |
|---|---|---|---|
| [GOV-01 Project Constitution](modules/GOV-01.json) | on_request | **constitution** rule, rationale | Chốt nguyên tắc bắt buộc và lý do. Khi sửa phải đối chiếu mọi baseline phụ thuộc và xin duyệt lại. |
| [GOV-02 Project Profile](modules/GOV-02.json) | before_route | **profile** tier, domain, data_class | Phân loại lĩnh vực và dữ liệu. Tăng mức kiểm soát cho tính năng rủi ro cao, ghi nhận khi phạm vi thị trường đổi. |
| [GOV-03 Policy Management](modules/GOV-03.json) | before_skill | **policy** rule, owner | Hợp nhất ràng buộc tổ chức, dự án và môi trường. Chặn nếu quy định mâu thuẫn hoặc chưa rõ hiệu lực. |
| [GOV-04 Authority & Permission](modules/GOV-04.json) | before_tool, before_read, before_write | **authorize** skill, action | Đối chiếu danh tính, hành động, phạm vi và giới hạn host ngay trước thao tác. Quyền đọc không cấp quyền sửa. |
| [GOV-05 Approval Management](modules/GOV-05.json) | on_approval | **approve** target, receipt, expires<br>**revoke** target, reason | Kiểm tra biên nhận người duyệt trên đúng bản. Thu hồi khi nội dung hoặc điều kiện duyệt thay đổi. |
| [MEM-01 Context Management](modules/MEM-01.json) | before_skill | **context** target, level, summary | Lấy tóm tắt từ L0 đến L7 theo nhu cầu và ngân sách. Mở nguồn nếu tóm tắt thiếu căn cứ. |
| [MEM-02 Knowledge Management](modules/MEM-02.json) | before_skill | **knowledge** source, finding, expires | Ghi kết luận đã xác minh cùng nguồn và hạn rà soát. Hết hạn thì chuyển research trước khi sử dụng lại. |
| [MEM-03 Project Memory](modules/MEM-03.json) | on_complete | **memory** target, summary, next_step | Tóm tắt công việc còn lại theo scope. Nếu mâu thuẫn hãy đối chiếu sổ phase và bỏ bản nhớ cũ. |
| [MEM-04 Decision Management](modules/MEM-04.json) | on_change | **decision** alternatives, selected, rationale, source | So sánh lựa chọn và lý do theo cùng tiêu chí. Tạo bản kế tiếp khi căn cứ đổi, lưu quyết định trước. |
| [MEM-05 Assumption & Uncertainty](modules/MEM-05.json) | before_route | **assumption** statement, status, resolution | Ghi nhận giả định chưa rõ. Hỏi chủ nghiệp vụ hoặc nghiên cứu và lập bản RESOLVED có nguồn trước khi qua gate. |
| [ART-01 Artifact Management](modules/ART-01.json) | after_skill | **artifact** skill, output, revision, digest, source | Đăng ký đầu ra được khai báo theo skill, phiên bản và mã băm. Đối soát tệp nguồn khi đọc. |
| [ART-02 Version Management](modules/ART-02.json) | before_write | **revision** target, revision, digest, source, reason | Chỉ thêm bản kế tiếp. Đối chiếu nội dung và lý do, giữ nguyên liên kết tới bản trước. |
| [ART-03 Baseline Management](modules/ART-03.json) | on_gate | **baseline** target, approval, seal | Đối chiếu seal từ phase và phê duyệt đúng bản. Dùng con trỏ tới snapshot bất biến, giữ bản cũ để truy vết. |
| [ART-04 Change Management](modules/ART-04.json) | on_change | **change** target, reason, owner | Mở yêu cầu dựa trên bản đang áp dụng. Giao Phase 7 phân loại và đóng sau xác minh. |
| [ART-05 Impact Analysis](modules/ART-05.json) | on_change | **impact** target, dimension, verdict, source | Duyệt liên kết hai chiều. Thiếu chứng cứ giữ UNKNOWN, chỉ kết luận NO_IMPACT khi có nguồn. |
| [ART-06 Traceability](modules/ART-06.json) | after_skill | **link** target, other, relation | Nối hai bản cụ thể theo chiều nguồn tới kết quả. Rà lại liên kết khi một đầu đổi phiên bản. |
| [ART-07 Dependency Management](modules/ART-07.json) | before_skill | **depends** target, other | Đặt target phụ thuộc other. Từ chối vòng và kiểm tra trạng thái điều kiện tiên quyết trước khi thực thi. |
| [QUA-01 Quality Gates](modules/QUA-01.json) | on_gate | **gate** target, evidence | Yêu cầu bằng chứng phù hợp và giải quyết điểm chặn trong scope. Đánh giá lại khi revision đổi. |
| [QUA-02 Risk Management](modules/QUA-02.json) | before_route | **risk** severity, mitigation, owner, status, risk_id | Giao người chịu trách nhiệm và biện pháp xử lý. Chặn rủi ro cao còn mở, xác minh phần còn lại. |
| [QUA-03 Security & Compliance](modules/QUA-03.json) | before_tool | **security** control, source, status | Kiểm tra phân loại dữ liệu, căn cứ pháp lý và quyền gửi ra ngoài. Loại bí mật trước khi ghi. |
| [QUA-04 Evidence Management](modules/QUA-04.json) | after_tool | **evidence** target, check, result, source, digest | Gắn kết quả với chính xác bản kiểm tra và digest báo cáo. Thu lại bằng chứng sau thay đổi. |
| [QUA-05 Exception & Waiver](modules/QUA-05.json) | on_approval | **waiver** target, check, reason, receipt, expires, follow_up | Chỉ miễn tiêu chí được liệt kê với hạn, phê duyệt và công việc bù đắp. Hết hạn phải đánh giá lại. |
| [RUN-01 Workflow Orchestration](modules/RUN-01.json) | before_route | **workflow** skill, goal, reason | Chọn điểm vào và giải thích lý do, dừng đúng mục tiêu. Dùng reference_modes trong contract cho bước tiếp. |
| [RUN-02 State Management](modules/RUN-02.json) | after_skill, on_failure, on_complete | **state** target, status | Chuyển trạng thái run theo thứ tự hợp lệ. Giữ trạng thái task và release ở sổ phase. |
| [RUN-03 Checkpoint & Recovery](modules/RUN-03.json) | on_pause, on_resume | **checkpoint** target, digest, next_step, external<br>**resume** target, digest, receipt | So lại revision và quyền trước khi tiếp tục. Đối soát tác động ngoài chưa rõ trước khi thử lại. |
| [RUN-04 Token & Budget](modules/RUN-04.json) | after_tool | **usage** tokens, cost, calls, basis | Cộng dồn token, chi phí và lượt gọi trong scope và dự án. Phân biệt ước tính với đo thực tế. |
| [RUN-05 Concurrency & Conflict](modules/RUN-05.json) | before_write | **lock** resource<br>**unlock** target | Khóa tài nguyên theo dự án. Kiểm tra phiên bản trước ghi và chỉ giải phóng sau khi đối soát. |
| [OBS-01 Audit Trail](modules/OBS-01.json) | on_request, after_tool, on_failure | **audit** action, outcome, source | Ghi hành động, tác nhân, kết quả và tham chiếu đã lọc. Đính chính bằng sự kiện mới. |
| [OBS-02 Observability & Metrics](modules/OBS-02.json) | on_complete | **metric** measure, value, unit | Đo theo scope và đơn vị. Phân biệt thiếu dữ liệu với giá trị bằng không. |
| [OBS-03 Continuous Improvement](modules/OBS-03.json) | on_complete | **improvement** target, cause, proposal, owner | Đề xuất cải tiến từ kết quả đo, xin duyệt thay đổi và đo lại trước khi áp dụng rộng. |
