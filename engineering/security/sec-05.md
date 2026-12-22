# SEC-05 · Identity Management

17.2.0 · sdlc-security-design · CTRL-05 · [SC-02](contracts/asset.schema.json)

## Khi áp dụng

Tín hiệu auth. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt nguồn danh tính và quy trình tạo, khóa, rời tổ chức, xóa tài khoản. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Thư mục tập trung
- Tài khoản cục bộ

## Kiểm chứng

Kiểm tra tài khoản nghỉ việc mất quyền trong hạn. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
