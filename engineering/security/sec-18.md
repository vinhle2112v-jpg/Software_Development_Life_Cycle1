# SEC-18 · API Security

17.4.0 · sdlc-api-design · CTRL-18 · [SC-11](contracts/api.schema.json)

## Khi áp dụng

Tín hiệu api external. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt quyền theo operation, giới hạn tài nguyên và danh sách trường công khai. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Gateway và dịch vụ
- Chính sách tại dịch vụ

## Kiểm chứng

So response mẫu theo vai trò với danh sách được phép. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-api-design xử lý trước phát hành.
