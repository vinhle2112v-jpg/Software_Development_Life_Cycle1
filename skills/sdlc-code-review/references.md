# Tra cứu theo chủ đề

Mở đúng một mục khi diff chạm lĩnh vực tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** diff thuộc một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`. Người review thường chỉ đọc hồ sơ có sẵn.
- **Lấy gì:** `sdlc feature context ID sdlc-code-review` cho yêu cầu và tiêu chí, `sdlc feature trace ID` cho liên kết với test. Nếu trace báo `incomplete draft`, hồ sơ chưa điền đủ, hãy ghi đó là phần chưa đối chiếu được.
- **Dùng ở:** bước 2, trước khi đọc code. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** không rõ một cách viết là lỗi hay là chuẩn riêng của dự án.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-code-review`, lấy chuẩn đã duyệt.
- **Dùng ở:** bước 7. Không báo lỗi theo sở thích khi chuẩn dự án cho phép. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** diff đổi API, kiểm tra đầu vào, thử lại, giao dịch hoặc tác vụ nền.
- **Lấy gì:** phần Cần tránh và Kiểm chứng của nhóm phù hợp trong [Backend Pack](../../engineering/backend/README.md).
- **Dùng ở:** bước 4, làm danh sách tình huống để thử.

## Frontend Engineering 15.7

- **Khi nào:** diff đổi giao diện, trạng thái phía trình duyệt hoặc cách gọi API.
- **Lấy gì:** nhóm trạng thái, khả năng truy cập và hiệu năng trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** bước 4. Kiểm tra lúc tải, trống, lỗi, bấm hai lần và dùng bàn phím.

## Database Engineering 16.8

- **Khi nào:** diff có migration, truy vấn mới hoặc đổi cách ghi dữ liệu.
- **Lấy gì:** nhóm migration, chỉ mục và giao dịch trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 4 và 5. Xét dữ liệu cũ, khóa bảng, hoàn tác và phiên bản code cũ còn chạy.

## Security & Privacy 17.12

- **Khi nào:** diff chạm đăng nhập, quyền, đầu vào từ ngoài, tệp tải lên, bí mật hoặc nhật ký.
- **Lấy gì:** kiểm soát tương ứng trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** bước 3 và 4. Rủi ro cao thì yêu cầu thêm sdlc-security-verification.

## Bộ chuyên môn v44.47.0

- **Khi nào:** diff đổi kiến trúc, pipeline, hạ tầng hoặc đường chạy cần hiệu năng.
- **Lấy gì:** chỉ số và cách đo trong đúng một pack của [danh mục](../../engineering/packs/README.md).
- **Dùng ở:** bước 4 và 7. Không báo lỗi hiệu năng khi chưa có số đo hoặc lập luận về quy mô.

## Hội thoại 1.0

- **Khi nào:** code khác thiết kế nhưng có thể đã được đồng ý.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng quyết định đã duyệt.
- **Dùng ở:** bước 7. Không thấy phê duyệt thì ghi thành câu hỏi hoặc lỗi phạm vi.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** vùng code này từng có sự cố hoặc lỗi lặp lại.
- **Lấy gì:** `sdlc memory recall` cho lưu ý cũ, `sdlc advice profile sdlc-code-review` cho công nghệ đang dùng.
- **Dùng ở:** bước 4, để thử lại tình huống từng hỏng. Phải kiểm tra trên code hiện tại.
