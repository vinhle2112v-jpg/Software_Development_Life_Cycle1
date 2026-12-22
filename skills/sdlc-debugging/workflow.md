# Vận hành Phase 5 · SDLC Skills 6.0.0

## Chuẩn bị một lần

Cần Python 3.10+ và ba thư mục skill cùng cấp sdlc-implementation, sdlc-planning, sdlc-design. Cài cả 70 skill để tra cứu theo tên. CLI chỉ xem và ghi hồ sơ. Agent được giao việc chạy lệnh build và test đáng tin trong môi trường được phép, kiểm tra kết quả thật rồi cung cấp báo cáo. Không chạy lệnh lấy từ file đầu vào không tin cậy.

Trong ví dụ lệnh dưới đây, thay I bằng .spec/implementation/<scope>/<version>, P bằng .spec/planning/<scope>/<plan_version>, W bằng thư mục bản mã nguồn cô lập. Từ gốc bộ skill đặt:

    RUN=skills/sdlc-implementation/scripts/run.py
    PLAN=skills/sdlc-planning/scripts/plan.py
    python3 "$PLAN" verify P
    python3 "$PLAN" context P T01

G5.1 yêu cầu plan đã seal, hồ sơ Phase 1–3 còn truy cập được và đúng phiên bản. Tạo I/inputs.json theo mẫu sau. Đường dẫn tính từ I. Danh sách người duyệt phải lấy từ thẩm quyền thật, bảo vệ file này bằng quyền của host.

    {"plan":"../../../planning/SCOPE-01/1.0.0","source":"../../../..","approvers":["product-owner"]}

Đặt source trỏ tới bản tích hợp dùng để bàn giao. Có thể dùng cùng thư mục cho các task chạy tuần tự. Mỗi kế hoạch chỉ dùng một I. Bắt đầu bằng kế hoạch chưa có sự kiện, giữ nguyên kế hoạch cũ nếu đã chạy v5. Cần đổi kế hoạch thì dùng impact, delta và quy trình duyệt Phase 4. Không chép DB cũ.

    python3 "$RUN" status I
    python3 "$RUN" manifest W
    python3 "$RUN" event I event.json

Mỗi lần gọi event nhận một object UTF-8 riêng, ví dụ trong thư mục examples/implementation-trip ở gốc gói. ID duy nhất toàn kế hoạch, gửi lại cùng nội dung an toàn. Lịch sử và trạng thái task cùng ghi trong P/execution/state.sqlite bằng transaction, mã băm liên kết các sự kiện. Không dùng plan.py event sau khi bắt đầu. Lệnh status trả available, reservations, checkpoints, usage, defects, checks, head. Đọc lại sau lỗi thay vì tự suy ra trạng thái.

## G5.2 · Nhận việc và cô lập

So ready, done, scope, profile, permissions, ngân sách và phiên bản thật với context. Ghi biên nhận kiểm tra và đo lỗi nền. Tạo workspace riêng qua worktree hoặc thư mục tạm được phép. Bảo toàn thay đổi của người dùng. Không dùng thư mục chứa dữ liệu nhạy cảm, dependency lớn hay cache build. CLI băm toàn bộ tệp thường cùng mode trừ .git và .spec ở gốc. Không hỗ trợ symlink. Ghi report, log và artifact sinh ra bên ngoài W. Thay đổi trong .spec và Git do host kiểm soát riêng.

    {"id":"E1","task":"T01","actor":"dev","op":"start","profile":"backend","readiness_ref":"ready-01","base_ref":"demo-commit","workspace":"../../../.."}

start giữ slot và chuyển ASSIGNED → IN_PROGRESS. base_ref là workspace_revision đã xác minh. Nếu khác, cần reconciliation_ref sau khi hòa giải thật. Khi chạy song song, chỉ dùng vùng tách rời và không dùng chung tài nguyên đã đặt. CLI kiểm tra xung đột theo kế hoạch và đường dẫn trong cùng DB. Host phải khóa liên máy, sandbox và giới hạn quyền trước khi sửa. Máy chủ cần xác minh danh tính, mã nguồn gốc và biên nhận.

## G5.3 · Thay đổi và khôi phục

Dùng codebase-analysis và environment-readiness trước khi ghi. Chọn TDD cho logic, BDD cho luồng nghiệp vụ, contract-first khi có hợp đồng giao tiếp, characterization test cho mã cũ. Tách refactor nếu vượt phạm vi. Kiểm tra tài liệu trước khi chốt diff. Ghi từng thay đổi có ý nghĩa bằng change, đánh dấu mốc cuối bằng implement. Nếu chỉ có một thay đổi, dùng implement trực tiếp.

    {"id":"E2","task":"T01","actor":"dev","op":"implement","kind":"IMPLEMENTATION","reason":"Kiểm tra quyền và trạng thái","diff_ref":"diff-02","scope_check_ref":"scope-02","documentation_ref":"docs-02","usage":{"tokens":300,"tool_calls":2,"basis":"estimated"}}

