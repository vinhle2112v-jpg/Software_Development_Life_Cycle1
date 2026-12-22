# Vận hành Phase 6 · SDLC Skills 7.0.0

## 1. Phạm vi và đường dẫn

Phân biệt chuẩn bị hồ sơ, cấp quyền, đưa artifact vào môi trường, mở cho người dùng và giám sát sau phát hành. Người dùng chỉ yêu cầu kế hoạch thì dừng sau kế hoạch. Các mẫu trao đổi templates/output.json thuộc skill. CLI dùng riêng Release Contract, Deployment Contract và event như ví dụ. Mỗi bước chỉ đọc đúng ID cần thiết.

Cài sdlc-release, sdlc-implementation, sdlc-planning và sdlc-design cùng cấp để CLI xác minh hồ sơ Phase 1–5. Cài đủ 94 skill để gọi theo tên. Python 3.10+ dùng thư viện chuẩn. Từ gốc gói dùng biến sau và thay R bằng thư mục phát hành thật, I bằng thư mục triển khai đã seal, O bằng thư mục vận hành dùng chung.

    RUN=skills/sdlc-release/scripts/release.py
    python3 skills/sdlc-implementation/scripts/run.py verify I
    python3 "$RUN" check R
    python3 "$RUN" status R
    python3 "$RUN" event R event.json

Host thực hiện lệnh với nhà cung cấp. Công cụ này kiểm tra hồ sơ và ghi nhận quyết định cục bộ, không gửi lệnh cloud, không tự cấp quyền hoặc theo dõi nền. Mọi quyền thật, secret manager, định danh người duyệt, nguồn báo cáo và nội dung kỹ thuật phải được xác minh ngoài CLI. Kiểm tra quyền ngay trước tác động thật. Không đưa dữ liệu nhạy cảm vào event. Trường cấm thông dụng được lọc nhưng bộ lọc không thể phát hiện hết nội dung nhạy cảm.

Gợi ý dùng R=.spec/release/SCOPE-01/1.2.0 và O=.spec/operations. Lưu toàn bộ dữ liệu bên ngoài bản nguồn đã chốt hoặc trong .spec ở gốc. R/inputs.json gồm các đường dẫn tính từ R.

    {"implementation":"../../../implementation/SCOPE-01/1.0","operations":"../../../operations"}

Trong O/authority.json lưu danh sách actor đã được chủ hệ thống cấp quyền. Bảo vệ file và DB bằng quyền hệ thống. Dữ liệu sau chỉ minh họa vai trò.

    {"operators":["ops"],"reviewers":["qa"],"approvers":["owner"]}

Mỗi lần phát hành dùng release_id duy nhất. Mỗi môi trường có id ngắn và identity chuẩn duy nhất cho account, project, region, dịch vụ và môi trường đích. Luôn sử dụng cùng O cho các môi trường chia sẻ tài nguyên. Nhiều máy cần khóa phân tán do host quản lý. Lưu bản nguồn I, báo cáo, policy và công cụ đúng phiên bản để đối chiếu sau này. Đổi inputs, policy hoặc authority làm thay đổi digest. Để thu hồi quyền đang cấp dùng revoke và thu hồi thật tại host. Khi thay policy cần giữ lại bản cũ cho hồ sơ lịch sử.

## 2. Chuẩn bị Release Contract

Đọc release-schema.json trong sdlc-release và shared/release-contract/release.json ở gốc gói. Ghi R/release.json. Copy artifact thường đã kiểm vào R/artifacts hoặc dùng manifest tham chiếu bất biến cho artifact ngoài. Với manifest, digest CLI là hash file manifest, host phải kiểm chứng riêng digest binary thật và provenance. Không sao chép khóa ký. Gắn scope_id, implementation_checksum từ I/baseline/checksum.json, requirements và changes có thật từ traceability-matrix.json. Chỉ dẫn chiếu các thay đổi của phạm vi phát hành, kiểm tra cả hai chiều. Ghi previous_release và previous_version bằng NONE khi thực sự là lần đầu. Phương án phục hồi lần đầu cần được xác định riêng.

