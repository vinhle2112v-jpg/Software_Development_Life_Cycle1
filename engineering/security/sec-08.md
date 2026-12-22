# SEC-08 · Federation & SSO

17.2.0 · sdlc-security-design · CTRL-08 · [SC-05](contracts/authentication.schema.json)

## Khi áp dụng

Tín hiệu sso. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt nhà cung cấp, danh tính ổn định và phạm vi claim tối thiểu bằng SDK được duyệt. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- OIDC
- SAML

## Kiểm chứng

So cấu hình issuer và audience với metadata được duyệt. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
