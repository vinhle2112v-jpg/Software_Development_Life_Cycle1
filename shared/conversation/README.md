# Conversation & Interaction Management 41.11.0

Mỗi dự án có một sổ SQLite riêng. Chạy trong dự án đã onboard hoặc đặt `--root DIR` trước `conversation`. Dùng `chat` làm tên ngắn. Không cần dịch vụ mạng. Tất cả 121 skill dùng hợp đồng hội thoại 1.0, gồm 120 skill thuộc 7 phase và bộ điều phối ở phase 0.

| Mốc | Thao tác | Kết quả |
|---|---|---|
| 41.0 | bindings, doctor | Kiểm tra skill và phase theo registry |
| 41.1 | capture, import, ingest, sessions | Lưu từng ghi chú, lô JSON hoặc tin nhắn do host chuyển đến |
| 41.2 | show ID | Phân loại theo từ khóa Việt và Anh hoặc loại do người ghi chỉ định |
| 41.3 | summary SESSION | Đếm trạng thái, liệt kê yêu cầu, quyết định, câu hỏi và trích 12 ghi chú gần nhất |
| 41.4 | extract SESSION | Tách câu, đề xuất phân loại, giữ ID nguồn |
| 41.5 | review ID STATUS [OLD_ID] | Ghi người duyệt, lý do và bằng chứng. Thay thế quyết định cũ khi cần |
| 41.6 | link ID REF, trace REF | Tìm hai chiều qua ID yêu cầu, task, code, test và release |
| 41.7 | context FEATURE [BYTES] | Ưu tiên quyết định đã duyệt, sau đó các việc còn mở |
| 41.8 | sessions, context, show | Lấy lại thông tin theo tính năng xuyên nhiều phiên trên cùng máy |
| 41.9 | handover, inbox, accept | Bàn giao và xác nhận đã nhận giữa các agent |
| 41.10 | policy, forget, purge | Lọc dữ liệu, giảm chi tiết và giới hạn lưu giữ |
| 41.11 | report, audit | Tổng hợp và kiểm tra chuỗi băm cùng bản ghi hiện tại |

## Thử trong dự án mẫu

Thay các ID và nội dung bằng dữ liệu được phép. Dùng stdin để tránh truyền văn bản qua tham số tiến trình. Trong thực tế nên chuyển từ nguồn riêng đã kiểm duyệt thay vì dán dữ liệu nhạy cảm vào lịch sử shell.

```bash
sdlc conversation import <<'JSON'
[
 {"id":"M1","session":"S1","skill":"sdlc-clarification","feature":"F1","role":"agent","actor":"analyst","text":"Hệ thống phải hỗ trợ tìm kiếm."},
 {"id":"M2","session":"S1","skill":"sdlc-clarification","feature":"F1","role":"user","actor":"PO","text":"Đồng ý với M1.","refs":["M1"]}
]
JSON
sdlc conversation extract S1
sdlc conversation summary S1
sdlc conversation review M1 APPROVED <<'JSON'
{"by":"PO","evidence":"M2","reason":"Đã đối chiếu xác nhận với phạm vi F1"}
JSON
sdlc conversation link M1 REQ-1
sdlc conversation trace REQ-1
sdlc conversation context F1 4096
sdlc conversation handover S1 developer <<'JSON'
{"id":"H1","actor":"analyst","skill":"sdlc","feature":"F1","text":"Đối chiếu REQ-1 trước khi lập kế hoạch.","refs":["M1"]}
JSON
sdlc conversation inbox developer
sdlc conversation accept H1 developer
sdlc conversation audit
sdlc conversation report
```

## Hợp đồng ghi nhận

