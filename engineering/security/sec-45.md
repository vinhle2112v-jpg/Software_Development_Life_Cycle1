# SEC-45 · Security Logging & Audit

17.10.0 · sdlc-observability · CTRL-45 · [SC-23](contracts/audit.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Ghi tác nhân, hành động, kết quả và trace ID. Loại bí mật và giới hạn quyền đọc. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Log tập trung
- Sổ theo dịch vụ

## Kiểm chứng

So nhật ký thử với danh sách trường được phép và chính sách lưu. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-observability xử lý trước phát hành.
