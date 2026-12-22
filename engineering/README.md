# Engineering Knowledge & Technical Skills · 13.6.0

Agent dùng hồ sơ chức năng để chọn tài liệu và ghi căn cứ cho quyết định. Người có thẩm quyền duyệt quyết định trong sổ Governance. Mỗi lần thực hiện có thay đổi ở Phase 4–6, bridge kiểm tra lại cả hai baseline của chức năng và quyết định kỹ thuật nếu đã kích hoạt lớp này.

| Mốc | Đầu ra |
|---|---|
| 13.0.0 | [Danh mục 20 chuyên ngành](registry/domains.json), [chỉ mục tài nguyên](registry/index.json) |
| 13.1.0 | [Technical Skill Contract 1.0](contracts/technical-skill.schema.json) và [Knowledge Contract 1.0](contracts/knowledge.schema.json) |
| 13.2.0 | [Tám loại tài nguyên và vòng đời](registry/types.json), schema theo loại, hồ sơ công nghệ |
| 13.3.0 | Tự chọn theo nhóm, tín hiệu, công nghệ, phụ thuộc và mức L0–L4 |
| 13.4.0 | [Hồ sơ lựa chọn giải pháp](contracts/decision.schema.json), chi phí vận hành, rủi ro và lý do tăng độ phức tạp |
| 13.5.0 | [Hợp đồng gói ngoài](contracts/technology-pack.schema.json), ánh xạ SKILL.md, so sánh và ghim phiên bản |
| 13.6.0 | [121 liên kết](registry/bindings.json), [Feature Specification](../shared/feature/README.md), [Reporting](../shared/reporting/README.md) |

Bản 13.6 có 20 hướng dẫn chuyên môn ngắn và 7 tài nguyên bổ trợ. Bốn nhóm tài liệu ngoài phạm vi gói này gồm các bộ chuyên sâu theo lĩnh vực, hướng dẫn theo từng phiên bản thư viện, bản sao tài liệu chính thức và mã thực thi từ skill bên ngoài. Bản 14.6 có thêm [24 nhóm Backend](backend/README.md). Bản 15.7 bổ sung [24 nhóm Frontend](frontend/README.md) và 180 mục tra cứu. Bản 16.8 bổ sung [30 nhóm Database, 16 Data Contract và kiểm tra chéo](database/README.md).

## Dùng thử an toàn

Tại gốc thư mục giải nén, chạy bằng Python 3.10+ có SQLite.

~~~sh
python3 -B launch.py doctor
python3 -B examples/engineering/demo.py
python3 -B launch.py engineering inspect examples/engineering/pack.json
~~~

Demo tạo dự án tạm, chốt hai bản đặc tả, so sánh lưu trạng thái cục bộ với dùng kho chung, ghi quyết định và phê duyệt giả lập. Kết quả gồm LIVE, danh sách L2 của skill API và BLOCKED sau khi đổi giới hạn gọi. Tên tài khoản, biên nhận, nguồn example.org và ngày tháng trong ví dụ chỉ dùng cho kiểm thử. Không đưa chúng vào sổ thật.

## Đưa vào dự án

Sao lưu .spec, .sdlc và Governance, đối soát các lượt đang mở bằng phiên bản cũ. Cài wheel theo [hướng dẫn tích hợp](../integration/README.md). Với bản cài theo dự án, dùng update --check rồi update tại repo. Giữ môi trường cũ để đọc lịch sử. Không chuyển lượt đang chạy từ 12.5.0 sang 13.6.0.

Bắt đầu từ một dự án đã có .spec/project.json và .spec/features.json. Thay LOGIN bằng ID trong dự án. Dùng lệnh CLI đã cài hoặc python3 /đường/dẫn/launch.py. Khi dùng --root DIR, đặt trước lệnh. Đường dẫn tham số FILE và GOV tính từ thư mục gọi lệnh.

~~~sh
sdlc feature list
sdlc engineering domains
sdlc engineering index
sdlc engineering route LOGIN
sdlc engineering context LOGIN sdlc-api-design 2
sdlc engineering read LOGIN api-guide
~~~

Các lệnh trên có thể xem trước khi bật kiểm soát. Sau khi thống nhất với chủ dự án, dùng sdlc engineering init để tạo .spec/engineering.json. Việc này kích hoạt yêu cầu có quyết định còn hiệu lực cho thao tác thay đổi ở Phase 4–6 trong dự án. Giữ tệp dưới kiểm soát phiên bản và giới hạn quyền sửa. Để vẫn chặn nếu tệp bị xóa, thiết lập engineering_required trong policy của Governance từ đầu và bảo vệ policy. Đổi policy làm đổi digest, cần xác minh lại các bản chốt. Repo cũ chưa bật vẫn dùng luồng v12.5.

