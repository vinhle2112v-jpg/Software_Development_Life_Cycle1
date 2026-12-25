# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** tích hợp phục vụ một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-integration-design` cho dữ liệu và mức rủi ro, `sdlc feature check ID` cho phần còn thiếu.
- **Dùng ở:** bước 1, để biết hỏng thì mất gì. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có chuẩn chung về gọi dịch vụ ngoài.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-integration-design`, lấy hạn chờ và cách thử lại đã duyệt.
- **Dùng ở:** bước 4 và 6. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** cần thử lại, ngắt mạch, hàng đợi hoặc event.
- **Lấy gì:** [chịu lỗi](../../engineering/backend/be-19.md), [xử lý nền](../../engineering/backend/be-15.md) hoặc [event](../../engineering/backend/be-16.md).
- **Dùng ở:** bước 5 và 6, lấy phần Kiểm chứng để giả lập lỗi.

## Frontend Engineering 15.7

- **Khi nào:** trình duyệt gọi thẳng dịch vụ ngoài hoặc nhúng mã của họ.
- **Lấy gì:** [mạng phía client](../../engineering/frontend/fe-06.md) và [mã bên thứ ba](../../engineering/security/sec-24.md).
- **Dùng ở:** bước 8, phần người dùng thấy khi mã nhúng không tải được.

## Database Engineering 16.8

- **Khi nào:** đồng bộ dữ liệu theo lô hoặc giữ hai nơi khớp nhau.
- **Lấy gì:** [mẫu dữ liệu phân tán](../../engineering/database/db-20.md) và [chất lượng dữ liệu](../../engineering/database/db-29.md).
- **Dùng ở:** bước 3 và 7, chọn bản gốc và cách phát hiện lệch.

## Security & Privacy 17.12

- **Khi nào:** gửi dữ liệu cá nhân ra ngoài hoặc giữ khóa của nhà cung cấp.
- **Lấy gì:** [xử lý bởi bên thứ ba](../../engineering/security/sec-36.md) và [quản lý bí mật](../../engineering/security/sec-38.md).
- **Dùng ở:** ITG-04 và bước 9, trước khi gọi thật lần đầu.

## Bộ chuyên môn v44.47.0

- **Khi nào:** cần tiêu chí cho webhook, thứ tự hoặc thao tác bù.
- **Lấy gì:** mục 07 và 08 trong [API & Integration](../../engineering/packs/api.md), hoặc [Distributed Systems](../../engineering/packs/distributed.md).
- **Dùng ở:** bước 6 và 7, chuyển thành ca nghiệm thu.

## Hội thoại 1.0

- **Khi nào:** cần biết ai đã đồng ý với nhà cung cấp, chi phí hoặc dữ liệu gửi đi.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng quyết định đã duyệt.
- **Dùng ở:** bước 2 và ITG-04. Lời hứa của nhân viên bán hàng không phải tài liệu.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** nhà cung cấp này từng gây sự cố.
- **Lấy gì:** `sdlc memory recall` cho sự cố cũ, `sdlc advice profile sdlc-integration-design` cho thư viện đang dùng.
- **Dùng ở:** bước 6, thêm lại đúng tình huống từng hỏng.
