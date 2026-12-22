# SEC-27 · Key Management

17.5.0 · sdlc-data-design · CTRL-27 · [SC-14](contracts/cryptography.schema.json)

## Khi áp dụng

Tín hiệu keys sensitive-data. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Xác định dịch vụ giữ khóa, phân quyền sử dụng và trách nhiệm khi luân chuyển. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- KMS
- HSM được quản lý

## Kiểm chứng

Diễn tập thay tham chiếu khóa trong lab và xác nhận đọc dữ liệu cũ theo chính sách. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
