# SEC-28 · Data Masking & Pseudonymization

17.5.0 · sdlc-data-design · CTRL-28 · [SC-13](contracts/data-protection.schema.json)

## Khi áp dụng

Tín hiệu personal. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Giảm dữ liệu nhận diện trong export, telemetry và môi trường thử. Ghi ai có quyền liên kết lại. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Loại bỏ trường
- Mã tham chiếu

## Kiểm chứng

So đầu ra với mẫu giả định danh, kiểm tra phạm vi che. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
