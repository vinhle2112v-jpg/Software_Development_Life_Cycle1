# SEC-41 · Secure Coding Standards

17.9.0 · sdlc-security-verification · CTRL-41 · [SC-22](contracts/verification.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Chọn quy chuẩn theo ngôn ngữ và framework, xác định quy tắc bắt buộc khi review. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Lint theo policy
- Review có checklist

## Kiểm chứng

Gắn kết quả review với commit và phiên bản quy tắc. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-verification xử lý trước phát hành.
