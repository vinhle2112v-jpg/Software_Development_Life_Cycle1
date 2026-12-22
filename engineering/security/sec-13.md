# SEC-13 · Session Management

17.3.0 · sdlc-security-design · CTRL-13 · [SC-07](contracts/session.schema.json)

## Khi áp dụng

Tín hiệu auth session. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Phân biệt thời hạn tuyệt đối, thời gian nghỉ và thời gian giữ bản ghi audit. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Phiên máy chủ
- Dịch vụ phiên

## Kiểm chứng

Dùng đồng hồ giả kiểm tra biên hết hạn và logout. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
