# Testing & Quality Engineering · v19.0.0

Phân tầng theo rủi ro và mức cô lập, chốt điều kiện đạt trước khi viết test.

**Chủ trì** — sdlc-test-design

**Kích hoạt** — all

**Phụ thuộc** — architecture

**Bằng chứng** — Ma trận requirement–test, kết quả CI và bộ dữ liệu giả

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## testing-01 · Test strategy

Ghép từng tiêu chí nghiệm thu với test ID, cấp kiểm thử và chủ xử lý.

Nghiệm thu khi unmappedRequirements bằng 0.

## testing-02 · Unit & property tests

Xác định bất biến và giá trị biên, lưu seed và ca nhỏ nhất tái hiện lỗi.

Nghiệm thu khi failedUnitCases bằng 0.

## testing-03 · Integration fixtures

Dựng dữ liệu riêng từng ca và xác minh dọn sạch sau lỗi hoặc thử lại.

Nghiệm thu khi leakedFixtures bằng 0.

## testing-04 · Contract tests

Chạy consumer và provider với cùng schema và ca cũ, đối chiếu lỗi mong đợi.

Nghiệm thu khi failedContracts bằng 0.

## testing-05 · End-to-end

Ưu tiên đường đi quan trọng và nhánh từ chối. Lưu trace đã lọc.

Nghiệm thu khi failedCriticalJourneys bằng 0.

## testing-06 · Regression management

Gắn mỗi lỗi đã sửa với ca hồi quy, đối chiếu phiên bản trước và sau.

Nghiệm thu khi escapedDefects không vượt ngưỡng duyệt.

## testing-07 · Flaky tests

Giữ kết quả lần chạy đầu, đo tỷ lệ không ổn định theo 10.000 lượt và giao chủ xử lý.

Nghiệm thu khi flakyBps không vượt ngưỡng duyệt.

## testing-08 · Quality acceptance

Đếm tiêu chí có bằng chứng đạt trên tổng phạm vi, giữ riêng những ca bị bỏ qua.

Nghiệm thu khi verifiedCriteriaBps đạt tối thiểu ngưỡng duyệt.
