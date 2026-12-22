# SEC-23 · UI & Interaction Security

17.4.0 · sdlc-ui-design · CTRL-23 · [SC-12](contracts/client.schema.json)

## Khi áp dụng

Tín hiệu ui web. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Xác định bước xác nhận cho thao tác nhạy cảm và thông báo lỗi không lộ dữ liệu. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Xác nhận lại
- Xác thực bổ sung

## Kiểm chứng

Kiểm tra hủy thao tác và điều hướng bằng bàn phím. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-ui-design xử lý trước phát hành.