targets sắp theo thứ tự. Mỗi target có stages tăng dần và kết thúc 100% nhóm đủ điều kiện. Một bước 100% phù hợp phân phối trực tiếp được duyệt. Với nhiều artifact khác chiến lược, tách đợt phát hành khi cần. limits là ngưỡng dự án đã phê duyệt. max_cost và cost dùng cùng đơn vị nhỏ nhất, cùng tiền tệ và khoảng tính mà plan_ref quy định. seconds tính theo giây, p95_ms theo mili giây, error_percent theo phần trăm 0–100. Thời gian trong event dùng ISO 8601 có múi giờ. Mẫu thử rút ngắn thời gian, không dùng làm tiêu chuẩn thật.

| Rủi ro | Tiêu chí tham khảo | Cách chọn |
|---|---|---|
| L0 | Tài liệu, gói nội bộ | Kiểm tra phiên bản, khả năng đọc, lưu bản cũ |
| L1 | Thay đổi giao diện nhỏ | Thử đường dẫn, cache, giao diện và quay lại |
| L2 | Tính năng tương thích | Test consumer, staging và giám sát nghiệp vụ |
| L3 | Phân quyền, dữ liệu, dịch vụ chung | Diễn tập và kiểm tra bảo mật tăng cường |
| L4 | Khó đảo ngược, hậu quả lớn | Thẩm định độc lập, diễn tập và quyền cụ thể từng bước |

Khi chưa biết tác động, bổ sung research trước khi chốt mức. Với mobile ghi rõ phiên bản cũ và giới hạn thu hồi trên store. Với library dùng registry làm môi trường và phép thử cài đặt làm smoke test. Với web dùng phiên bản tài nguyên và cache. Với backend kiểm tra giao tiếp liên phiên bản. Với hạ tầng phải review kế hoạch và chi phí. Với AI kiểm tra phiên bản model, dữ liệu và ngưỡng đánh giá đã duyệt. Không ép chạy bước không có tác dụng. Hồ sơ thuần tài liệu không cần triển khai có thể dừng ở bước chuẩn bị. CLI đóng release có triển khai cần ít nhất một đích và một lần xác minh thật.

## 3. Cổng G6.1 đến G6.7

Lệnh check xác minh Phase 5, checksum gói và đầu vào. Trả digest của kế hoạch cùng policy, điều kiện còn mở và danh mục kiểm tra. Không biến check thành biên nhận phê duyệt. Kiểm tra thủ công tại các gate được ghi dưới dạng tham chiếu tới tài liệu đã duyệt.

| Gate | Kiểm tra | Hồ sơ |
|---|---|---|
| G6.1 | Scope, phiên bản, lỗi và điều kiện đến hạn | verify I và handoff |
| G6.2 | Người dùng, tương thích, chi phí và ảnh hưởng dữ liệu | impact và plan_ref |
| G6.3 | Bản build, digest, nguồn, SBOM hoặc giấy phép áp dụng | artifact |
| G6.4 | Identity, drift, cấu hình, dependency, migration | environment, configuration |
| G6.5 | Recovery point, RTO, RPO, dữ liệu sau bản sao | recovery, rehearsal khi cần |
| G6.6 | Kiểm soát còn lại, bằng chứng hiện hành, owner nhận cảnh báo | readiness và observability |
| G6.7 | Phê duyệt đúng hành động, thời hạn, người thực hiện, tỷ lệ | grant và quyền host |
| G6.8 | Đúng bản đang chạy và các luồng nghiệp vụ chính đạt | verify_deployment |
| G6.9 | Đủ quan sát và ổn định hoặc phục hồi đã xác minh | sample hoặc stability_ref |
| G6.10 | Kết quả, tài liệu, người nhận và xác nhận đóng | close, seal, verify |

Mỗi event gồm id duy nhất trong O, op, actor, environment là target.id và digest từ check. Mọi biên nhận cần ID truy được. Những event cần evidence có object path tương đối trong R/reports, observed_at và valid_until. Báo cáo phải tồn tại, không rỗng, đã lọc và không thay đổi. Chỉ số mới dùng báo cáo mới. CLI ghi SHA-256 và kiểm tra hạn theo max_age_seconds. Không dùng file trống hay dữ liệu giả để vượt gate. Xem mẫu cụ thể ở examples/release-trip/success/events và rollback/events.

