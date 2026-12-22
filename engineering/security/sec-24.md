# SEC-24 · Third-Party Client Security

17.4.0 · sdlc-ui-design · CTRL-24 · [SC-20](contracts/third-party.schema.json)

## Khi áp dụng

Tín hiệu analytics third-party. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Kiểm kê SDK, nguồn script, quyền truy cập và điều kiện ngừng thu thập. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Loại SDK
- Chỉ gửi sự kiện đã lọc

## Kiểm chứng

Đối chiếu sự kiện giả trước và sau thu hồi đồng ý. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-ui-design xử lý trước phát hành.
