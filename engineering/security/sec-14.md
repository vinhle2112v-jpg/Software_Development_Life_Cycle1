# SEC-14 · Token Management

17.3.0 · sdlc-security-design · CTRL-14 · [SC-08](contracts/token.schema.json)

## Khi áp dụng

Tín hiệu token sso. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt phạm vi, hạn dùng, bên phát hành và nơi nhận, xử lý thu hồi theo SDK chuẩn. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Token tham chiếu
- Token được xác minh bởi thư viện

## Kiểm chứng

Kiểm tra bằng fixture hợp lệ và đã hết hạn, không lưu token thật. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
