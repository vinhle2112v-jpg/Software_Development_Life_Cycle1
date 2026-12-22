# SEC-16 · Account Recovery & Revocation

17.3.0 · sdlc-security-design · CTRL-16 · [SC-10](contracts/recovery.schema.json)

## Khi áp dụng

Tín hiệu auth recovery. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chốt cách xác nhận chủ tài khoản, thông báo khôi phục và phiên phải thu hồi. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Tự phục hồi
- Hỗ trợ có kiểm tra

## Kiểm chứng

Xác nhận luồng hoàn tất không giữ quyền cũ ngoài chính sách. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
