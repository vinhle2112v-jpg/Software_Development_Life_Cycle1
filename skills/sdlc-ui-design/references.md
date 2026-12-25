# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** màn hình thuộc một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-ui-design` cho trường, quyền và tiêu chí, `sdlc feature check ID` cho phần còn thiếu.
- **Dùng ở:** bước 1 và 6, để không bỏ sót trạng thái theo quyền. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có design system hoặc chuẩn giao diện được duyệt.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-ui-design`, lấy nguồn và phiên bản.
- **Dùng ở:** bước 2 và UID-01. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** giao diện phụ thuộc thao tác lâu hoặc có thể thất bại một phần.
- **Lấy gì:** [xử lý nền](../../engineering/backend/be-15.md) và [lỗi](../../engineering/backend/be-07.md).
- **Dùng ở:** bước 6, để biết lúc nào chỉ được nói là đang xử lý.

## Frontend Engineering 15.7

- **Khi nào:** cần đi sâu một chủ đề về giao diện.
- **Lấy gì:** [khả năng tiếp cận](../../engineering/frontend/fe-10.md), [design system](../../engineering/frontend/fe-16.md), [co giãn](../../engineering/frontend/fe-17.md), [form](../../engineering/frontend/fe-18.md) hoặc nhóm khác trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** bước 5 đến 9, mỗi lần mở một nhóm.

## Database Engineering 16.8

- **Khi nào:** bảng hoặc danh sách hiển thị nhiều dữ liệu.
- **Lấy gì:** giới hạn, thứ tự và cách phân trang trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 7, khi chọn giữa trang, cuộn và bộ lọc.

## Security & Privacy 17.12

- **Khi nào:** màn hình hiện dữ liệu cá nhân hoặc thao tác khó hoàn tác.
- **Lấy gì:** [an toàn giao diện](../../engineering/security/sec-23.md) và [che dữ liệu](../../engineering/security/sec-28.md).
- **Dùng ở:** bước 4 và 6, cho bước xác nhận và phần bị che.

## Bộ chuyên môn v44.47.0

- **Khi nào:** cần tiêu chí nghiệm thu cho thiết kế.
- **Lấy gì:** đúng một mục trong [UI/UX](../../engineering/packs/design.md) hoặc [Mobile](../../engineering/packs/mobile.md).
- **Dùng ở:** bước 9 và khi viết AC cho giao diện.

## Hội thoại 1.0

- **Khi nào:** cần biết sở thích hoặc phản hồi trước đây về giao diện.
- **Lấy gì:** `sdlc conversation context ID 4096`, phân biệt sở thích với yêu cầu đã duyệt.
- **Dùng ở:** bước 3, làm căn cứ cho hướng thị giác.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** chưa rõ dự án dùng thư viện component nào.
- **Lấy gì:** `sdlc advice profile sdlc-ui-design` cho công nghệ, `sdlc memory recall` cho lưu ý cũ.
- **Dùng ở:** bước 2 và 5. Kiểm tra lại trong mã nguồn.
