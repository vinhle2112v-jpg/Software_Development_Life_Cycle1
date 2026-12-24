# Vận hành theo phạm vi và tài nguyên · v10.2.0

## Thay đổi tích lũy

v10.1.0 tách ví dụ khỏi quy tắc mặc định. Chỉ dùng nghiệp vụ từ dự án, quyết định có nguồn và yêu cầu đã xác nhận. Ví dụ trong examples/ không có quyền đặt baseline, mặc định hay quyền truy cập. Tín hiệu chuyên ngành do hồ sơ Project khai báo qua risk_terms dạng danh sách chuỗi. So khớp chuỗi con, không phân biệt hoa thường. Kết quả chỉ nâng mức lên tối thiểu HIGH_ASSURANCE. Nếu không có từ khóa vẫn phải xem xét rủi ro theo nghiệp vụ thực. Dùng một thư mục Governance riêng cho từng dự án và một scope riêng cho mỗi môi trường. Core ràng buộc scope với project ID và environment từ lần chạy đầu.

v10.2.0 bổ sung [cấu hình](core/limits.json) và [runtime](core/optimize.py). 121 skill dùng chung policy. Giữ Skill Contract 2.0, Governance 1.0 và 6 Runtime Contract 1.0. Hai schema Request và Project có thêm trường tùy chọn. Cập nhật trình đọc từ chối khóa lạ. Hoàn tất hoặc đối soát các run cũ bằng gói cũ trước khi chuyển phiên bản. Dấu kiểm tra run gắn phiên bản và policy nên không tiếp tục trực tiếp phiên đang dở của v10.0.0. Sao lưu .spec/ và thay đồng bộ skills/ cùng shared/. Giữ nguyên các baseline của phase.

## Chạy thử

Từ gốc gói, dùng Python 3.10 trở lên. Các lệnh dưới đây chỉ đọc ví dụ.

```bash
S=skills/sdlc
E="$S/examples"
python3 -B "$S/sdlc.py" optimize "$E/project.json" "$E/bounded.json"
python3 -B "$S/sdlc.py" questions "$E/bounded.json" "$E/questions.json"
python3 -B "$S/sdlc.py" scope "$E/bounded.json" "$E/targets.json"
python3 -B "$S/sdlc.py" compress "$E/content.json"
python3 -B "$S/sdlc.py" delta "$E/before.json" "$E/after.json"
python3 -B "$S/sdlc.py" stop "$E/stop.json"
python3 -B "$S/examples/bench.py"
python3 -B -m unittest discover -s tests
```

## 15 cơ chế và cách áp dụng

| ID | Khi gọi | Quy tắc |
|---|---|---|
| OPT-01 | plan, optimize | Chọn một mục tiêu trước mắt. Chỉ chạy bước tạo phần thiếu. Kiểm tra từng baseline dự kiến tái sử dụng. |
| OPT-02 | optimize | D0 cho phần bỏ qua hoặc tái sử dụng, D1 tối thiểu, D2 tiêu chuẩn, D3 mở rộng, D4 kiểm soát toàn diện. Mức thấp không thay thế gate. |
| OPT-03 | scope, dispatch | Xác định targets, dependencies, related, excluded bằng ID chính xác. Việc phát hiện thêm vào backlog. Chỉ thao tác lên hai nhóm đầu trong thẩm quyền. |
| OPT-04 | dispatch | Giới hạn câu hỏi nghiên cứu, nguồn và vòng theo từng node. Dừng khi quyết định đủ căn cứ. Nếu còn thiếu, nêu bằng chứng thiếu và chuyển trạng thái chờ. |
| OPT-05 | dispatch | Mặc định chỉ gửi ID đầu vào, bật history khi cần L7. Kiểm tra quyền trước khi mở nội dung. |
| OPT-06 | compress | Chọn level 0 cho định danh, 1 cho câu đầu tối đa 200 ký tự, 2 cho mục chọn, 3 cho toàn văn. So digest với nguồn. Bản rút gọn có thể thiếu ngoại lệ. |
| OPT-07 | create, dispatch, return | Dành 10% token cho bàn giao. Phân bổ phần còn lại theo trọng số độ sâu, tính lại sau từng node. target_tokens là gợi ý. Trần còn lại, dự phòng và giới hạn Governance là ràng buộc. |
| OPT-08 | reference, dispatch | Dùng stack, số lượt còn lại và dự trù bao gồm cả lời gọi lồng nhau. Mặc định 20 lượt, sâu 5, một luồng. |
| OPT-09 | dispatch lại | Giới hạn hai lần thử lại. Cần audit RESOLVED và đầu vào khác hoặc new_evidence hữu hiệu, mới hơn lần trả trước. Chỉ đổi ID sự kiện không chứng minh có tiến triển. |
| OPT-10 | optimize | DOC-0 lưu sự kiện, DOC-1 thêm chênh lệch, DOC-2 thêm tiêu chí, DOC-3 thêm phương án, DOC-4 thêm hồ sơ tuân thủ. Giữ mọi bằng chứng mandatory. |
| OPT-11 | questions | Hỏi Q0 trước Q1, hoãn Q2, kiểm tra mặc định an toàn với Q3, tìm nguồn cho Q4. Q0 chưa giải quyết chặn quyết định liên quan. |
| OPT-12 | optimize, status | Mỗi node là một đơn vị bàn giao. Khi quá lớn, tách task theo đầu ra kiểm chứng được, gắn với scope, task ID và hạn mức cha. Giữ cursor và bằng chứng ở ranh giới. |
| OPT-13 | stop, return | Phân biệt hoàn thành, tạm dừng, chặn, chờ và đối soát. stop chỉ tư vấn. return vẫn phải qua cổng runtime và kiểm tra nghiệp vụ. |
| OPT-14 | reuse, delta | So bản đồ ID tới digest. Xác minh liên kết chịu ảnh hưởng. Chỉ tái sử dụng khi nguồn, phiên bản, actor, chính sách, đầu vào và bằng chứng phù hợp. |
| OPT-15 | benchmark, bench.py | Báo cáo riêng dự toán và số đo. Thiếu dữ liệu đo được thể hiện bằng samples bằng 0. Không cộng hai nguồn với nhau. |

