# SEC-17 · Input Validation & Output Encoding

17.4.0 · sdlc-api-design · CTRL-17 · [SC-11](contracts/api.schema.json)

## Khi áp dụng

Tín hiệu input api web. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Đặc tả kiểu, đơn vị, chuẩn hóa và biểu diễn an toàn theo ngữ cảnh đầu ra. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Schema dùng chung
- Adapter theo giao thức

## Kiểm chứng

Đối chiếu ca biên, rỗng và sai kiểu với contract. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-api-design xử lý trước phát hành.
