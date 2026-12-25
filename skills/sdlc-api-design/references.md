# Tra cứu theo chủ đề

Mở đúng một mục khi gặp dấu hiệu tương ứng. Các lệnh cần dự án đã khởi tạo bằng `sdlc init SCOPE`. ID là mã tính năng, ví dụ LEAVE.

## Feature Contract 1.0

- **Khi nào:** API phục vụ một tính năng đã đăng ký.
- **Chuẩn bị:** `sdlc feature init`, rồi `sdlc feature add ID MODULE KIND low|standard|high [TÍN HIỆU...]`.
- **Lấy gì:** `sdlc feature context ID sdlc-api-design` cho trường vào ra đã duyệt, `sdlc feature check ID` cho phần còn thiếu.
- **Dùng ở:** bước 1 và 4, để mỗi operation trỏ về một yêu cầu. Xem [quy trình chức năng](../../shared/feature/README.md).

## Engineering Knowledge 1.0

- **Khi nào:** dự án đã có chuẩn đặt tên, dạng lỗi hoặc phân trang.
- **Chuẩn bị:** đã đăng ký tính năng, chạy `sdlc engineering init`.
- **Lấy gì:** `sdlc engineering context ID sdlc-api-design`, lấy chuẩn đã duyệt và phiên bản.
- **Dùng ở:** bước 2, trước khi áp dụng gợi ý trong decisions.md. Xem [hướng dẫn kỹ thuật](../../engineering/README.md).

## Backend Engineering 14.6

- **Khi nào:** operation ghi dữ liệu, xử lý lâu hoặc có thể bị gửi lại.
- **Lấy gì:** [API](../../engineering/backend/be-02.md), [lỗi](../../engineering/backend/be-07.md), [gửi trùng](../../engineering/backend/be-09.md) hoặc nhóm khác trong [Backend Pack](../../engineering/backend/README.md).
- **Dùng ở:** bước 6 và 7, lấy phần Kiểm chứng làm ca thử cho hợp đồng.

## Frontend Engineering 15.7

- **Khi nào:** bên gọi là giao diện web.
- **Lấy gì:** cách màn hình tải, hủy, thử lại và hiện lỗi từng trường trong [Frontend Pack](../../engineering/frontend/README.md).
- **Dùng ở:** bước 1 và 6, để lỗi trả về đủ cho màn hình hiển thị đúng chỗ.

## Database Engineering 16.8

- **Khi nào:** trường trong API lấy từ dữ liệu lưu trữ, hoặc cần phân trang trên bảng lớn.
- **Lấy gì:** quy tắc trường dùng chung và chỉ mục trong [Database Pack](../../engineering/database/README.md).
- **Dùng ở:** bước 5 và 7, kiểm tra kiểu, đơn vị, null và chỉ mục khớp thứ tự sắp xếp.

## Security & Privacy 17.12

- **Khi nào:** API mở ra ngoài, trả dữ liệu cá nhân hoặc có nhiều vai trò.
- **Lấy gì:** kiểm soát về API, đầu vào và phân quyền trong [Security và Privacy](../../engineering/security/README.md).
- **Dùng ở:** APD-02 và APD-04, cho từng tài nguyên và từng trường trả về.

## Bộ chuyên môn v44.47.0

- **Khi nào:** có webhook, nhà cung cấp ngoài hoặc nhiều phiên bản cùng chạy.
- **Lấy gì:** tiêu chí nghiệm thu trong [API & Integration](../../engineering/packs/api.md).
- **Dùng ở:** bước 9 và contract test. Chỉ số trong pack cần nguồn đo thật.

## Hội thoại 1.0

- **Khi nào:** cần biết bên gọi đã được hứa trường hoặc hành vi nào.
- **Lấy gì:** `sdlc conversation context ID 4096`, chỉ dùng quyết định đã duyệt.
- **Dùng ở:** bước 1 và 9, khi xác định ai bị ảnh hưởng bởi thay đổi.

## Bộ nhớ và tư vấn kỹ thuật

- **Khi nào:** chưa rõ dự án dùng framework hoặc công cụ kiểm tra hợp đồng nào.
- **Lấy gì:** `sdlc advice profile sdlc-api-design` cho công nghệ, `sdlc memory recall` cho quyết định cũ.
- **Dùng ở:** bước 3 và 8. Ưu tiên công cụ dự án đã có thay vì thêm mới.
