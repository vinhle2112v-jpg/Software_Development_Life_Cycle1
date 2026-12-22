# SEC-10 · Permission Management

17.2.0 · sdlc-security-design · CTRL-10 · [SC-06](contracts/authorization.schema.json)

## Khi áp dụng

Tín hiệu auth privileged. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Định nghĩa quyền theo thao tác và trường, giới hạn thời gian cấp quyền. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Cấp theo vai trò
- Cấp có thời hạn

## Kiểm chứng

Xác nhận thu hồi quyền có hiệu lực cả ở API. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