## Cấu hình và sự kiện

Xem [Request mẫu](examples/bounded.json). Trong process, complexity và impact đặt độ sâu từ 1 tới 4. complexity mặc định 2. uncertainty và novelty nâng độ sâu cho khám phá, research, đặc tả và thiết kế. Profile rủi ro cao đặt mức sàn 3 hoặc 4. Ghi rõ complexity bằng 1 khi công việc nhỏ có thể đảo ngược. Quy tắc phase chuyên môn có thể yêu cầu thêm bằng chứng. Thiếu tài nguyên thì chia nhỏ hoặc trình lại, không hạ mức bắt buộc.

- limits chỉ siết giới hạn đếm và thời gian trong cấu hình. reserve_percent cho phép chọn 0–10 phần trăm dự phòng. Giới hạn một giờ tính cả thời gian chờ, kiểm tra trước dispatch và resume. Host dừng công cụ đang chạy khi quá hạn. Với mục tiêu dài ngày, dùng nhiều run và giữ chung sổ ngân sách scope. Không cấp lại phần đã tiêu khi tách.
- dispatch nhận estimate theo giao thức [Core](README.md), danh sách targets, cờ history và các số đếm depth, parallel, tools, expansions, replans, alternatives, reviews, research_rounds, research_questions, sources, questions. Host khai báo trước mọi lượt dự định dùng. Các trường đếm bổ sung mặc định 0, trừ độ sâu và số luồng là 1. Bước research, review và lập lại kế hoạch tương ứng tính ít nhất một vòng. Ngân sách câu hỏi cho từng lượt. Số công cụ, mở rộng, lập lại kế hoạch tính theo run. Các bộ đếm còn lại theo node. Dự trù toàn bộ hoạt động con trong estimate và giới hạn được cấp. Không tự tăng số dư.
- Độ sâu research D1 tới D4 có trần câu hỏi / nguồn / vòng lần lượt 2/2/1, 5/5/2, 10/10/3 và 15/15/3. Đây là giới hạn một bước. Chất lượng nguồn và quyền phê duyệt vẫn phải được xác minh. Với nghĩa vụ cần nhiều hơn, lập các bước tiếp theo có kiểm soát.
- Thêm process.mandatory dưới dạng tên check bắt buộc trên mỗi đầu ra. process.changed chứa ID thay đổi. Nếu có baseline và mục tiêu tuần tự, chuyển sang change để phân tích ảnh hưởng hoặc chỉ cung cấp lại chuỗi đã tái xác minh sau khi xử lý thay đổi.
- Dùng event có op reuse, seq 1 ngay sau create cho research hoặc feasibility chỉ đọc, một node. Gửi prior là ID run cũ, output là ID kết quả và inputs giữ đúng ID. Cần cùng actor, scope, hồ sơ, nội dung mục tiêu và policy. Host xác minh thời hạn thực tế của nguồn ngoài trước khi gửi. Không tái sử dụng tác động ngoài hoặc tự cấp lại quyền.
- return có thể nhận measured gồm tokens, calls, cost do host đo, cùng đơn vị với dự toán. Không ghi trùng usage. Dùng `benchmark ROOT ACTOR SCOPE` để tổng hợp. Nếu vượt dự toán, dừng công việc và đối soát tại host. Chỉ báo cáo số thực đã xác minh.
- Cảnh báo lần lượt tại 60%, 80%, 90%, 95%, 100% cho đánh giá lại, ngừng mở rộng, ưu tiên bắt buộc, checkpoint, dừng. Lỗi giới hạn khi dispatch trả BLOCKED và hoàn tác giao dịch. Cursor trước đó vẫn còn. Không ghi nhận hoàn tất. Dùng pause khi đang chạy và đối soát hành động chưa rõ kết quả.
- stop nhận các cờ Boolean. cancelled, unknown_effect, conflict, authority, risk, dependency, approval, input được ưu tiên. duplicate, objective, scope, sufficient chỉ có thể báo hoàn thành khi verified đúng. budget, context, time, retry, depth, stalled, low_value tương ứng dừng do tài nguyên hoặc thiếu giá trị. Xem [mẫu](examples/stop.json).

## Cách đọc số liệu

[Benchmark](examples/bench.py) tạo 40 mục giả, chọn 1 mục. JSON UTF-8 sau đóng gói lần lượt là 360 byte metadata, 376 byte trích câu đầu, 2.359 byte mục đã chọn và 80.764 byte toàn văn. Kết quả phụ thuộc dữ liệu. Kích thước này không đo token và chi phí mô hình. Context runtime dùng dự toán bảo thủ theo byte. Host phải cộng nội dung tài liệu, đầu ra, chi phí công cụ và suy luận nếu có.

Giới hạn cục bộ chỉ áp dụng cho sự kiện đi qua runtime. Host chịu trách nhiệm xác thực quyền, đối chiếu ID với tài nguyên thật, kích hoạt hook trên từng lần gọi, đo số token và buộc dừng công cụ ngoài. Việc tạo run mới, xử lý tài liệu hay tách task phức tạp vẫn cần agent hoặc host. Không có cơ chế chạy song song phân tán.
