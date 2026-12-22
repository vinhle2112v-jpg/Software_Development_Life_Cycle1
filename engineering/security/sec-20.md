# SEC-20 · File & Content Security

17.4.0 · sdlc-api-design · CTRL-20 · [SC-11](contracts/api.schema.json)

## Khi áp dụng

Tín hiệu file-upload. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Khoanh vùng lưu trữ, giới hạn dung lượng, quyền nhận tệp và trạng thái chờ kiểm duyệt. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Kho cách ly
- Dịch vụ xử lý riêng

## Kiểm chứng

Xác minh tệp giả chưa duyệt không được công khai. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-api-design xử lý trước phát hành.
