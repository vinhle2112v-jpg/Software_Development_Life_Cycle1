# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** cần biết tính năng nào sẽ đi qua phần đang thiết kế.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-architecture` cho hành vi và mức rủi ro, `sdlc feature check ID` cho phần còn thiếu.
- **Dùng ở:** bước 2 và 7, chọn luồng chính để đi thử. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có chuẩn kiến trúc hoặc quyết định đang có hiệu lực.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-architecture`, lấy ID và phiên bản.
- **Dùng ở:** bước 6, để không đề xuất trái quyết định đã duyệt. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** các phần nói chuyện qua mạng hoặc dùng chung cache.
- **Lấy gì:** [hệ thống phân tán](../../engineering/backend/be-18.md), [chịu lỗi](../../engineering/backend/be-19.md) hoặc [kiến trúc ứng dụng](../../engineering/backend/be-23.md).
- **Dùng ở:** ARC-03 và bước 7, khi mô tả luồng lỗi.

## Frontend Engineering 15.7

- **Khi nào:** phải chọn cách hiển thị trang hoặc chia ứng dụng web.
- **Lấy gì:** [cách render](../../engineering/frontend/fe-03.md) và [kiến trúc frontend](../../engineering/frontend/fe-08.md).
- **Dùng ở:** bước 3 và 4, phần chạy trên trình duyệt.

## Database Engineering 16.8

- **Khi nào:** cần ước lượng dung lượng hoặc xem xét nhiều nơi lưu dữ liệu.
- **Lấy gì:** [dung lượng và chi phí](../../engineering/database/db-30.md) trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 5 và 6, kiểm tra một database có đủ không.

## Security & Privacy 17.12

- **Khi nào:** dữ liệu đi qua ranh giới tin cậy hoặc ra ngoài tổ chức.
- **Lấy gì:** [mô hình đe dọa](../../engineering/security/sec-04.md) trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** bước 3, cho từng mũi tên cắt qua ranh giới.

## Bộ chuyên môn v44.47.0

- **Khi nào:** cần tiêu chí nghiệm thu cho một khía cạnh kiến trúc.
- **Lấy gì:** đúng một mục trong [Architecture](../../engineering/packs/architecture.md).
- **Dùng ở:** bước 8 và 9. Chỉ số trong pack chỉ dùng khi đo được.

## Hội thoại 1.0

- **Khi nào:** có người từng đề xuất hoặc bác bỏ một cách chia.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng quyết định đã duyệt.
- **Dùng ở:** bước 6, ghi lý do cũ vào phương án tương ứng.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** muốn biết hệ thống từng gặp giới hạn hoặc sự cố nào.
- **Lấy gì:** `sdlc memory recall` cho sự cố cũ, `sdlc advice profile sdlc-architecture` cho công nghệ đang dùng.
- **Dùng ở:** bước 2, để tìm yêu cầu thật sự quyết định kiến trúc.