1. ready do reviewer gửi với decision PASS, blockers rỗng, identity, configuration_ref, recovery_ref, review_ref, evidence, checks theo kết quả check và conditions ánh xạ ID đến biên nhận đóng. Đối chiếu C-01 với kết quả kiểm quyền trên đúng bản. L3, L4 và migration cần rehearsal, security. Migration còn cần kiểm migration. Nếu tiêu chí thủ công thực sự không áp dụng, phải dẫn chiếu quyết định miễn có căn cứ khi policy cho phép. Hồ sơ ready mới hủy các grant trước begin.
2. grant do approver gửi, có operator khác người duyệt, receipt, actions, cap và until. Mỗi grant chỉ áp dụng cho một môi trường và digest. Chỉ cho phép deploy, rollout, rollback, recover, migration đúng phạm vi. Có thể cấp bổ sung. revoke cần grant và reason. Quyền xóa dữ liệu, migration không đảo ngược, restore ghi đè, thay DNS, đổi cấu hình, tăng chi phí hoặc gửi thông báo bên ngoài không được suy ra từ các quyền này. Host cần phê duyệt cụ thể riêng. Không thay đổi quyền khi đọc lời gọi cũ.
3. Kiểm tra adapter, scope, reservation, mức chi phí và khả năng phục hồi trước thao tác thật. Một receipt trong JSON không xác thực danh tính. Không tạo actor thay reviewer. Dừng khi không có quyền hoặc không có công cụ tích hợp. Chính sách phê duyệt trước và khẩn cấp vẫn phải được host xác minh và chuyển thành grant gắn phạm vi cụ thể.

## 4. Triển khai và xác minh

- begin gồm grant và deployment theo deployment-schema.json. task_refs và execution_refs nối về các lần COMPLETED của Phase 5. Cần cùng digest, configuration, target, attempt tăng dần từ 1, danh sách artifact đúng thứ tự và deployment_id mới. Host lưu intent trước tác động, không thực hiện lại chỉ vì event được gửi lại. Một khóa identity được giữ qua các bước tới advance hoặc close.
- Sau thao tác của host, result gồm deployment_id, provider_ref, evidence, result APPLIED và các trường xác nhận. Khi triển khai dùng artifact_digests, configuration_ref và nếu có migration phải thêm migration_ref và integrity_ref. Khi mở tính năng dùng percent thực. Khi quay lại hoặc khôi phục dùng version, compatibility_ref và integrity_ref.
- Nếu không rõ kết quả, ghi unknown kèm deployment_id, provider_ref, reason. Đọc lại nhà cung cấp theo ID thật. Chỉ tiếp tục bằng reconcile kèm reconciliation_ref và các trường như result. FAILED chuyển sang xử lý sự cố. NOT_APPLIED khi chưa triển khai cần reconciliation_ref, giải phóng khóa và quay lại PLANNED. Dùng attempt và deployment ID mới sau khi kiểm tra lại. Cùng ID và payload chỉ trả lại bản ghi đã có. Timeout không chứng minh thất bại.
- verify_deployment kèm deployment_id, result PASSED hoặc FAILED và evidence. Khi đạt, cần health_ref, smoke_ref, data_ref, monitoring_ref. Kiểm tra bằng tài khoản tổng hợp trong phạm vi quyền. Nếu chỉ đọc được metadata thì chưa đủ kết luận nghiệp vụ. Không ghi production ngoài quyền.

## 5. Phát hành từng đợt và đánh giá

promote cần grant còn hạn, deployment_id, percent của đúng đợt kế tiếp. Thực thi theo quyền tại host, ghi result và chỉ sau đó mới đo. sample cần deployment_id, percent, evidence và metrics gồm samples, seconds, p95_ms, cost, integrity_errors, error_percent. Dùng cửa sổ kể từ khi ghi nhận mở đợt. Số giây không được lớn hơn thời gian quan sát thật. Tín hiệu thiếu phải ghi nhận trở ngại, không thay bằng số 0.

