# SEC-46 · Security Monitoring & Detection

17.10.0 · sdlc-observability · CTRL-46 · [SC-23](contracts/audit.schema.json)

## Khi áp dụng

Tín hiệu production monitoring. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Xác định tín hiệu, ngưỡng, người trực và thời gian phản hồi. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Theo ngưỡng
- Theo chuỗi sự kiện

## Kiểm chứng

Dùng sự kiện mô phỏng xác nhận cảnh báo đến đúng vai trò. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-observability xử lý trước phát hành.
