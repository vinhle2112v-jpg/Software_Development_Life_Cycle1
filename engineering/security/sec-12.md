# SEC-12 · Privileged Access Management

17.2.0 · sdlc-security-design · CTRL-12 · [SC-06](contracts/authorization.schema.json)

## Khi áp dụng

Tín hiệu privileged. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Tách người yêu cầu, người duyệt và người thực thi quyền nhạy cảm. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Quyền theo ca
- Quyền theo yêu cầu

## Kiểm chứng

Đối chiếu nhật ký cấp quyền với thời hạn và phê duyệt. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
