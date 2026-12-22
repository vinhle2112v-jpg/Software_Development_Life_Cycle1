# SEC-15 · Credential Protection

17.3.0 · sdlc-security-design · CTRL-15 · [SC-09](contracts/credential.schema.json)

## Khi áp dụng

Tín hiệu credentials. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Tách bí mật khỏi log, dùng dịch vụ danh tính hoặc thư viện lưu mật khẩu được duyệt. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Nhà cung cấp danh tính
- Thư viện chuẩn

## Kiểm chứng

Rà hồ sơ cấu hình và log với giá trị giả. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
