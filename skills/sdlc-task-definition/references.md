# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** cần biết task phải phủ trường, quy tắc và test nào của tính năng.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-task-definition` cho phạm vi và phép kiểm, `sdlc feature trace ID` cho liên kết. Lệnh trace báo `incomplete draft` cho tới khi hồ sơ tính năng được điền đủ.
- **Dùng ở:** bước 3 và 5. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** task phải theo chuẩn mã nguồn hoặc quyết định kỹ thuật đã duyệt.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-task-definition`, lấy ID và phiên bản của chuẩn.
- **Dùng ở:** bước 3, trường `constraints`. Dẫn ID thay vì chép cả tài liệu. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** task sửa service, API, hàng đợi hoặc tác vụ nền.
- **Lấy gì:** phần Cần tránh và Kiểm chứng của nhóm phù hợp trong [Backend Pack](../../engineering/backend/README.md).
- **Dùng ở:** `constraints` và `verification`.

## Frontend Engineering 15.7

- **Khi nào:** task sửa màn hình hoặc thành phần giao diện.
- **Lấy gì:** trạng thái và kích thước màn hình phải kiểm tra trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** `verification` và `done`. Tách task giao diện khỏi task đổi API khi có thể kiểm tra riêng.

## Database Engineering 16.8

- **Khi nào:** task đổi schema, di chuyển dữ liệu hoặc sửa truy vấn quan trọng.
- **Lấy gì:** nhóm migration và phục hồi trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** `resources` để tránh hai migration chạy cùng lúc, và `checkpoint.rollback`.

## Security & Privacy 17.12

- **Khi nào:** task chạm đăng nhập, phân quyền, bí mật hoặc dữ liệu cá nhân.
- **Lấy gì:** kiểm soát áp dụng trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** `constraints`, phép kiểm từ chối và `escalate`. Không ghi giá trị bí mật vào task.

## Bộ chuyên môn v44.47.0

- **Khi nào:** task có mục tiêu về hiệu năng, triển khai hoặc hạ tầng.
- **Lấy gì:** cách đo trong đúng một pack của [danh mục](../../engineering/packs/README.md).
- **Dùng ở:** `verification.expected`, với ngưỡng lấy từ thiết kế đã duyệt.

## Hội thoại 1.0

- **Khi nào:** nhận việc dở từ agent hoặc phiên khác.
- **Lấy gì:** `sdlc conversation context ID 4096` cho quyết định và việc còn mở.
- **Dùng ở:** bước 3 và `escalate`. Nội dung chưa duyệt chỉ là câu hỏi, không phải yêu cầu.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** cần biết công nghệ và lệnh kiểm tra dự án đang dùng.
- **Lấy gì:** `sdlc advice profile sdlc-task-definition` cho công nghệ, `sdlc memory recall` cho lưu ý cũ.
- **Dùng ở:** bước 4. Đối chiếu lại với mã nguồn hiện tại.
