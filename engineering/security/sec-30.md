# SEC-30 · Purpose & Data Minimization

17.6.0 · sdlc-data-design · CTRL-30 · [SC-17](contracts/purpose.schema.json)

## Khi áp dụng

Tín hiệu personal. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Gắn từng trường với mục đích đã duyệt và đánh giá khả năng bỏ thu thập. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Bỏ trường
- Thu muộn hơn

## Kiểm chứng

Xác minh luồng chính vẫn hoạt động khi bỏ dữ liệu tùy chọn. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
