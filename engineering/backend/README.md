# Backend Engineering Pack · v14.6.0

Bộ hướng dẫn độc lập với ngôn ngữ và framework. 24 tài nguyên technical-skill dùng chung 121 skill quy trình. [Danh mục](catalog.json) ghi ID, mốc phát hành, nhóm đặc tả, tín hiệu, người phụ trách và trường cần chốt. [30 chủ đề](topics.json) có mô tả, phép kiểm và liên kết đến nhóm thực hiện.

## Kiểm tra nhanh

Chạy tại gốc gói giải nén với Python 3.10+ và SQLite.

~~~sh
python3 -B launch.py doctor
python3 -B launch.py backend topic 20
python3 -B launch.py backend guide be-16
python3 -B examples/backend/demo.py
~~~

[Demo](../../examples/backend/demo.py) chạy trong thư mục tạm, dùng sổ, tài khoản và bằng chứng giả lập. Dòng đầu báo MATCHED với tài liệu nhất quán. Dòng tiếp báo BLOCKED vì bằng chứng cho be-08 đã đổi. Không có triển khai thật hoặc kết nối hạ tầng.

## Nâng cấp

Sao lưu hồ sơ, hoàn tất hoặc đối soát lượt cũ với 13.6.0. Theo [hướng dẫn cài đặt](../../integration/README.md), cài wheel 14.6.0 trong môi trường riêng. Với repo đã cài theo dự án, dùng sdlc update --check rồi sdlc update và sdlc doctor. Giữ phiên bản cũ để đọc lịch sử. Căn cứ lựa chọn có chứa phiên bản framework và danh mục. Sau nâng cấp phải lập và duyệt lại quyết định đang áp dụng. Không sao chép biên nhận cũ sang nội dung mới.

## Sử dụng trong dự án

Bắt đầu với [Feature Specification](../../shared/feature/README.md) và [Engineering](../README.md). Các lệnh dưới dùng CLI đã cài, chạy tại repo. Thay ID theo dự án.

~~~sh
sdlc feature list
sdlc backend catalog
sdlc backend topics
sdlc backend plan LOGIN
sdlc engineering context LOGIN sdlc-api-design 2
sdlc engineering read LOGIN be-01
sdlc backend template LOGIN > review.json
sdlc backend check LOGIN review.json
~~~

1. Kiểm tra tính năng có nhóm API, transaction, data, events, quota hoặc dependencies, hoặc tín hiệu xử lý máy chủ. Các nhóm trong selected là ứng viên cần xem xét. Dấu @ chỉ tín hiệu của feature. Có thể bổ sung tín hiệu rõ ràng khi có căn cứ. backend dùng cho xử lý máy chủ riêng, mutation cho thao tác ghi, cache cho bài toán độ mới, jobs cho lịch và worker, pubsub và outbox cho tích hợp sự kiện, realtime cho kết nối liên tục. distributed, replica, shard, saga, scale, gateway, cdn dành cho nhu cầu kiến trúc tương ứng. Thay đổi signals sẽ thay đổi hồ sơ chức năng, cần xem lại trường bắt buộc và chốt lại. Agent không được tự thêm hạ tầng chỉ vì có tài nguyên trong danh mục.
2. Tra tài liệu theo mức cần thiết. Dùng context để nạp có ngân sách, guide để mở chuyên đề, topic để đối chiếu một chủ đề. Kiểm tra nguồn gốc, phiên bản thực tế và ngoại lệ trước khi áp dụng. Đường dẫn chuẩn trong tài liệu là gợi ý để xác minh, không tự tải và không thay cho quyết định dự án.
3. Với APPLY, điền reason, một ID test và đầy đủ parameters dạng chuỗi theo đúng mẫu. Giới hạn, thời gian và số kết nối có đơn vị trong tên hoặc trong mô tả đã duyệt. be-01 kế thừa method, path, timeoutMs từ API khi có. be-08 kế thừa key, limit, windowSeconds và exceeded từ quota. Mâu thuẫn phải quay lại sửa đặc tả hoặc đề xuất. Các giá trị khác vẫn cần người có chuyên môn kiểm tra ý nghĩa.
4. Với EXCLUDE, ghi lý do cụ thể, dùng test bằng EXCLUDED và parameters chỉ gồm exception có giá trị trùng reason. Cần phê duyệt cùng toàn bộ quyết định. Không được miễn kiểm soát bắt buộc của Governance. Không loại toàn bộ gói bằng ngoại lệ. Xem [hồ sơ minh họa](../../examples/backend/login-review.json). REVIEW_REQUIRED chỉ xác nhận hồ sơ có thể trình duyệt.
5. Nếu muốn bắt buộc chốt từng nhóm, đặt backend_review bằng true trong .spec/engineering.json sau khi engineering init. Mặc định chế độ này tắt để giữ luồng Engineering cũ. Tạo lại đề xuất bằng sdlc engineering template LOGIN, điền phần backend bằng nội dung review.json. Khi chế độ bật, mẫu đã có trường backend nếu có nhóm áp dụng. Dùng engineering check, record, approve qua Governance, bind rồi gate theo [trình tự Engineering](../README.md). Thay đổi review làm đổi digest của quyết định. Các bước có thao tác thay đổi ở Phase 4–6 qua bridge kiểm tra lại quyết định đã ghim. Bảo vệ registry và policy khỏi chỉnh sửa trái quyền. Đặt engineering_required trong policy khi cần cưỡng chế ngay cả lúc hồ sơ bị xóa.
6. Với quyết định có review Backend, trước thao tác write hoặc release Phase 6, chuẩn bị .spec/backend-results/ID.json theo [schema](results.schema.json). Feature observations vẫn phải đạt riêng. Mỗi nhóm APPLY cần kết quả đúng test, revision, digest quyết định, đường dẫn tệp tương đối trong repo và SHA-256 của byte tệp. Không gửi kết quả cho nhóm EXCLUDE. Dùng sdlc backend report LOGIN FILE REVISION để kiểm tra cục bộ. approval UNVERIFIED cho biết lệnh này không xác minh sổ. Gate có Governance mới kiểm tra phê duyệt. Dữ liệu MATCHED chỉ chứng minh khớp hồ sơ, host và người duyệt vẫn cần xác minh nội dung phép đo và log thật.