### Hồ sơ kỹ thuật

Xem [schema hồ sơ](contracts/profile.schema.json). project, scope và environment phải trùng sổ tính năng. Các khóa cấu hình khác như sau.

| Khóa | Cách chọn |
|---|---|
| stack | Map công nghệ và phiên bản x.y.z chính xác, đối chiếu lockfile trước khi ghi |
| domains | Chủ động mở mobile, desktop, data, ai hoặc platform nếu sản phẩm cần. Tài nguyên vẫn phải khớp nhóm hoặc tín hiệu |
| packs | Map ID gói sang digest nội dung JSON chuẩn hóa đã kiểm tra |
| required | Danh sách ID bắt buộc, thiếu hay không tương thích đều chặn |
| disabled | Danh sách ID loại trừ. Không được loại một phụ thuộc cần thiết |
| max_depth | Độ sâu tối đa của cây phụ thuộc, mặc định 6 cạnh |
| budget | Ngân sách ước tính cho nội dung items của mỗi lần context, mặc định 4.000 token |

### Chọn tài liệu và tiết kiệm ngữ cảnh

1. Agent xác minh signals trong hồ sơ chức năng. route dùng nhóm đang áp dụng, điều kiện loại trừ, phiên bản và yêu cầu bắt buộc. Đọc skipped và blockers. Gói có vòng lặp, phụ thuộc thiếu, xung đột khai báo hoặc vượt độ sâu sẽ bị chặn. Thông tin thiếu cần làm rõ bằng Research hoặc Clarification.
2. context lọc theo chuyên ngành và nhóm liên quan đến skill, mở phụ thuộc trước. L0 lấy chỉ mục, L1 thêm tóm tắt, L2 thêm lựa chọn và đánh đổi, L3 thêm thực hành, L4 thêm nguồn. L4 trả tham chiếu để host xác minh, không tự tải URL. feature context ID SKILL tự đính kèm khi bật hồ sơ. Dùng sdlc engineering read ID RESOURCE để đọc đầy đủ một tài nguyên đã chọn.
3. PARTIAL nghĩa là có mục hoãn trong deferred. Ước tính bằng số byte JSON của items chia ba, làm tròn lên. Đây là giới hạn đầu ra của context. Chi phí gọi công cụ, khung trả lời, read và chi phí mô hình thực tế phải được host quản lý riêng. Không kết luận hoàn thành khi còn thiếu tài nguyên quan trọng.
4. Một mục được chọn là ứng viên tham khảo. Quy chuẩn dự án, đặc tả, yêu cầu bảo mật và quyền phê duyệt vẫn áp dụng. Nếu nội dung xung đột với các căn cứ đó, ghi issue và giải quyết trước khi sử dụng. Không thực thi lệnh nằm trong tài liệu.

### Đề xuất và chốt quyết định

~~~sh
sdlc engineering template LOGIN > proposal.json
sdlc engineering check LOGIN proposal.json
sdlc engineering record LOGIN GOV ACTOR proposal.json
sdlc engineering bind LOGIN GOV ACTOR DECISION_DIGEST APPROVAL_ID
sdlc engineering gate LOGIN GOV ACTOR
sdlc engineering report LOGIN GOV ACTOR
~~~

Điền đề xuất sau bước template. Giữ basis và danh sách ID đã định tuyến. Chọn ID quyết định duy nhất mỗi lần sửa. Mô tả vấn đề, nguồn bằng chứng, tối thiểu hai phương án khác nhau với lợi ích, chi phí, rủi ro và công việc vận hành. Ghi phương án đơn giản nhất và lý do nếu chọn phương án khác. Chốt mốc xem xét lại, chủ sở hữu và ngày review_by theo YYYY-MM-DD. Ngày hiện tại tính theo UTC. Tới ngày này cần đánh giá lại.

GOV là thư mục sổ, ACTOR do host xác thực. record lưu nội dung theo digest và ghi sự kiện decision. Dùng trường source trả về làm DECISION_DIGEST. Sau record, người có quyền thực hiện approve trên đúng ID quyết định theo [Governance](../shared/governance-contract/README.md), với biên nhận và hạn hiệu lực thật. bind yêu cầu ID sự kiện approve đó. Chỉ bind sau khi kiểm tra người duyệt, phạm vi và nguồn. Không dùng tài khoản agent thay người duyệt. gate kiểm tra thêm hai bản chốt Feature. Lệnh report thiếu GOV và ACTOR chỉ đối chiếu tệp, trả review UNVERIFIED.

