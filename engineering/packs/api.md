# API & Integration Engineering · v25.0.0

Định nghĩa consumer, operation, phiên bản, quyền, trạng thái lỗi và chiến lược tương thích.

**Chủ trì** — sdlc-api-design

**Kích hoạt** — api external

**Phụ thuộc** — testing

**Bằng chứng** — Schema máy đọc được, contract test và biên bản tương thích

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## api-01 · Protocol choice

Chọn giao thức theo kiểu tương tác, khả năng cache và nhu cầu streaming.

Nghiệm thu khi unownedOperations bằng 0.

## api-02 · Schema design

Đối chiếu request, response, đơn vị và nullability với schema đã duyệt.

Nghiệm thu khi schemaMismatches bằng 0.

## api-03 · Error semantics

Chuẩn hóa mã lỗi, trace ID và hướng xử lý mà không tiết lộ nội bộ.

Nghiệm thu khi undocumentedErrors bằng 0.

## api-04 · Pagination

Kiểm tra thứ tự ổn định và cursor khi tập dữ liệu có thay đổi.

Nghiệm thu khi missingOrDuplicateRows bằng 0.

## api-05 · Idempotency

Thử yêu cầu lặp trong fixture và xác nhận chỉ có một tác dụng đã chốt.

Nghiệm thu khi duplicatedEffects bằng 0.

## api-06 · Compatibility

So snapshot API với phiên bản còn hỗ trợ và chạy consumer cũ.

Nghiệm thu khi breakingChanges bằng 0.

## api-07 · Provider integration

Đo thời gian chờ tổng, ngân sách thử lại và đường suy giảm.

Nghiệm thu khi dependencyTimeoutMs không vượt ngưỡng duyệt.

## api-08 · Webhooks

Đối chiếu ID nhận, xử lý và biên nhận khi thông báo trùng hoặc đến muộn.

Nghiệm thu khi unreconciledEvents bằng 0.
