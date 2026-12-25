# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** quyết định chỉ ảnh hưởng một tính năng.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-architecture-decision` cho mức rủi ro và yêu cầu liên quan.
- **Dùng ở:** bước 1 và 3, để ghi đúng phạm vi. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** nghi ngờ đã có quyết định hoặc chuẩn cùng chủ đề.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-architecture-decision`, tìm ADR còn hiệu lực.
- **Dùng ở:** bước 2, trước khi viết bản mới. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** các lựa chọn khác nhau về xử lý phía server.
- **Lấy gì:** phần Ma trận lựa chọn của nhóm phù hợp trong [Backend Pack](../../engineering/backend/README.md).
- **Dùng ở:** bước 4 và 5, để không bỏ sót lựa chọn phổ biến.

## Frontend Engineering 15.7

- **Khi nào:** quyết định về cách render, trạng thái hoặc thư viện giao diện.
- **Lấy gì:** phần lựa chọn của nhóm phù hợp trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** bước 5, thêm tiêu chí về thiết bị và tốc độ tải.

## Database Engineering 16.8

- **Khi nào:** chọn loại database, mô hình dữ liệu hoặc chiến lược nhân bản.
- **Lấy gì:** [chọn database](../../engineering/database/db-01.md) trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 6, vì chuyển dữ liệu thường là phần khó đảo ngược nhất.

## Security & Privacy 17.12

- **Khi nào:** lựa chọn đưa dữ liệu ra ngoài hoặc đổi cách xác thực.
- **Lấy gì:** [đánh giá rủi ro](../../engineering/security/sec-03.md) trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** bước 5 và 9, xác định thêm người phải duyệt.

## Bộ chuyên môn v44.47.0

- **Khi nào:** cần so mẫu kiến trúc hoặc chi phí vận hành.
- **Lấy gì:** mục 19, 20 và 23 trong [Architecture](../../engineering/packs/architecture.md).
- **Dùng ở:** bước 5 và 8. Số chi phí phải theo bảng giá hiện hành.

## Hội thoại 1.0

- **Khi nào:** lý do nằm trong trao đổi trước đây.
- **Lấy gì:** `sdlc conversation context ID 4096`, phân biệt ý kiến với quyết định đã duyệt.
- **Dùng ở:** bước 3 và 5, ghi rõ ai nêu lý do nào.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** cần kiểm tra một ADR trước khi dựa vào nó.
- **Lấy gì:** `sdlc memory recall` để tìm ID, `sdlc advice profile sdlc-architecture-decision` cho công nghệ đang dùng.
- **Dùng ở:** bước 2 và 8, xem dấu hiệu xem lại của bản cũ đã xảy ra chưa.
