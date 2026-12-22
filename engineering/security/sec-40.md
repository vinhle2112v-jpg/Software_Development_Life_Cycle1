# SEC-40 · Secure Configuration

17.8.0 · sdlc-infrastructure-design · CTRL-40 · [SC-01](contracts/profile.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt baseline phiên bản, người quản lý và cách xử lý sai lệch. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Cấu hình bất biến
- Chính sách triển khai

## Kiểm chứng

So snapshot đã lọc của môi trường với baseline. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-infrastructure-design xử lý trước phát hành.