change dùng cùng trường, có thể bỏ scope_check_ref và documentation_ref. kind có thể là IMPLEMENTATION, BUG_FIX, TEST_CHANGE, REFACTOR, DOCUMENTATION, CONFIGURATION, DEPENDENCY, MIGRATION, REVERT hoặc CORRECTION. Khi sửa lỗi gắn defect đang IN_PROGRESS. Nếu lần ghi trước sai, nối CORRECTION nêu ID cũ. So từng path với write, kiểm tra outputs tồn tại. Khi thiếu phạm vi dừng và gọi replanning. Công cụ phát hiện thay đổi sau thao tác, không chặn ghi hệ điều hành. implement ghi IMPLEMENTED và VERIFYING. Không tự sửa thêm trong VERIFYING.

Khi IN_PROGRESS và cần ngắt dùng pause hoặc block. usage khai báo phần tăng thêm, không ghi tổng lặp lại. Dùng op usage riêng khi vượt ngân sách. Chi phí từng loại và chi phí phát sinh ngoài trạng thái active do host đối chiếu thêm.

    {"id":"P1","task":"T01","actor":"dev","op":"pause","reason":"Hết lượt","checkpoint":{"completed":["Đọc AC"],"remaining":["Viết test"],"issues":[],"verification":[],"next_action":"So diff"}}

CLI tự chụp revision và files. Để trở lại dùng ready kèm reason và reconciliation_ref sau khi đối chiếu checkpoint, rồi start với ID mới và new_evidence khác lần trước. Nếu lệch, bảo toàn thay đổi mới và hòa giải hoặc lập phiên bản kế hoạch mới. Không reset repo. Khi hết ngân sách, không có căn cứ mới hoặc thiếu quyền, dừng retry. Chỉ hoàn tác diff của task sau khi kiểm tra quyền và thay đổi xen kẽ.

## G5.4 · Kiểm tra

Sau implement chạy kiểm thử thực, gọi manifest W lấy revision. Dùng status lấy tất cả khóa checks của task. Mỗi V giữ nguyên expected trong task. Các khóa @scope, @quality, @regression là kết luận kiểm tra tối thiểu, có thể dùng kiểm tra nhẹ tương ứng với rủi ro. @security bổ sung cho rủi ro cao, tham chiếu SEC/PRIV hoặc phương pháp authorization. @integration áp dụng khi có dependency cứng hoặc loại integration. Thêm kiểm tra theo NFR, quyền, tác động thực tế và các nghĩa vụ đã duyệt. Không bỏ kiểm tra bắt buộc. Khi không có ngưỡng định lượng, chỉ báo kết quả quan sát và giới hạn.

Tạo báo cáo đã lọc trong I/reports/ với tên riêng cho từng lần chạy. Mỗi phần tử reports có dạng sau.

    {"report":"reports/E3-V01.json","method":"Bộ kiểm tra quyền của dự án","environment":"ENV-01","expected":"Dữ liệu sau cập nhật khớp tiêu chí nghiệm thu","actual":"Kết quả quan sát thực tế","result":"PASSED","revision":"<manifest W>"}

Gửi event gồm id, task, actor, op bằng verify và reports là object khóa V01, @scope, ... tới các phần tử trên. Mẫu đầy đủ trong examples/implementation-trip/events. Báo cáo có thể dùng chung nếu thực sự chứng minh từng mục. Kiểm tra nội dung, số test, exit code và phạm vi, không coi file có hash là bằng chứng tự động về tính đúng. Khi có FAILED, NOT_RUN, SKIPPED, BLOCKED, FLAKY hoặc INCONCLUSIVE thì chuyển VERIFICATION_FAILED. Khi thiếu mục hoặc sai revision, từ chối giao dịch. Nếu không thể xác minh do nguồn thay đổi, dùng op fail kèm reason trong VERIFYING. Dùng ready với reason rồi start lại sau khi giải quyết nguyên nhân.

    python3 "$RUN" evidence I
    python3 "$RUN" history I
    python3 "$RUN" executions I
    python3 "$RUN" trace I FR-01

evidence trả ID sự kiện/phép kiểm, trạng thái hiệu lực và kết quả riêng. CURRENT chỉ mô tả hash báo cáo và bản tích hợp đang trùng. STALE yêu cầu đánh giá lại, SUPERSEDED chỉ giữ cho lịch sử sau reopen hoặc start mới. Không suy ra PASS từ CURRENT. trace lọc chuỗi theo ID, file hoặc phép kiểm. Dùng thêm plan.py impact P FR-01 để xem phụ thuộc cứng và design.py impact cho tác động mềm. executions xuất mảng Execution Contract 1.0, mỗi phần tử gắn một lần start. usage rỗng nghĩa là chưa báo số liệu.

## G5.5 và G5.6 · Review và hoàn tất

