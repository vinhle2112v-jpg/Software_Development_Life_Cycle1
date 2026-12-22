# SEC-07 · Multi-Factor Authentication

17.2.0 · sdlc-security-design · CTRL-07 · [SC-05](contracts/authentication.schema.json)

## Khi áp dụng

Tín hiệu mfa privileged. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Định nghĩa nhóm bắt buộc, đăng ký thiết bị, yếu tố dự phòng và điều kiện thay thế. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Xác thực phần cứng
- Ứng dụng xác thực

## Kiểm chứng

Xác minh tác vụ đặc quyền chờ đủ yếu tố. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
