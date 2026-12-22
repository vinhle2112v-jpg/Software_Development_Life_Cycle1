# SEC-04 · Threat Modeling

17.1.0 · sdlc-risk · CTRL-04 · [SC-04](contracts/threat-model.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Vẽ luồng dữ liệu, ranh giới tin cậy, tác nhân và hậu quả nếu thành phần mất tính toàn vẹn. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Sơ đồ luồng
- Phân tích theo tác vụ

## Kiểm chứng

Đối chiếu mọi điểm qua ranh giới với biện pháp và bằng chứng. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-risk xử lý trước phát hành.
