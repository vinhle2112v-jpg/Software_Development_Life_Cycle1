# Ghi nhớ theo dự án và tư vấn công nghệ 43.23.0

## Bắt đầu với Codex CLI trong Ubuntu

Dùng [trình cài Windows](../../INSTALL-WSL.md) mới, mở Ubuntu và vào gốc Git của dự án. Nếu chưa có .spec/project.json, chạy `sdlc onboard LOCAL` với mã phạm vi của bạn. Với wrapper cũ, kiểm tra `sdlc update --dry-run` trước khi update.

```bash
sdlc version
sdlc doctor
sdlc memory enable
codex
```

Trong Codex chạy `/hooks`, kiểm tra plugin sdlc-framework và chỉ tin cậy định nghĩa đã xem. Kiểm tra `command -v sdlc` trỏ đúng môi trường người dùng, không đặt thư mục dự án lên đầu PATH. Có thể cần mở phiên mới sau khi duyệt hoặc cập nhật plugin. Nếu không thấy hook, kiểm tra phiên bản CLI, chính sách quản trị và plugin đang bật. [Hợp đồng Codex](https://developers.openai.com/codex/hooks/).

Gửi một câu thử không chứa dữ liệu nhạy cảm, đợi phản hồi cuối. Mở phiên tiếp theo. Trong terminal cùng dự án chạy:

```bash
sdlc memory health
sdlc memory digest
sdlc memory recall
sdlc conversation audit
```

observed_turn chỉ cho biết đã thấy hai loại sự kiện gửi và trả lời. Đối chiếu thời điểm last, ID và digest để kiểm tra đúng phiên. missing liệt kê cả sự kiện tùy chọn chưa phát sinh. Nếu hook lỗi, xem cảnh báo của Codex. Không kết luận hook đã hoạt động chỉ từ doctor.

### Phạm vi và bảo mật

- Chỉ bật sau khi được phép ghi lời nhắn người dùng và phản hồi cuối. Mặc định PROJECT, skill sdlc, task GENERAL. Chuyển phạm vi bằng `sdlc memory focus AUTH sdlc-clarification TASK-1 4096`. Cấu hình chung cho các terminal của cùng dự án. Hook giữ phạm vi của lượt gửi trong tối đa 24 giờ. Feature không được suy đoán từ câu mơ hồ.
- `sdlc memory preference vi` hoặc en là tùy chọn ngôn ngữ chung duy nhất giữa dự án đã bật. Dùng off để bỏ. `sdlc memory disable` ngừng ghi và truy xuất tự động tại dự án, không xóa lịch sử. Dùng `sdlc conversation forget SESSION` để xóa nội dung phiên và `sdlc conversation policy notes 7` để rút ngắn thời hạn. [Chi tiết lưu trữ và giới hạn lọc](../conversation/README.md). Không nhập bí mật. Các công cụ khác và Codex có thể có lịch sử riêng.
- Sự kiện có thể bị bỏ lỡ khi máy tắt đột ngột, host không hỗ trợ hook hoặc CLI chưa được tin cậy. Không đọc file transcript, suy luận nội bộ, tham số hay kết quả công cụ. Không thu thập ChatGPT web. Ghi chú mặc định 480 ký tự. Không dùng để lưu bản ghi pháp lý nguyên văn.
- Tin chưa duyệt chỉ được đưa vào context bằng ID, loại và trạng thái. Phiên mới tra cứu bằng `sdlc conversation show ID`. Nội dung đã duyệt có bằng chứng được trích tối đa 300 ký tự, vẫn phải xử lý như dữ liệu. Không tự chuyển đề xuất thành đặc tả. SessionStart, UserPromptSubmit và SubagentStart trả additionalContext. Sau compact, lượt gửi tiếp theo nạp lại. Không nhúng lời nhắc vào trường không được hỗ trợ.
- Thư mục trạng thái mặc định ~/.local/state/sdlc-ai, bên ngoài Git. Bảo vệ theo tài khoản hệ điều hành. Dùng thư mục khác nhau cho người không cùng quyền. Không mã hóa SQLite. Sau khi chuyển hay tạo lại thư mục dự án cần kiểm tra và bật lại. Sổ hội thoại v41 dựa trên đường dẫn tuyệt đối, dọn dữ liệu trước khi tái dùng đường dẫn cho dự án khác.

## Các mốc v42

| Mốc | Cơ chế và cách kiểm tra |
|---|---|
| 42.0–2 | Runtime cục bộ, plugin hooks/hooks.json, tìm .spec/project.json gần nhất, dừng ở Git lồng nhau |
| 42.3–5 | Thu prompt và phản hồi cuối, chống trùng theo phiên, lượt, sự kiện và agent. Khi thiếu turn_id dùng dấu băm nội dung. Tự phân loại theo quy tắc v41, dùng conversation extract SESSION để xem từng câu |
| 42.6–7 | Cập nhật chỉ mục từng tin, digest trích ba ghi chú gần nhất và đếm theo loại. Ngôn ngữ, dự án, phase từ skill, feature, task, phiên |
| 42.8–10 | Xếp theo duyệt, task, phase, từ chung, phiên và thời điểm. Tối đa 12 mục. PreCompact và PostCompact ghi checkpoint |
| 42.11–12 | Ghi phản hồi agent phụ, chuyển tiếp tham chiếu qua hook và bàn giao có xác nhận bằng conversation handover/inbox/accept. Worker WSL ghi mốc và lấy ID khi resume, vẫn kiểm tra quota và workspace trước khi viết. Không tự tiếp quản phiên tương tác ngoài worker |
| 42.13–15 | Opt-in, lọc, chọn 512–16384 byte cho mảng trí nhớ JSON gọn, chưa tính hướng dẫn bao ngoài và ngôn ngữ. Không gọi mô hình phụ. Theo dõi sự kiện qua health |
| 42.16–17 | Nâng cấp cùng plugin, kiểm tra lại /hooks, test_runtime43.py và báo cáo nghiệm thu |

## Tư vấn công nghệ

```bash
sdlc advice profile sdlc-clarification
sdlc advice catalog backend
sdlc advice research backend
sdlc advice clarify <<'JSON'
{"items":[{"topic":"budget"},{"topic":"backend"},{"topic":"format","local":true,"reversible":true}],"facts":{"budget":"đã có trong kế hoạch"}}
JSON
```

Quy trình cho agent:

1. Đọc đặc tả, quyết định còn hiệu lực, memory recall, profile và Engineering Pack. Chuyển những điều đã rõ vào facts. Chỉ hỏi câu chưa có câu trả lời, có ảnh hưởng thật đến lựa chọn và thuộc quyền người dùng. Với L3, tự nghiên cứu trước khi trình duyệt. L4 luôn cần đúng người có thẩm quyền.
2. Dùng danh mục gợi ý, giữ khả năng không bổ sung dịch vụ. Thu thập tài liệu chính thức, phiên bản hỗ trợ, giấy phép, lỗ hổng đã công bố, chi phí và kết quả thử trên workload tương đương. Không suy diễn điểm số khi thiếu dữ liệu. Lưu bằng chứng đã lọc trong dự án và đưa đường dẫn tương đối vào evidence. CLI không tự tải nguồn, chạy benchmark hay xác thực tính đúng của đánh giá.
3. Xem [mẫu đầu vào giả lập](demo.json). Tạo tệp riêng phù hợp dự án. Mỗi tiêu chí dùng cùng thang 0–10 và trọng số tổng 100. TCO cùng tiền tệ bằng setup + monthly × months + migration. Chỉ khai báo checks là true nếu có căn cứ. Đưa điều kiện bổ sung vào gates, giới hạn chi phí vào budget, giới hạn số đo vào max_metrics, thiếu câu trả lời vào questions. Mỗi đề xuất phải có owner và refs.
4. Chạy `sdlc advice evaluate < evaluation.json`, xem winner, comparison, rationale, cost, bằng chứng, điều kiện xem lại và rủi ro. Khi đủ căn cứ, `sdlc advice propose < evaluation.json` tạo hồ sơ REVIEW. Sao chép digest từ kết quả. Dùng `sdlc advice impact ADR-1` trước khi thay đổi.
5. Chỉ người có thẩm quyền chạy lệnh dưới với lựa chọn đã đối chiếu. CLI tin cậy người dùng hệ điều hành. Trường by là xác nhận cục bộ, không có dịch vụ xác thực danh tính. Không tự cấp quyền phê duyệt, phát hành hay triển khai.

```bash
sdlc advice approve ADR-1 DIGEST <<'JSON'
{"by":"PO","confirm":"A","reason":"Đã kiểm tra bằng chứng và chấp nhận đánh đổi"}
JSON
sdlc advice check ADR-1
sdlc advice history
sdlc advice report
```

Ví dụ demo chỉ dùng cho thử nghiệm trong dự án tạm. Tạo measure.txt với dữ liệu giả, sửa ngày evidence thành ngày thử và dùng demo.json thay evaluation.json. Không áp dụng số liệu A/B vào dự án thật. Có thể xuất check ra JSON để chia sẻ sau rà soát. Báo cáo report phản ánh trạng thái đã ghi. Luôn chạy check để phát hiện thay đổi mới. Với ADR thay thế phải khai báo replaces trong đề xuất và replace khi duyệt. Mỗi nhóm có một lựa chọn khóa trên mỗi dự án. Không tự thay đổi nguồn hay kiến trúc đã chốt.

## Các mốc v43

| Mốc | Cách đánh giá |
|---|---|
| 43.0–2 | clarify phân loại L0 tra cứu, L1 cục bộ, L2 ghi lý do, L3 trình khuyến nghị, L4 chủ sở hữu |
| 43.3–5 | profile đọc manifest phổ biến ở gốc và thư mục tầng đầu quy định trong advice.py. catalog gồm 36 nhóm, có thể nhập thêm ứng viên khi đánh giá |
| 43.6–8 | research trả checklist và domain. Nguồn có ngày, tệp, URL hoặc local, nhận định và SHA-256. Kiểm tra requires, conflicts, compatibility |
| 43.9–11 | Ma trận có trọng số, phân tích TCO, budget, scalability, benchmark và giới hạn |
| 43.12–14 | Loại ứng viên thiếu checks bảo mật, giấy phép, compliance, nguồn trên 365 ngày, hết hỗ trợ hoặc hết hỗ trợ trong kỳ mà chưa có kế hoạch nâng cấp. rolling cần chủ động kiểm tra |
| 43.15–17 | Đối chiếu số đo PoC được cung cấp. Giải thích theo tiêu chí, chặn hòa điểm, dịch vụ mới đánh dấu new_service cần có need |
| 43.18–20 | ADR lưu ngoài Git. Digest ràng buộc đề xuất, điểm, bằng chứng và manifest. Khóa, đối chiếu drift, thay thế và truy vấn ảnh hưởng |
| 43.21–23 | Liên kết nhóm với domain Engineering Pack và skill, recheck chỉ ra skill liên quan. Đối chiếu điều kiện tương thích do người đánh giá cung cấp. Báo cáo, lịch sử và mô phỏng |
