# SEC-42 · Dependency Security

17.9.0 · sdlc-security-verification · CTRL-42 · [SC-22](contracts/verification.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Ghi nguồn, giấy phép, phiên bản ghim và thông báo bảo mật liên quan. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Danh sách cho phép
- Phê duyệt từng thay đổi

## Kiểm chứng

So lockfile và bản kê đã duyệt với thay đổi thực tế. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-verification xử lý trước phát hành.
