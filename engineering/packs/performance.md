# Performance & Scalability Engineering · v28.0.0

Ghi môi trường, phân bố tải, kích thước tập mẫu và SLO trước khi đo.

**Chủ trì** — sdlc-performance-optimization

**Kích hoạt** — scale performance

**Phụ thuộc** — sre

**Bằng chứng** — Bản ghi lab theo phân vị, cấu hình, tải và kết quả đối chiếu

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## performance-01 · Workload modeling

Lấy phân bố tác vụ, tỷ lệ đọc ghi, mức đồng thời và dữ liệu đã lọc.

Nghiệm thu khi unrepresentedFlows không vượt ngưỡng duyệt.

## performance-02 · Latency

Tính p95 từ mẫu cùng hành trình, tách cache nóng lạnh và ghi số lỗi.

Nghiệm thu khi p95Ms không vượt ngưỡng duyệt.

## performance-03 · Throughput

Đo mức duy trì trong ngân sách độ trễ và lỗi, không dùng giá trị đỉnh tức thời.

Nghiệm thu khi requestsPerSecond đạt tối thiểu ngưỡng duyệt.

## performance-04 · Resource efficiency

Quan sát mức dùng nhớ theo chu kỳ tải dài, so sau khi tải giảm.

Nghiệm thu khi peakMemoryMiB không vượt ngưỡng duyệt.

## performance-05 · Frontend budgets

Đo bundle chuyển qua mạng theo route và kiểm tra tài nguyên chặn hiển thị.

Nghiệm thu khi bundleKiB không vượt ngưỡng duyệt.

## performance-06 · Database budgets

So số truy vấn mỗi hành động khi tăng số phần tử và đối chiếu execution plan.

Nghiệm thu khi queriesPerAction không vượt ngưỡng duyệt.

## performance-07 · Elasticity

Đo thời gian từ tín hiệu tới năng lực phục vụ thực trong lab có giới hạn.

Nghiệm thu khi scaleOutSeconds không vượt ngưỡng duyệt.

## performance-08 · Regression

So với baseline cùng cấu hình, kiểm tra độ nhiễu và lưu lý do chấp nhận thay đổi.

Nghiệm thu khi latencyIncreaseBps không vượt ngưỡng duyệt.