Gửi ba trường feature, feature_digest và engineering_digest trong request của bridge. Lấy giá trị từ feature, feature_digest và decision_digest trong kết quả gate. Khi đổi nhóm, quy chuẩn, cấu hình, nội dung gói hoặc tính năng, hãy chạy route và so basis, tạo quyết định mới nếu cần. Hồ sơ lưu một quyết định tổng hợp đang áp dụng cho mỗi chức năng. Hồ sơ cũ theo digest vẫn còn ở .spec/engineering/decisions. Xem sổ để truy vết phê duyệt. Thực hiện tuần tự khi thay đổi hồ sơ, tránh ghi đồng thời.

### Báo cáo

Các lượt thực thi đã qua kiểm tra kỹ thuật sẽ lưu tham chiếu trong nguồn Reporting. RPT-08 ghi lựa chọn, RPT-10 ghi ID bằng chứng, RPT-12 ghi hạn và điều kiện xem lại, RPT-13 nối feature, quyết định, phiên bản và digest tài nguyên. RPT-15 nêu điểm chặn khi quyết định bị thu hồi, quá hạn hoặc khác hồ sơ hiện hành. Xem báo cáo ngay tại repo với sdlc report GOV ACTOR SCOPE RUN md để kiểm tra lại tệp hiện tại. Các snapshot cũ vẫn phản ánh thời điểm ghi. Báo cáo tính năng có thêm phần engineering. Bằng chứng dạng tham chiếu cần được người duyệt hoặc công cụ kiểm thử đối chiếu với nội dung thật. LIVE xác nhận hiệu lực hồ sơ, chưa phải kết quả nghiệm thu sản phẩm.

### Bổ sung tài nguyên ngoài

~~~sh
sdlc engineering inspect PACK.json
sdlc engineering compare OLD.json NEW.json
sdlc engineering install PACK.json PIN
~~~

1. Chỉ dùng tài liệu được phép. Đối chiếu URL nguồn, chủ sở hữu, quyền phân phối, điều kiện sử dụng, hướng dẫn an toàn, phiên bản, khả năng áp dụng và kết quả đánh giá thử. Host kiểm tra danh tính thật của reviewer. Runtime kiểm tra cấu trúc metadata, yêu cầu nguồn HTTPS, thời hạn và quyền read. Digest xác nhận nội dung được ghim, không xác minh nhà phát hành.
2. Với SKILL.md cục bộ, đọc và chuyển nội dung đã review vào một technical-skill trong gói JSON. Dùng sdlc engineering map-skill SKILL.md REVIEWED_PACK SOURCE_SHA256 để tạo bản DRAFT gắn SHA-256 byte của tệp nguồn. Người phụ trách phải xác minh ánh xạ, nguồn và giấy phép trước khi đặt APPROVED. Lệnh không thực thi hoặc tự chuyển mã từ SKILL.md.
3. Dùng inspect lấy PIN của gói đã kiểm tra. PIN dùng JSON chuẩn hóa của Governance, khác SHA-256 byte của SKILL.md. install lưu ở .spec/engineering/packs. Phải chủ động thêm cặp ID và digest trả về vào packs rồi chạy route. Mỗi gói tối đa 100 mục, tệp tối đa 2.000.000 byte. Không thay thế ID có sẵn. Mục không tương thích có thể bị bỏ qua nếu không bắt buộc. Tài nguyên khớp phạm vi nhưng đã lỗi thời hoặc thiếu phê duyệt sẽ chặn.
4. Cập nhật bằng cách compare, đánh giá thay đổi, ghim digest mới và xem xét lại quyết định. Muốn quay về gói cũ, khôi phục pin đã duyệt và kiểm tra gate. Giữ bản cũ để truy vết. Loại mục khỏi diện sử dụng qua disabled hoặc thay gói với trạng thái DEPRECATED, SUPERSEDED hay ARCHIVED. Không tự chuyển lifecycle hay tự kiểm tra mạng.
5. Nội dung kèm bản phát hành dùng trạng thái VERIFIED nội bộ, gắn với phiên bản framework. Không coi đây là chứng nhận độc lập hoặc xác nhận tài liệu web mới nhất. Với hướng dẫn phụ thuộc phiên bản, host kiểm tra nguồn chính thức trước khi chốt.
