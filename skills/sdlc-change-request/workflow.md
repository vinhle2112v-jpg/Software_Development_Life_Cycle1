# Phase 7 · Bảo trì và quản lý thay đổi

## Cài đặt và chạy thử

Cài cả bộ để tra theo ID. CLI dùng thư viện chuẩn Python 3.10+ và cần các thư mục cùng cấp sdlc-maintenance, sdlc-release, sdlc-implementation, sdlc-planning và sdlc-design. Từ gốc ZIP chạy thử hai vòng với dữ liệu tổng hợp trong thư mục tạm.

    python3 -B examples/maintenance-trip/demo.py
    python3 -B -m unittest discover -s tests -p test_maintenance.py -v

Với dự án thật, tạo M là thư mục .spec/maintenance riêng cho đúng project_id và scope_id. Thay M trong các lệnh bằng đường dẫn thật. Tạo M/reports/ cho báo cáo đã lọc và M/project.json theo mẫu dưới đây. Thay vai trò giả định bằng danh tính được kiểm chứng tại host. Không dùng simulation=true trong dự án thật. Giữ cờ false hoặc bỏ trường.

    {
      "project_id":"PROJECT-01", "scope_id":"SCOPE-01",
      "operators":["maintainer"], "reviewers":["qa"],
      "approvers":["owner"],
      "category_approvers":{"BUSINESS_RULE_CHANGE":["owner"]},
      "simulation":false
    }

    MAINT=skills/sdlc-maintenance/scripts/maintenance.py
    python3 "$MAINT" status M
    python3 "$MAINT" event M input.json
    python3 "$MAINT" history M CR-001

CLI quản lý trạng thái và kiểm chứng dữ liệu đã khai báo. Host thực hiện research, điều phối agent, sửa code, test, xác thực quyền, kiểm tra nội dung báo cáo, lịch và thao tác bên ngoài. Không tạo phê duyệt, bằng chứng hoặc danh tính giả. Không chạy lệnh lấy trực tiếp từ feedback. Dùng dữ liệu tối thiểu và tham chiếu đã lọc. Không tự gửi thông báo, tự thay đổi quyền, xóa dữ liệu hay triển khai.

## Cách sử dụng dữ liệu

Mỗi event là một object JSON có id duy nhất toàn dự án, op, actor. Gửi bằng event M file.json hoặc dùng tên op thay event. Trùng ID và nội dung giữ nguyên thì trả kết quả cũ. Đổi nội dung phải dùng ID mới. Mỗi event thay đổi một CR còn cần change_id và cycle hiện tại, riêng create bắt đầu ở 1. plan dùng contract.change_refs, các registry dùng record.id. Lấy digest mới từ check trước approve và close. Tệp templates/output.json của skill là dữ liệu trao đổi với điều phối, không phải event.

M/maintenance.sqlite lưu lịch sử nối tiếp, chuỗi hash và thay đổi trạng thái trong transaction. Snapshot ở M/changes/<id>/<cycle>/baseline/. Lưu cả DB, project.json, báo cáo, contract và policy đúng phiên bản. Một máy và một DB cho cùng phạm vi. Không chia sẻ bản sao DB để ghi song song. Khóa liên máy và lưu trữ chống sửa do host quản lý. Chuỗi hash hỗ trợ phát hiện sửa sai cục bộ, không thay thế chữ ký hay lưu trữ bất biến. Không ghi giá trị bí mật, log thô hoặc dữ liệu cá nhân. Cần thực thi retention, quyền đọc, bảo toàn pháp lý và xóa dữ liệu gốc tại hệ thống chuyên trách.

## G7.1–G7.4 · Tiếp nhận và phân tích

