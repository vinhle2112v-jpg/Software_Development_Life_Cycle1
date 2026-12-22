# SEC-06 · Authentication

17.2.0 · sdlc-security-design · CTRL-06 · [SC-05](contracts/authentication.schema.json)

## Khi áp dụng

Tín hiệu auth. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chọn phương thức theo mức đảm bảo và khả năng tiếp cận, quy định khi cần xác thực lại. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Passkey
- Dịch vụ danh tính

## Kiểm chứng

Đối chiếu trạng thái thành công, thất bại, hủy với đặc tả. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
