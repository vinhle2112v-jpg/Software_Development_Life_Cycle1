# SEC-43 · Build & Supply Chain Security

17.9.0 · sdlc-security-verification · CTRL-43 · [SC-22](contracts/verification.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Gắn nguồn, SBOM, công cụ build và danh tính bên tạo artifact. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Build cô lập
- Dịch vụ build được duyệt

## Kiểm chứng

Đối chiếu digest phát hành với bản dựng đã kiểm tra. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-verification xử lý trước phát hành.