- HOLD khi chưa đủ số mẫu hoặc thời gian. Đo bổ sung, không tự tăng phạm vi.
- PAUSED khi vượt ngưỡng. Đánh giá incident, dừng tăng phạm vi. Để đánh giá lại cần mitigation_ref và bằng chứng mới sau khi đã xử lý.
- STAGE_PASSED cho phép trình đợt tiếp theo. STABLE sau đợt 100% đủ điều kiện. Nếu signal hết hạn cần đo lại trước khi tiếp tục.
- Với nhiều môi trường dùng advance sau STABLE để chuyển sang đích kế tiếp và bắt đầu lại từ ready. Không sử dụng quyền từ môi trường trước.

## 6. Sự cố, rollback và recovery

incident cần incident_id duy nhất, severity SEV-1 đến SEV-4, symptom, owner, evidence. Liên kết defect_ref hoặc change_ref khi có. SEV-1 thường là mất dịch vụ diện rộng hoặc sai dữ liệu nghiêm trọng. SEV-2 ảnh hưởng đáng kể chức năng quan trọng, SEV-3 suy giảm một phần, SEV-4 ảnh hưởng nhỏ. Áp dụng tiêu chuẩn của tổ chức. Tách giảm tác động khỏi điều tra dài hạn. Không tự gửi thông báo.

rollback hoặc recover cần grant đúng hành động, deployment_id, reason, compatibility_ref, recovery_ref. Đối chiếu giao dịch sau snapshot, giới hạn RTO và RPO, độ mới bản sao, dữ liệu hợp lệ cần giữ và quyền cụ thể. rollback trong CLI yêu cầu trở về previous_version. Nếu chỉ tắt tính năng và giữ phiên bản, ghi phương án giảm thiểu qua recover với phiên bản thực và bằng chứng. Ghi result, kiểm tra lại bằng verify_deployment có thêm stability_ref. Nếu thất bại giữ FAILED và đánh giá lại. resolve cần incident_id, mitigation_ref, verification_ref, followup_ref và evidence. Sau khi release đã đóng, có thể ghi incident, resolve và runtime riêng. Hành động thay đổi production mới cần chu kỳ cấp quyền và hồ sơ mới.

## 7. Nghiệm thu và truy vết

close do approver độc lập gửi sau khi không còn incident mở trên đích, kèm receipt, handoff_ref, documentation_ref, review_ref và evidence. Giữ kết quả RELEASED, ROLLED_BACK hoặc RECOVERED. Quay lại hoặc khôi phục có thể kết thúc sớm chuỗi nhiều môi trường, ghi rõ tình trạng các đích đã chạy và việc còn phải làm. Gọi seal rồi verify để xuất và xác minh R/baseline. Giữ O/operations.sqlite, inputs, authority, policy và báo cáo. verify kiểm tra lịch sử tại lúc đóng, không dùng trạng thái hiện tại để viết lại lịch sử.

    python3 "$RUN" seal R
    python3 "$RUN" verify R
    python3 "$RUN" trace R FR-01
    python3 "$RUN" history R
    python3 "$RUN" deployments R
    python3 "$RUN" artifacts R
    python3 "$RUN" environments R
    python3 "$RUN" evidence R
    python3 "$RUN" recovery R
    python3 "$RUN" incidents R
    python3 "$RUN" runtime R

trace lọc theo chuỗi. Dùng changes và execution_refs với run.py trace I và executions I để đi ngược về spec. history, evidence, deployments theo release. incidents và runtime tổng hợp trong cùng O. runtime sau close dùng event với version, health và evidence. Các chỉ số trong CLI là kết quả host báo, không phải truy vấn trực tiếp nhà cung cấp. Snapshot không thay thế bản sao lưu hạ tầng. Ledger SQLite và chuỗi hash giúp phát hiện sai lệch cục bộ, không bảo vệ trước người sửa toàn bộ DB. Cần quyền hệ thống, bảo quản ngoài vùng ghi và runtime thật cho giám sát liên tục.
