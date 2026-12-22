# SEC-25 · Data Classification & Handling

17.5.0 · sdlc-data-design · CTRL-25 · [SC-02](contracts/asset.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Phân loại tài sản D0 công khai đến D4 hạn chế đặc biệt, ghi người sở hữu và nơi lưu. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Nhãn từng trường
- Nhãn cao nhất của tập

## Kiểm chứng

Đối chiếu trường nhạy cảm với bản sao, log và export. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-data-design xử lý trước phát hành.
