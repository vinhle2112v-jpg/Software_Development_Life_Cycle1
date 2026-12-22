# SEC-34 · Data Residency & Transfer

17.7.0 · sdlc-data-design · CTRL-34 · [SC-21](contracts/compliance.schema.json)

## Khi áp dụng

Tín hiệu cross-border. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Ghi khu vực xử lý, sao lưu, hỗ trợ từ xa và căn cứ chuyển dữ liệu. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Lưu theo vùng
- Chuyển theo căn cứ đã duyệt

## Kiểm chứng

Đối chiếu vị trí tài nguyên và bên nhận với phạm vi duyệt. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
