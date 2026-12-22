# SEC-29 · Personal Data Inventory

17.6.0 · sdlc-data-design · CTRL-29 · [SC-16](contracts/personal-data.schema.json)

## Khi áp dụng

Tín hiệu personal. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Kiểm kê trường, nguồn, nơi nhận, bản sao và chủ thể liên quan. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Theo trường
- Theo luồng xử lý

## Kiểm chứng

Đối chiếu inventory với Data Contract, SDK, dữ liệu dẫn xuất. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
