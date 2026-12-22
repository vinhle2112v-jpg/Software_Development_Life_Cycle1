# Các bộ chuyên môn từ v18

Mỗi bản tích lũy các bộ của bản trước. [Danh mục](catalog.json) quy định tín hiệu, phụ thuộc, skill chính, quyết định và đầu ra. [Chỉ số](topics.json) mô tả từng phép đo. Các hướng dẫn trong cùng thư mục liên kết kỹ thuật với tiêu chí kiểm tra. Tham khảo [Engineering](../README.md) và [Governance](../../shared/feature/README.md) trước khi phê duyệt.

## Cài đặt và chuyển phiên bản

Lưu snapshot mã dự án, .spec, kho Governance và wheel đang dùng. Trong môi trường Python riêng chạy python3 -m pip install --no-index dist/*.whl từ thư mục sdlc-skills. Dùng sdlc --root PROJECT update --check để xem diff rồi update và doctor. Dự án mới dùng install --agent codex --mode full. Khi đổi phiên bản, kiểm tra basis và duyệt lại nếu thay đổi. Khôi phục cả snapshot tương ứng khi quay về wheel cũ. Các lệnh sau cũng chạy bằng python3 launch.py từ thư mục gói.

~~~sh
sdlc packs catalog
sdlc packs guide architecture
sdlc packs graph examples/packs/graph.json
sdlc packs graph examples/packs/cycle.json
python3 examples/packs/demo.py
~~~

Ví dụ cycle chủ ý trả mã 2. allowed và actual là hai bảng module → danh sách module được phép và thực sự phụ thuộc. Công cụ phát hiện cạnh ngoài danh sách, lệch module và phần đồ thị còn vướng chu trình. Host cần xuất import graph theo ngôn ngữ dự án. Kết quả graph là kiểm tra riêng, không tự cấp bằng chứng cho gate.

## Đưa vào dự án

1. Research mục tiêu, chi phí, nguồn quan sát và tác động khi không đạt. Ghi nguồn, cửa sổ đo, cỡ mẫu, môi trường và ngưỡng cần người có thẩm quyền quyết định. Khi thiếu dữ liệu, để UNKNOWN.
2. Dùng Feature Specification chốt ID yêu cầu và tiêu chí nghiệm thu. Khởi tạo engineering init nếu chưa có .spec/engineering.json. Trong tệp này thêm "packs_review": true để bắt buộc các bộ phù hợp. Thêm "specialties": ["architecture"] hoặc danh sách tên bộ cần kích hoạt ngoài lựa chọn tự động. Tên packs trong profile cũ vẫn dành cho gói ngoài có digest. Các cờ security_review, frontend_review, backend_review, database_review độc lập, mặc định không bật. Cấu hình host bắt buộc feature và engineering nếu cần ngăn bỏ qua profile.
3. Dùng packs plan ID để xem lý do, waves và selected. all luôn được chọn. Mở packs guide NAME và engineering context ID SKILL LEVEL theo nhu cầu. Phạm vi được tính từ tín hiệu, nhóm đặc tả và phụ thuộc bắc cầu. Đổi phạm vi hay phiên bản sẽ thay basis.
4. Chạy packs template ID và lưu JSON. Với mỗi nhóm APPLY, điền owner, task, requirement, test, reason và limit nguyên không âm. zero cố định bằng 0, max là trần, min là sàn dương. Bps tính trên 10.000, Minor là đơn vị nhỏ nhất của tiền tệ ghi trong quyết định. EXCLUDE cần lý do, chủ sở hữu, task, requirement, test bằng EXCLUDED và limit bằng 0. Giữ ít nhất một APPLY mỗi bộ. Không loại architecture-09 và orchestration-07. Ghi lý do ngưỡng, mẫu số, môi trường, kỳ đo và cách xử lý ngoại lệ. Dùng packs check ID FILE. Đặt object vào trường packs của engineering template ID. Thực hiện engineering check, record, Governance approve, bind và gate. Giữ nguyên phê duyệt người thật.
5. Triển khai task. Adapter của dự án xuất mỗi phép đo thành [observation](observation.schema.json) có feature, revision, test, metric, value và source tham chiếu dữ liệu đã lọc. Dữ liệu giả trong demo chỉ để kiểm tra công cụ. CLI không tự chạy hạ tầng, đo tải, sàng lọc PII hoặc đánh giá chất lượng nguồn.
6. Tạo .spec/packs-results/ID.json theo [schema](results.schema.json) gồm feature, decision_digest, revision và results. Mỗi nhóm APPLY cần test, result, file tương đối trỏ observation và sha256 của byte tệp. Dùng packs report ID FILE REVISION. PASS vẫn bị chặn nếu đo vượt ngưỡng. Báo cáo riêng không xác minh phê duyệt. Bridge Phase 4–6 kiểm tra quyết định khi ghi, Phase 6 yêu cầu bằng chứng khi write hoặc release. Báo cáo chung hiển thị lý do và kết quả theo nhóm. Các gate hiện có của các bộ khác vẫn áp dụng.
7. Lưu phiên bản hồ sơ và tệp đo theo revision. Khi sai lệch, truy từ chỉ số về test, task và yêu cầu. Mở change request, cập nhật ADR, duyệt lại quyết định nếu cần, kiểm thử và ghi nhận sau triển khai.

## Danh mục theo mốc

- v18.0.0 · [Software Architecture & System Design](architecture.md) · 24 nhóm
- v19.0.0 · [Testing & Quality Engineering](testing.md) · 8 nhóm
- v20.0.0 · [DevOps & Infrastructure Engineering](devops.md) · 8 nhóm
- v21.0.0 · [Cloud & Platform Engineering](cloud.md) · 8 nhóm
- v22.0.0 · [Observability & SRE Engineering](sre.md) · 8 nhóm
- v23.0.0 · [UI/UX & Product Design Engineering](design.md) · 8 nhóm
- v24.0.0 · [Mobile Engineering](mobile.md) · 8 nhóm
- v25.0.0 · [API & Integration Engineering](api.md) · 8 nhóm
- v26.0.0 · [Distributed Systems Engineering](distributed.md) · 8 nhóm
- v27.0.0 · [AI, ML & LLM Engineering](ai.md) · 8 nhóm
- v28.0.0 · [Performance & Scalability Engineering](performance.md) · 8 nhóm
- v29.0.0 · [Maintenance & Legacy Engineering](maintenance.md) · 8 nhóm
- v30.0.0 · [Engineering Pack Orchestration & Optimization](orchestration.md) · 8 nhóm

## Điều phối v30

Dùng sdlc packs schedule ID để xem phạm vi của bốn bộ nền và các bộ chuyên môn. waves là thứ tự các bộ theo phụ thuộc kiến thức, không tự chạy task song song. Trước khi giao việc, đối chiếu quyền ghi, tài nguyên dùng chung và Task Contract. Nếu có xung đột, tách các task thành lượt nối tiếp. Dùng sdlc packs page ID để tải phần tóm tắt đầu. Với next khác null, gọi sdlc packs page ID NEXT BASIS. Nếu basis thay đổi, lập kế hoạch lại. Ước lượng bằng số byte JSON của items chia ba, làm tròn lên. Đo token thật tại host và chừa chỗ cho khung phản hồi. Không bỏ tiêu chí khi hết ngân sách. Chuyển phần còn lại sang lượt tiếp theo.

Thứ tự nghiệm thu gồm đối chiếu đặc tả, kiểm tra từng hồ sơ bật trong profile, xác minh decision và bằng chứng theo revision, sau cùng dùng gate phát hành của framework. Không dùng chỉ số tổng hợp để bù cho yêu cầu bắt buộc bị thiếu.

