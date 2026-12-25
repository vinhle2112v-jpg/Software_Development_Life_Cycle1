# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** thực thể thuộc một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-data-design` cho trường và quy tắc đã duyệt, `sdlc feature check ID` cho phần còn thiếu.
- **Dùng ở:** bước 1 và 3, để tên trường khớp đặc tả. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có chuẩn đặt tên, kiểu khóa hoặc cách ghi thời gian.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-data-design`, lấy chuẩn đã duyệt và phiên bản.
- **Dùng ở:** bước 2 và 3, trước khi tự chọn kiểu dữ liệu. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** có gửi trùng, truy vấn chậm, giao dịch dài hoặc thiếu kết nối.
- **Lấy gì:** [gửi trùng](../../engineering/backend/be-09.md), [tối ưu truy vấn](../../engineering/backend/be-11.md), [giao dịch](../../engineering/backend/be-12.md) hoặc [kết nối](../../engineering/backend/be-13.md).
- **Dùng ở:** bước 5 và 6, lấy phần Kiểm chứng làm ca thử đồng thời.

## Frontend Engineering 15.7

- **Khi nào:** ứng dụng lưu dữ liệu ở trình duyệt hoặc hoạt động khi mất mạng.
- **Lấy gì:** cách lưu và đồng bộ trong [Caching & Storage](../../engineering/frontend/fe-07.md).
- **Dùng ở:** bước 3, để biết bản nào là dữ liệu gốc khi hai nơi lệch nhau.

## Database Engineering 16.8

- **Khi nào:** cần đi sâu một chủ đề về dữ liệu.
- **Lấy gì:** [ràng buộc](../../engineering/database/db-08.md), [chỉ mục](../../engineering/database/db-12.md), [đồng thời](../../engineering/database/db-17.md), [migration](../../engineering/database/db-26.md) hoặc nhóm khác trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 4 đến 9, mỗi lần mở một nhóm.

## Security & Privacy 17.12

- **Khi nào:** bảng có dữ liệu cá nhân, bí mật hoặc nhiều khách hàng dùng chung.
- **Lấy gì:** [phân loại dữ liệu](../../engineering/security/sec-25.md), [giữ và xóa](../../engineering/security/sec-33.md) trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** bước 3 và 7, cho từng trường và từng bản sao.

## Bộ chuyên môn v44.47.0

- **Khi nào:** dữ liệu nằm ở nhiều dịch vụ, hoặc phải giữ khớp giữa hai nơi ghi.
- **Lấy gì:** tiêu chí về nhất quán và đối soát trong [Distributed Systems](../../engineering/packs/distributed.md).
- **Dùng ở:** bước 6, khi một giao dịch không bao được hết các nơi ghi.

## Hội thoại 1.0

- **Khi nào:** cần biết ai đã chốt thời hạn giữ hoặc nghĩa của một trường.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng quyết định đã duyệt.
- **Dùng ở:** bước 3 và 7. Không suy ra thời hạn giữ từ thói quen.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** chưa rõ dự án dùng database, ORM hoặc công cụ migration nào.
- **Lấy gì:** `sdlc advice profile sdlc-data-design` cho công nghệ, `sdlc memory recall` cho sự cố migration cũ.
- **Dùng ở:** bước 2 và 8. Viết migration theo công cụ dự án đang dùng.
