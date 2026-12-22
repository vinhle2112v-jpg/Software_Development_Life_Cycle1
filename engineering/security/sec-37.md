# SEC-37 · Infrastructure Security

17.8.0 · sdlc-infrastructure-design · CTRL-37 · [SC-01](contracts/profile.schema.json)

## Khi áp dụng

Tín hiệu production public. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Lập sơ đồ kết nối được phép, phân vùng và danh tính dịch vụ. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Mạng riêng
- Cổng truy cập quản lý

## Kiểm chứng

So cấu hình triển khai đã xuất với danh sách kết nối cần thiết. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-infrastructure-design xử lý trước phát hành.
