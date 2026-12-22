# SEC-36 · Third-Party Data Processing

17.7.0 · sdlc-data-design · CTRL-36 · [SC-20](contracts/third-party.schema.json)

## Khi áp dụng

Tín hiệu external third-party analytics ai-processing. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Giới hạn dữ liệu gửi, thời gian giữ, nhà thầu phụ và trách nhiệm kết thúc hợp đồng. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Xử lý tại chỗ
- Nhà cung cấp đã duyệt

## Kiểm chứng

So mẫu payload đã lọc với phụ lục xử lý được duyệt. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
