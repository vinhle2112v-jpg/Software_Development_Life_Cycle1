# SEC-09 · Authorization Models

17.2.0 · sdlc-security-design · CTRL-09 · [SC-06](contracts/authorization.schema.json)

## Khi áp dụng

Tín hiệu auth actors privileged. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Ánh xạ tài nguyên, hành động, thuộc tính và điều kiện từ chối theo mặc định. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- RBAC
- ABAC

## Kiểm chứng

Đối chiếu bảng quyền với kết quả kiểm thử cho từng vai trò. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-design xử lý trước phát hành.