1. Xem status và issue đã có. Nếu ảnh hưởng dịch vụ đang diễn ra, gọi sdlc-incident-management ngay theo quyền đã cấp. Xử lý dài hạn qua problem, postmortem và actions. Incident khôi phục chưa chứng minh lỗi gốc đã sửa.
2. Ghi feedback và issues. Nếu kỳ vọng mâu thuẫn BRL đang hiệu lực, phân loại hành vi đúng hoặc đề nghị đổi nghiệp vụ. Không tự tạo task sửa quyền. Tách severity khỏi priority.
3. create nhận contract theo change-schema.json. Dùng phiên bản cụ thể trong baseline_before và NONE cho phần không tồn tại khi có căn cứ. Dùng criteria là ID tiêu chí phải xác minh. seeds là các ID trực tiếp chịu thay đổi, có thể kèm phiên bản để tránh trùng. origin_ref phải dẫn về nguồn thật. triage nối issue_id, thêm link_ref khi nguồn gián tiếp.
4. Thu thập cạnh links cho các lớp chưa được import. Ví dụ một cạnh đi từ quy tắc tới tiêu chí.

    {"op":"links","id":"EV-L1","actor":"maintainer","record":{"id":"L1","source":"BRL-01","target":"AC-02","relation":"HARD","reason":"Điều kiện phân quyền"}}

5. import-release dùng path từ M tới thư mục R của Phase 6. CLI verify bản chốt, chạy lại kiểm tra đầu vào qua Phase 5 rồi đọc traceability, deployment và incident. Giữ bản nguồn I và artifact tương ứng. Thực hiện trên bản sao ổn định đã được cấp quyền đọc. Dùng một release_id duy nhất, nhập một lần. Import là ảnh chụp chỉ mục tại thời điểm nhập, không đồng bộ tự động. Đối chiếu lại runtime và các sự cố phát sinh sau import qua công cụ Phase 6.

    {"id":"IMP-001","actor":"maintainer","op":"import-release","path":"../release/SCOPE-01/1.3.0"}

    python3 "$MAINT" impact M CR-001
    python3 "$MAINT" trace M BRL-01
    python3 "$MAINT" route M CR-001

impact đi xuôi từ seeds qua các cạnh khai báo và release nguồn. STALE là hạt giống trên nhánh đề xuất, REVIEW_REQUIRED là phụ thuộc cứng, CHECK_IMPACT là nhánh qua SOFT hoặc RELATED_TO. Chưa có cạnh thì trả unmapped và UNKNOWN, không được suy an toàn. trace truy cả hai hướng và trả quan hệ liên quan. Kiểm tra lại khả năng trùng ID giữa các phiên bản. Đối chiếu với design.py impact, plan.py impact, run.py trace và release.py trace để bổ sung nguồn. CLI không tự suy đồ thị từ code hay tài liệu tự do.

6. analyze nhận assessment_ref (bốn trạng thái), rationale, coverage_ref (xác minh độ phủ, chỗ thiếu và lý do giữ hoặc bỏ bước) và route bằng kết quả route hiện hành. HOTFIX có thêm incident_ref và mitigation_ref. Nếu issue đã cập nhật, invalidate rồi analyze với triage_review_ref sau khi đối chiếu lại. Trả câu hỏi nếu chưa đủ căn cứ.

## Chọn workflow và tiết kiệm context

Đọc change-policy.json. Loại, mức và cờ release_required do triage và impact xác định. additional_phases chỉ thêm bước. Route xác định thứ tự tối thiểu dựa trên policy, không miễn nghĩa vụ đã chốt. L0 tài liệu, L1 cục bộ, L2 lỗi theo đặc tả, L3 nghiệp vụ, L4 kiến trúc hoặc dữ liệu, L5 chiến lược. L4 bổ sung thiết kế, L5 bổ sung discovery. Thay hành vi cần Phase 2, thay thiết kế cần Phase 3, thay phạm vi cần Phase 1. Nếu chỉ cần xác minh nguồn thì READ hoặc VERIFY thay vì chạy lại cả phase. Tài liệu nội bộ có thể đi 4–5, thay đổi quyền thường 2–6, sai cấu hình theo hợp đồng có thể vào 6. Khi chỉ nghiên cứu nghĩa vụ mới dùng POLICY và thêm các phase thực sự cần. Không ghi báo cáo hoàn thành cho bước chưa chạy.

Nạp chỉ mục theo CR, sau đó lấy effective rule, delta, nguồn trực tiếp, quyết định cũ và chứng cứ gốc khi cần. Hết ngân sách hoặc thiếu quyền thì lưu checkpoint. Nếu gặp vòng gọi trả next về điều phối. Không gọi lại cùng câu hỏi khi không có dữ liệu mới.

