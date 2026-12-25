# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** tính năng đã đăng ký, cần biết quy tắc và tiêu chí nào chưa có phép thử.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-acceptance` cho tiêu chí đang có, `sdlc feature check ID` cho phần thiếu.
- **Dùng ở:** bước 1 và 7. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án có chuẩn chất lượng đã duyệt mà AC phải tuân theo.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-acceptance`, lấy ngưỡng và phiên bản chuẩn.
- **Dùng ở:** ACP-04, làm nguồn cho ngưỡng. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** hành vi có gửi trùng, hết thời gian chờ, xử lý nền hoặc lỗi từ hệ thống khác.
- **Lấy gì:** phần Kiểm chứng của nhóm phù hợp trong [Backend Pack](../../engineering/backend/README.md).
- **Dùng ở:** bước 3 và 4, để thêm ca lỗi và điều không được đổi.

## Frontend Engineering 15.7

- **Khi nào:** AC mô tả điều người dùng thấy hoặc thao tác trên giao diện.
- **Lấy gì:** trạng thái tải, trống, lỗi, bàn phím và kích thước màn hình trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** bước 3 và 5, phần accessibility và UAT.

## Database Engineering 16.8

- **Khi nào:** cần chứng minh dữ liệu còn nguyên, không trùng hoặc khôi phục được.
- **Lấy gì:** nhóm giao dịch, chất lượng và phục hồi trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 4 và các tính chất luôn đúng.

## Security & Privacy 17.12

- **Khi nào:** yêu cầu có quyền truy cập hoặc dữ liệu cá nhân.
- **Lấy gì:** ca truy cập trái phép trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** ACP-03. Kiểm tra cả gọi thẳng API, không chỉ nút bị ẩn trên giao diện.

## Bộ chuyên môn v44.47.0

- **Khi nào:** có cam kết về hiệu năng, độ sẵn sàng hoặc giới hạn API.
- **Lấy gì:** cách đo trong [Performance](../../engineering/packs/performance.md), [Testing](../../engineering/packs/testing.md) hoặc pack phù hợp trong [danh mục](../../engineering/packs/README.md).
- **Dùng ở:** ACP-04. Lấy cách đo, còn ngưỡng phải do chủ sản phẩm duyệt.

## Hội thoại 1.0

- **Khi nào:** cần tìm ví dụ thật hoặc kết quả mà chủ sản phẩm từng xác nhận.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng mục đã duyệt.
- **Dùng ở:** bước 2, làm dữ liệu cho ca chính sau khi bỏ thông tin cá nhân.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** tính năng tương tự từng bị lỗi hoặc bị từ chối khi nghiệm thu.
- **Lấy gì:** `sdlc memory recall` để tìm lại trường hợp cũ.
- **Dùng ở:** bước 6, để bổ sung ca có thể lọt. Đối chiếu hồ sơ gốc trước khi dùng.
