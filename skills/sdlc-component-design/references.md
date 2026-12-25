# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** component phục vụ một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-component-design` cho hành vi cần có, `sdlc feature trace ID` cho liên kết. Nếu trace báo `incomplete draft`, hồ sơ chưa điền đủ.
- **Dùng ở:** bước 1 và 9, để mỗi file trỏ về một hành vi. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có cách tổ chức thư mục hoặc mẫu code được duyệt.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-component-design`, lấy chuẩn và phiên bản.
- **Dùng ở:** bước 2 và 4. Theo chuẩn dự án kể cả khi khác ví dụ. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** nghiệp vụ đang nằm lẫn trong controller hoặc câu SQL.
- **Lấy gì:** [tách nghiệp vụ](../../engineering/backend/be-06.md) và [kiến trúc ứng dụng](../../engineering/backend/be-23.md).
- **Dùng ở:** bước 4, khi quyết định phần nào chuyển ra ngoài.

## Frontend Engineering 15.7

- **Khi nào:** chia component giao diện hoặc nơi giữ trạng thái.
- **Lấy gì:** [kiến trúc frontend](../../engineering/frontend/fe-08.md) và [quản lý trạng thái](../../engineering/frontend/fe-05.md).
- **Dùng ở:** bước 4 và 6, cho component có trạng thái riêng.

## Database Engineering 16.8

- **Khi nào:** interface bao quanh truy cập dữ liệu hoặc ORM.
- **Lấy gì:** [truy cập dữ liệu](../../engineering/database/db-14.md) trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 6, chốt giao dịch bắt đầu và kết thúc ở đâu.

## Security & Privacy 17.12

- **Khi nào:** component quyết định ai được làm gì.
- **Lấy gì:** [quyền trên tài nguyên](../../engineering/security/sec-11.md) trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** CMP-03, để người gọi là tham số bắt buộc của interface.

## Bộ chuyên môn v44.47.0

- **Khi nào:** cần kiểm tra phụ thuộc hoặc chọn mẫu thiết kế.
- **Lấy gì:** mục 03, 06 và 09 trong [Architecture](../../engineering/packs/architecture.md).
- **Dùng ở:** bước 7, đưa danh sách phụ thuộc vào CI.

## Hội thoại 1.0

- **Khi nào:** không hiểu vì sao mã nguồn hiện tại được chia như vậy.
- **Lấy gì:** `sdlc conversation context ID 4096` để tìm quyết định đã duyệt.
- **Dùng ở:** bước 2, trước khi kết luận cách chia cũ là sai.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** cần biết lệnh kiểm tra và công cụ dự án đang có.
- **Lấy gì:** `sdlc advice profile sdlc-component-design` cho công cụ, `sdlc memory recall` cho lưu ý cũ.
- **Dùng ở:** bước 7 và 9. Dùng công cụ kiểm tra phụ thuộc có sẵn trước.
