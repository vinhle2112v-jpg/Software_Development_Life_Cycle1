# Observability & SRE Engineering · v22.0.0

Chọn chỉ số gắn trải nghiệm thực, phạm vi đo, cửa sổ và người trực.

**Chủ trì** — sdlc-observability

**Kích hoạt** — production monitoring

**Phụ thuộc** — testing

**Bằng chứng** — SLI đã lọc, dashboard, runbook và timeline sự cố

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## sre-01 · Service indicators

Chốt tử số, mẫu số, ngoại lệ và nguồn tín hiệu cho hành trình quan trọng.

Nghiệm thu khi unmeasuredJourneys bằng 0.

## sre-02 · Objectives

Đo tỷ lệ sự kiện tốt trên cửa sổ đã duyệt, xử lý riêng khi không có mẫu.

Nghiệm thu khi availabilityBps đạt tối thiểu ngưỡng duyệt.

## sre-03 · Error budgets

Tính phần ngân sách lỗi đã dùng và điều kiện tạm hoãn phát hành.

Nghiệm thu khi budgetConsumedBps không vượt ngưỡng duyệt.

## sre-04 · Structured logs

Dùng sự kiện giả kiểm tra che dữ liệu, thời gian giữ và giới hạn truy cập.

Nghiệm thu khi sensitiveLogEvents bằng 0.

## sre-05 · Distributed traces

Đo tỷ lệ liên kết xuyên dịch vụ và kiểm tra propagation qua queue.

Nghiệm thu khi brokenTraceLinks không vượt ngưỡng duyệt.

## sre-06 · Metrics

Hạn chế nhãn cardinality cao, gắn cảnh báo chi phí và theo dõi số chuỗi.

Nghiệm thu khi activeSeries không vượt ngưỡng duyệt.

## sre-07 · Alerting

Gửi cảnh báo giả tới tuyến trực thử, xác nhận đúng người và runbook.

Nghiệm thu khi unroutedAlerts bằng 0.

## sre-08 · Incident review

Lưu mốc phát hiện đến phục hồi và đếm hành động sau sự cố quá hạn.

Nghiệm thu khi overdueActions không vượt ngưỡng duyệt.
