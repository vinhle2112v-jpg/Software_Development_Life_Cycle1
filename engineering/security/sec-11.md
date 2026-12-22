# SEC-11 · Resource Ownership

17.2.0 · sdlc-security-design · CTRL-11 · [SC-06](contracts/authorization.schema.json)

## Khi áp dụng

Tín hiệu multi-tenant auth. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Gắn chủ sở hữu và phạm vi tổ chức với truy vấn, cache và công việc nền. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Phạm vi hàng
- Kho riêng

## Kiểm chứng

Dùng hai tenant giả lập xác nhận dữ liệu được cách ly. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
