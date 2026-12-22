# SEC-33 · Data Retention & Deletion

17.7.0 · sdlc-data-design · CTRL-33 · [SC-19](contracts/retention.schema.json)

## Khi áp dụng

Tín hiệu personal storage. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt thời điểm bắt đầu tính hạn, xóa, legal hold và xử lý sau restore. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Xóa theo lịch
- Ẩn danh được xác nhận

## Kiểm chứng

Đối chiếu dữ liệu hết hạn ở kho chính, cache và bản sao lab. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
