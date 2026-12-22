# Distributed Systems Engineering · v26.0.0

Xác định bất biến, quyền ghi, thứ tự và mô hình lỗi trước khi tách dịch vụ.

**Chủ trì** — sdlc-reliability-design

**Kích hoạt** — distributed saga outbox shard replica

**Phụ thuộc** — api, sre

**Bằng chứng** — Sơ đồ message, timeline lab, kết quả đối soát và khôi phục

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## distributed-01 · Consistency

Chốt luồng cần đọc sau ghi và giới hạn trễ cho từng nguồn.

Nghiệm thu khi stalenessMs không vượt ngưỡng duyệt.

## distributed-02 · Partition tolerance

Mô phỏng phân vùng bằng bộ giả lập, kiểm tra phần hệ thống được phép tiếp tục.

Nghiệm thu khi invariantViolations bằng 0.

## distributed-03 · Messaging

Chốt thời điểm ack, lưu bền và kiểm tra khởi động lại consumer.

Nghiệm thu khi lostMessages bằng 0.

## distributed-04 · Ordering

Xác định khóa thứ tự và kiểm tra hành vi khi sự kiện đến đảo thứ tự.

Nghiệm thu khi outOfOrderEffects bằng 0.

## distributed-05 · Outbox & deduplication

Kiểm tra phát lại sau commit và đối chiếu ID xử lý.

Nghiệm thu khi duplicateEffects bằng 0.

## distributed-06 · Saga compensation

Mô phỏng dừng từng bước, chạy lại bù và xác nhận trạng thái kết thúc.

Nghiệm thu khi orphanOperations bằng 0.

## distributed-07 · Backpressure

Thử consumer chậm trên lab, đo tuổi hàng đợi và điều kiện giảm tải.

Nghiệm thu khi queueAgeMs không vượt ngưỡng duyệt.

## distributed-08 · Reconciliation

Đối chiếu bản ghi nguồn và đích theo checkpoint và ID nghiệp vụ.

Nghiệm thu khi unmatchedRecords bằng 0.
