# SEC-19 · Abuse Prevention

17.4.0 · sdlc-api-design · CTRL-19 · [SC-11](contracts/api.schema.json)

## Khi áp dụng

Tín hiệu public quota api. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chọn khóa giới hạn, cửa sổ, ngân sách và cách phản hồi khi quá tải. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Quota cố định
- Cửa sổ trượt

## Kiểm chứng

Mô phỏng bộ đếm tại ngưỡng bằng đồng hồ giả. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-api-design xử lý trước phát hành.