Ví dụ rút gọn một dòng kiểm thử trong tài liệu kết quả.

~~~json
{
  "feature": "LOGIN",
  "decision_digest": "<digest của đề xuất đã duyệt>",
  "revision": "build1",
  "results": {
    "be-08": {
      "test": "TEST-08",
      "result": "PASS",
      "file": "evidence/quota.txt",
      "sha256": "<SHA-256 của quota.txt>"
    }
  }
}
~~~

RPT-08 ghi các lựa chọn, RPT-10 ghi kết quả và digest bằng chứng, RPT-13 liên kết tài nguyên, RPT-15 nêu điểm chặn nếu bằng chứng phát hành thay đổi. Đọc lại báo cáo bằng CLI tại repo để đối chiếu hiện trạng. Giữ log và tài liệu đã lọc bí mật trong vùng truy cập phù hợp. Gói này cung cấp hướng dẫn và kiểm tra hồ sơ. Công cụ đo tải, hệ quản trị dữ liệu, broker và CI/CD thật do dự án cung cấp.

## Tra cứu 24 nhóm

| ID | Phiên bản | Hướng dẫn | Skill phụ trách |
|---|---|---|---|
| be-01 | 14.0.0 | [HTTP & Protocols](be-01.md) | sdlc-api-design |
| be-02 | 14.0.0 | [API Engineering](be-02.md) | sdlc-api-design |
| be-03 | 14.1.0 | [Authentication](be-03.md) | sdlc-security-design |
| be-04 | 14.1.0 | [Authorization](be-04.md) | sdlc-security-design |
| be-05 | 14.0.0 | [Input & Validation](be-05.md) | sdlc-logic-design |
| be-06 | 14.6.0 | [Business Logic](be-06.md) | sdlc-logic-design |
| be-07 | 14.6.0 | [Error Handling](be-07.md) | sdlc-integration-design |
| be-08 | 14.3.0 | [Rate Limit & Quota](be-08.md) | sdlc-security-design |
| be-09 | 14.3.0 | [Idempotency](be-09.md) | sdlc-reliability-design |
| be-10 | 14.2.0 | [Database Engineering](be-10.md) | sdlc-data-design |
| be-11 | 14.2.0 | [Query Optimization](be-11.md) | sdlc-data-design |
| be-12 | 14.2.0 | [Transactions](be-12.md) | sdlc-data-design |
| be-13 | 14.2.0 | [Connection Management](be-13.md) | sdlc-infrastructure-design |
| be-14 | 14.3.0 | [Caching](be-14.md) | sdlc-architecture |
| be-15 | 14.4.0 | [Async Processing](be-15.md) | sdlc-execution-planning |
| be-16 | 14.4.0 | [Event-Driven Architecture](be-16.md) | sdlc-integration-design |
| be-17 | 14.4.0 | [Real-Time Communication](be-17.md) | sdlc-integration-design |
| be-18 | 14.5.0 | [Distributed Systems](be-18.md) | sdlc-architecture |
| be-19 | 14.5.0 | [Resilience](be-19.md) | sdlc-reliability-design |
| be-20 | 14.5.0 | [Scalability](be-20.md) | sdlc-infrastructure-design |
| be-21 | 14.1.0 | [Application Security](be-21.md) | sdlc-security-verification |
| be-22 | 14.6.0 | [Observability](be-22.md) | sdlc-observability |
| be-23 | 14.6.0 | [Application Architecture](be-23.md) | sdlc-architecture |
| be-24 | 14.6.0 | [Production Readiness](be-24.md) | sdlc-release-readiness |

## Đối chiếu hình ảnh

| STT | Chủ đề | Nhóm áp dụng |
|---|---|---|
| 1 | HTTP lifecycle | be-01, be-07 |
| 2 | REST, RPC, GraphQL | be-02 |
| 3 | Auth & JWT | be-03, be-04, be-21 |
| 4 | Rate limiting | be-08 |
| 5 | Idempotency | be-09, be-12 |
| 6 | SQL vs NoSQL | be-10 |
| 7 | Indexes | be-11 |
| 8 | Transactions | be-12 |
| 9 | Connection pools | be-13 |
| 10 | Caching | be-14 |
| 11 | Load balancing | be-20, be-24 |
| 12 | Gateways & CDNs | be-20, be-01 |
| 13 | Replication | be-18, be-10 |
| 14 | Sharding | be-18, be-20 |
| 15 | CAP theorem | be-18 |
| 16 | Queues & jobs | be-15 |
| 17 | Pub/sub | be-16 |
| 18 | WebSockets & SSE | be-17 |
| 19 | Workers | be-15, be-24 |
| 20 | Outbox pattern | be-16, be-12 |
| 21 | Retries & jitter | be-19, be-09 |
| 22 | Circuit breakers | be-19 |
| 23 | Distributed locks | be-18, be-12 |
| 24 | Sagas | be-18, be-16 |
| 25 | Observability | be-22 |
| 26 | Microservices | be-23, be-19 |
| 27 | Zero downtime | be-24, be-10 |
| 28 | Security | be-21, be-04 |
| 29 | Capacity planning | be-20, be-13 |
| 30 | Real system design | be-23, be-20, be-24, be-22 |
