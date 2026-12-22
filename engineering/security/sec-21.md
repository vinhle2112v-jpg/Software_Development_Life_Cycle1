# SEC-21 · Browser Security

17.4.0 · sdlc-ui-design · CTRL-21 · [SC-12](contracts/client.schema.json)

## Khi áp dụng

Tín hiệu web. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt nguồn được phép, chính sách header, cookie và giới hạn nhúng. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Cấu hình tại edge
- Cấu hình tại ứng dụng

## Kiểm chứng

So header trong môi trường thử với danh sách nguồn được duyệt. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-ui-design xử lý trước phát hành.