## G7.5–G7.7 · Quyết định và thực hiện

    python3 "$MAINT" check M CR-001
    python3 "$MAINT" approve M decision.json
    python3 "$MAINT" plan M batch.json
    python3 "$MAINT" start M start.json

- approve cần digest hiện hành, receipt, reason và decision. Quyền từ approvers giao với category_approvers nếu có. APPROVED cho lập kế hoạch. DEFERRED hoặc ANALYZING yêu cầu analyze lại. REJECTED, CANCELLED, SUPERSEDED hoặc DUPLICATE đi thẳng đến close với outcome tương ứng. DUPLICATE cần duplicate_of trỏ CR có thật. Quyết định này không thay phê duyệt spec, thiết kế, kế hoạch, nghiệm thu, phát hành hay xóa dữ liệu.
- plan nhận contract theo maintenance-schema.json. Nhiều CR trong một đợt phải cùng project và đúng cycle đã duyệt. Ghi nguyên tử, không nhận một nửa danh sách. Một CR có thể thuộc nhiều phương án đã lên lịch. start chọn maintenance_id thực hiện trong vòng này và authority_ref. Nếu chia việc qua nhiều bản phát hành, dùng CR con có liên kết, mỗi vòng chỉ xác nhận một bản đích. HOTFIX cần chiến lược EMERGENCY. Không mở rộng quyền vì khẩn cấp.
- CLI kiểm tra cửa sổ có múi giờ lúc start trong chế độ thật. Host đối chiếu lịch và giới hạn quyền trước mỗi thao tác thật. Quyền vận hành thuộc operators, người mở thực thi khác người phê duyệt. Mỗi lần chuyển phase ghi op phase, số phase, revision đầu ra, receipt của đúng phase, report dạng đường dẫn tương đối trong M/reports và usage gồm tokens, minutes tăng thêm. Ví dụ minh họa sau khi đã xác minh phê duyệt thật.

    {"id":"STEP-02","actor":"maintainer","op":"phase","change_id":"CR-001","cycle":1,"phase":2,"revision":"1.1.0","receipt":"SPEC-RECEIPT","report":"reports/spec.json","usage":{"tokens":900,"minutes":10}}

- Các phase 1–5 cần host xác minh hồ sơ gốc và bằng chứng. Với Phase 6 dùng import-release trước, truyền release_id, revision bằng target_version, receipt bằng checksum của release đã nhập. Nếu ROLLED_BACK hoặc RECOVERED cần recovery_ref và actual_version. Không thể đánh dấu EFFECTIVE khi bản đích chưa phát hành. simulation=true chỉ dùng cho mẫu cách ly và bỏ kiểm import cùng cửa sổ giờ, được đánh dấu trong trạng thái và checksum. Không đổi cờ trong DB đang dùng.
- checkpoint dùng revision, next_action, usage cùng phần đã làm và còn lại nếu cần. Tính ngân sách cộng dồn theo maintenance_id kể cả khi mở lại. Nếu giao dịch phase bị từ chối vì vượt ngưỡng, ghi phần chi phí thật bằng checkpoint rồi lập lại kế hoạch. Trước resume đối chiếu diff, owner, quyền, thời gian và artifact. Không chạy lại thao tác ngoài chưa rõ kết quả.
- invalidate nhận reason và có thể thêm knowledge_ids, contract đã sửa hoặc reconciliation_ref khi baseline nguồn đổi. Bảo toàn event và chi phí lịch sử, đánh dấu tri thức cần review, hủy căn cứ duyệt và tiến độ hiện tại, đưa về ANALYZING. Khi đã có tác động thật, phải đối chiếu nguồn mới, rủi ro và phục hồi trước khi dùng. Không tự rollback hệ thống. Nếu cần sửa CR đã đóng dùng reopen.

## G7.8–G7.10 · Kết quả, tri thức, đóng và mở lại

evaluate do reviewers khác operator gửi, kèm report mới và results có đủ tất cả ID của criteria. Mỗi mục cần before, after, evidence_ref và verdict PASS, FAIL, REGRESSION hoặc UNKNOWN. Chỉ dùng EFFECTIVE khi mọi mục đạt. PARTIALLY_EFFECTIVE cần cả PASS và FAIL. INSUFFICIENT_EVIDENCE hoặc OBSERVATION_REQUIRED giữ OBSERVING để đo lại. INEFFECTIVE và REGRESSION_DETECTED tạo CHANGES_REQUESTED, xử lý tiếp qua invalidate hoặc đóng thất bại kèm nghĩa vụ.

