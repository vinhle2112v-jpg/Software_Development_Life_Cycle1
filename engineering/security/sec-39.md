# SEC-39 · Environment Isolation

17.8.0 · sdlc-infrastructure-design · CTRL-39 · [SC-01](contracts/profile.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Tách tài khoản, dữ liệu, quyền ghi và cấu hình giữa các môi trường. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Tài khoản tách biệt
- Không gian cách ly

## Kiểm chứng

Đối chiếu định danh môi trường với quyền và bộ dữ liệu thử. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-infrastructure-design xử lý trước phát hành.
