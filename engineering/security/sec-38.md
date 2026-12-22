# SEC-38 · Secrets Management

17.8.0 · sdlc-infrastructure-design · CTRL-38 · [SC-15](contracts/secrets.schema.json)

## Khi áp dụng

Tín hiệu credentials keys production external. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chỉ giữ ID tham chiếu, quy định cấp, thay và thu hồi bí mật theo môi trường. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Vault
- Danh tính dịch vụ

## Kiểm chứng

Xác nhận artifact và báo cáo chỉ chứa tham chiếu. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-infrastructure-design xử lý trước phát hành.