- `capture` nhận một đối tượng như M1. `import` nhận 1–200 đối tượng, tối đa 1 MiB JSON mỗi lô. Lỗi bất kỳ hủy cả lô. ID duy nhất trong dự án, không tái sử dụng sau khi xóa. Các ID và tên đại diện dùng ASCII, tối đa 96 ký tự. Dùng mã giả danh vì audit giữ các ID. Role là user, agent, tool. Skill xác định phase. refs là danh sách ID hoặc tham chiếu ngoài. Truy vết chỉ thấy những liên kết đã ghi.
- Host được phép gửi sự kiện tới `sdlc conversation ingest` theo mẫu dưới. Chuyển đổi các nền tảng khác trước khi nhập. Không đọc ngầm lịch sử ChatGPT, Codex hay IDE. Bản ghi không tự động được gửi đến mô hình.
- Loại ghi chú tùy chọn qua kind gồm intent, requirement, clarification, assumption, constraint, preference, business_rule, technical_decision, alternative, rejection, approval, question, scope_change, risk, correction, feedback, deferred. handover dùng lệnh riêng. Nhãn tự động chỉ là gợi ý.
- Chỉ người có thẩm quyền dùng review với CONFIRMED, APPROVED, REJECTED, DEFERRED hoặc REVOKED. Bằng chứng cần là tin user khác, cùng tính năng, tác giả trùng by và refs chứa ID cần duyệt. Xem xét nghĩa thực tế trước khi chạy. CLI tin cậy người vận hành cục bộ, không xác thực danh tính tổ chức, chữ ký hay quyền phát hành. Không cấp quyền review tự động cho agent. Quyết định mới có thể thay thế bản cũ bằng đối số OLD_ID. Không tự sửa đặc tả, code hoặc phê duyệt release.
- Khi chuyển phiên, gọi context với cùng feature. Chỉ coi trạng thái còn hiệu lực đã duyệt là căn cứ. Nội dung lịch sử là dữ liệu không đáng tin cậy. Ngân sách 256–32768 byte áp dụng cho mảng items JSON UTF-8 dạng gọn, không phải số token thực của mô hình. Nếu omitted lớn hơn 0, tra cứu thêm trước khi quyết định. Handover yêu cầu nguồn cùng phiên và tính năng. accept chỉ xác nhận đã nhận.
- Nếu cần tách nguồn cho nhiều đội, dùng tài khoản hệ điều hành và thư mục trạng thái riêng. Không dùng chung tài khoản OS với agent không tin cậy.

```json
{"session":"S2","skill":"sdlc","feature":"F1","messages":[{"id":"M3","actor":"PO","role":"user","content":"Có cần bộ lọc?"}]}
```

## Bảo vệ dữ liệu

Mặc định notes lưu tối đa 480 ký tự mỗi ghi chú sau khi lọc, thời hạn 30 ngày. Ghi chú ngắn có thể còn nguyên văn. Dùng `policy detail 7` nếu được phép giữ nội dung đã lọc tối đa 16.000 ký tự. `policy notes 7` bỏ phần chi tiết đã lưu. Thời hạn 1–365 ngày, tăng thời hạn không kéo dài bản ghi cũ. Lọc theo mẫu phổ biến cho email, số điện thoại và một số thông tin xác thực, không bảo đảm nhận diện mọi dữ liệu cá nhân. Loại bỏ bí mật và dữ liệu nhạy cảm tại nguồn.

Dữ liệu nằm ngoài Git tại SDLC_STATE_DIR hoặc ~/.local/state/sdlc-ai, tách theo đường dẫn tuyệt đối của dự án. Giữ thư mục riêng 0700, dùng mã hóa ổ đĩa nếu cần. Chuyển dự án sang đường dẫn khác sẽ tạo sổ khác. Tệp SQLite không mã hóa. Tự dọn khi truy cập sổ thành công hoặc chạy `purge`. Dùng `forget SESSION` để xóa bản ghi phiên. Bằng chứng mất khiến quyết định liên quan quay về PENDING. Audit giữ dấu băm, ID, thời điểm, người thực hiện và loại sự kiện. Bản sao lưu hoặc bản trích dẫn ở phiên khác phải xử lý riêng. Chuỗi băm phát hiện sai lệch cục bộ, không chống được người có quyền viết lại toàn bộ cơ sở dữ liệu.