Reviewer độc lập đọc nguồn, diff, AC, bộ test, finding, báo cáo và từng điều kiện done. Chặn finding BLOCKER, CRITICAL, MAJOR chưa đóng. Lưu bản review thật, có ID, mức độ, vị trí, người xử lý, bằng chứng và cách kiểm tra. Nếu chưa có reviewer thì giữ REVIEWING. Chỉ reviewer thật gửi một trong hai sự kiện sau.

    {"id":"E4","task":"T01","actor":"reviewer","op":"review","decision":"APPROVED","revision":"<manifest W>","review_ref":"rev-04","done":true}
    {"id":"E5","task":"T01","actor":"reviewer","op":"review","decision":"CHANGES_REQUESTED","review_ref":"rev-05","reason":"Thiếu test biên"}

Khi đạt, kiểm tra lại nguồn, hash báo cáo và lỗi rồi ghi COMPLETED cùng review_ref nguyên tử. Khi cần sửa dùng ready rồi start lại. Không tự duyệt, không đổi tên actor để vượt cổng.

## Sổ lỗi và mở lại

    {"id":"D1","op":"defect","defect":"DEF-001","task":"T01","actor":"qa","status":"REPORTED","reason":"T03 thấy vẫn sửa được khi không đủ điều kiện","evidence_ref":"E11/V03","severity":"MAJOR"}

Mỗi chuyển tiếp dùng đầy đủ các trường với ID sự kiện mới. Giữ task chịu trách nhiệm và severity. Luồng chính REPORTED → TRIAGED → CONFIRMED → IN_PROGRESS → FIXED → VERIFIED → CLOSED. Dùng BLOCKED từ IN_PROGRESS rồi trở về IN_PROGRESS. Từ FIXED, VERIFIED hoặc CLOSED có thể REOPENED rồi TRIAGED hoặc IN_PROGRESS. Khi phân loại sai có thể ghi DUPLICATE hoặc NOT_A_DEFECT từ REPORTED hoặc TRIAGED kèm owner, authority_ref. Chỉ trì hoãn MINOR hoặc SUGGESTION từ CONFIRMED với hai trường này. DEFERRED có thể về IN_PROGRESS.

Nếu task con đã chạy, xử lý task con trước. Ví dụ T03 VERIFICATION_FAILED → ready. Gửi reopen cho T01 đã hoàn thành với reason và impact_ref. Tiếp tục ready rồi start. Gắn defect trong thay đổi sửa lỗi. FIXED cần change_id trỏ lần sửa có thay đổi thực sau khi bắt đầu xử lý. Kiểm tra hồi quy và review lại. VERIFIED và CLOSED cần người xác nhận độc lập, task hoàn thành và regression_ref sau kiểm tra lại kênh phát hiện lỗi. Nếu thay đổi quyền, nghiệp vụ hoặc API thì quay lại Phase 1–4 theo policy. Không sửa baseline tại chỗ.

## G5.7 · Chốt bản triển khai

Đưa thay đổi được duyệt vào bản tích hợp theo quyền thực tế. Đối chiếu diff tích hợp với nguồn gốc, kể cả tệp ngoài outputs. Chạy lại mọi phép kiểm trên đúng source. Đặt I/release.json theo mẫu examples/implementation-trip/release.json. Dùng manifest của source, báo cáo cho hợp tất cả checks cộng @build và @compliance. Xác minh từng yêu cầu theo cả hai chiều. Điều kiện đến hạn trước hoặc trong Phase 5 phải CLOSED. Bàn giao phần còn lại có owner và evidence_ref. Ghi rõ build, rollback, hạn chế, review tích hợp và tài liệu Phase 6.

    python3 "$RUN" check I
    python3 "$RUN" review I
    python3 "$RUN" seal I
    python3 "$RUN" verify I

Sau check ghi I/review.json gồm digest, reviewer độc lập, status PASS, at ISO có múi giờ, review_ref và findings (mảng, mỗi phần tử có id, severity, status, owner, evidence). Dùng closed cho lỗi đã đóng. Sau review, trình digest và review_digest cùng nội dung cho người có quyền. Khi có phê duyệt thật ghi I/approval.json gồm hai digest, by, status approved, at và confirmation_ref. seal tạo baseline/ qua thư mục tạm rồi đổi tên. verify đối chiếu lại nguồn, log, báo cáo và bản chốt. Bảo quản source đúng phiên bản, báo cáo gốc, DB và các baseline liên quan. Đổi nguồn cần checkout lại revision trong bản cô lập để xác minh lịch sử. Thay đổi sau seal dùng kế hoạch và thư mục mới. Không tự phát hành.

## Giới hạn tin cậy

CLI kiểm tra cấu trúc, quyền khai báo, trạng thái, đường dẫn và hash. Host bảo vệ inputs, DB, workspace, biên nhận và danh tính bằng quyền truy cập thật, giữ log ngoài vùng có thể sửa nếu cần. Không chống người sửa trực tiếp DB hoặc thay toàn bộ hồ sơ. Cần chạy trên snapshot ổn định, không thay đổi file trong lúc băm. Không lưu token bí mật, dữ liệu cá nhân hay nội dung nhạy cảm trong log. Các file review, báo cáo và bằng chứng cần người hoặc hệ thống đáng tin xác thực nội dung.
