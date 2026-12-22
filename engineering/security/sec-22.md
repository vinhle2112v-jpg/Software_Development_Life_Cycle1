# SEC-22 · Client-Side Data Protection

17.4.0 · sdlc-ui-design · CTRL-22 · [SC-12](contracts/client.schema.json)

## Khi áp dụng

Tín hiệu web mobile. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chọn dữ liệu được giữ, thời hạn cache, điều kiện xóa khi đổi tài khoản. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Bộ nhớ tạm
- Kho nền tảng được bảo vệ

## Kiểm chứng

Xác nhận phiên sau không còn dữ liệu riêng của phiên trước. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-ui-design xử lý trước phát hành.
