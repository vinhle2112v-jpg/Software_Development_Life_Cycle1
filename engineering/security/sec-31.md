# SEC-31 · Consent & Preference Management

17.6.0 · sdlc-data-design · CTRL-31 · [SC-18](contracts/consent.schema.json)

## Khi áp dụng

Tín hiệu consent analytics. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Ghi phiên bản thông báo, mục đích và thời điểm lựa chọn khi căn cứ yêu cầu đồng ý. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Theo mục đích
- Theo nhóm lựa chọn

## Kiểm chứng

Thử rút đồng ý và kiểm tra tác vụ phụ thuộc ngừng theo chính sách. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
