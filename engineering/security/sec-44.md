# SEC-44 · Security Testing & Verification

17.9.0 · sdlc-security-verification · CTRL-44 · [SC-22](contracts/verification.schema.json)

## Khi áp dụng

Tín hiệu all. all áp dụng cho mọi chức năng khi bật review. Ghi tài sản và tác nhân chịu ảnh hưởng.

## Quyết định

Gắn kiểm soát bắt buộc với test, phạm vi, người kiểm tra và bằng chứng theo revision. So sánh các lựa chọn theo rủi ro còn lại, khả năng vận hành và ảnh hưởng người dùng.

- Kiểm thử tự động
- Xem xét có biên nhận

## Kiểm chứng

Kiểm tra ca thiếu kết quả, thất bại, sai revision và bằng chứng cũ. Chốt kết quả mong đợi trước khi thực hiện. Lưu test ID, revision và bằng chứng đã lọc. Khi thiếu dữ liệu, giữ UNKNOWN và giao cho sdlc-security-verification xử lý trước phát hành.