Ghi knowledge có source_ref bằng change_id rồi learn với knowledge_id hiện hành. Tri thức phải đúng phiên bản kết quả và có nguồn đã kiểm. Không suy từ tóm tắt rằng người có thẩm quyền đã đồng ý. Nếu không có tri thức nghiệp vụ mới, ghi kết luận kiểm chứng và giới hạn. Người có quyền đóng gửi close với digest mới từ check, receipt, reason và outcome. SUCCESSFUL cần đủ kết quả. PARTIAL_ACCEPTED, UNSUCCESSFUL, ROLLED_BACK cần owner và followup_ref. ROLLED_BACK thêm recovery_ref. Không đóng issue gốc tự động.

    python3 "$MAINT" delta M CR-001
    python3 "$MAINT" seal M CR-001
    python3 "$MAINT" verify M CR-001
    python3 "$MAINT" reopen M reopen.json
    python3 "$MAINT" verify M CR-001 --cycle 1

reopen do approver gửi với cycle cũ, contract mới, previous_checksum, receipt, reason và reconciliation_ref nếu before không khớp after. CLI kiểm lại bản chốt cũ và báo cáo trước khi tạo cycle tiếp theo. Triển khai lại từ triage, không sao chép phê duyệt. Delta so phiên bản, không thay thế diff nội dung. Xác minh bản cũ cần giữ nguyên DB, thư mục baseline và các báo cáo đã tham chiếu.

## Registry dài hạn

Đọc bằng tên registry và M, thêm ID để lấy riêng. Ghi bằng event với op bằng tên registry và record có id cùng các trường tối thiểu dưới đây. Khi sửa record cần previous_digest của record hiện hành và reason. feedback, links và knowledge dùng ID mới. Digest là SHA-256 trên JSON chuẩn hóa theo plan.sha. Xem event gần nhất qua history để lấy digest. Mốc thời gian dùng ISO 8601 có múi giờ.

| Registry | Trường ngoài id |
|---|---|
| feedback | source, version, summary, expected, actual |
| issues | source_ref, classification, severity, priority, confidence, destination |
| links | source, target, relation, reason |
| backlog | category, priority, owner, review_due, status, source_ref |
| debt | category, reason, risk, owner, review_due, status, source_ref |
| problems | symptom, cause, status, owner, source_ref |
| postmortems | incident_ref, timeline_ref, findings, owner, action_refs |
| actions | owner, due, status, criterion, source_ref |
| schedule | owner, next_due, trigger, source_ref, status |
| dependencies | name, version, support_end, source_ref |
| versions | version, status, support_end, source_ref |
| compatibility | consumer, provider, status, evidence_ref |
| lifecycle | subject, status, owner, authority_ref, evidence_ref |
| knowledge | topic, summary, version, source_ref, review_due, tùy chọn supersedes |

Đóng actions, problems, debt hoặc backlog cần evidence_ref và reason trong record. Thay next_due cần last_result và evidence_ref. due M nhận mốc thời gian tùy chọn. Đây là danh sách đến hạn, không phải scheduler. compatibility nhận SUPPORTED, PARTIAL, UNSUPPORTED, UNKNOWN. lifecycle đi từng bước ACTIVE → DEPRECATION_PROPOSED → DEPRECATED → MIGRATION_PERIOD → SUNSET → REMOVAL_APPROVED → REMOVED → VERIFIED. Hai bước duyệt gỡ và gỡ cần consumer_check_ref cùng recovery_ref. Ngừng hệ thống dùng RETIREMENT, quản lý riêng nghĩa vụ lưu, xóa và chuyển dữ liệu ở host.

knowledge M chỉ trả CURRENT còn hạn. Tra ID cụ thể để xem lịch sử. Khi thay thế phải ghi supersedes cùng chủ đề. Dùng status để xem tiến độ, chi phí và phiên bản đã nhập. Luôn đối chiếu release.py runtime trước quyết định vận hành. Lịch sử là chỉ mục tham chiếu, không phải bản sao đầy đủ của log Phase 1–6.
