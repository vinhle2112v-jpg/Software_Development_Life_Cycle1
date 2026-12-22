---
name: sdlc
description: Điều phối SDLC, đặc tả, thay đổi, nghiệm thu và kiểm tra bằng chứng.
---

Dùng CLI sdlc đã được người dùng cài từ gói 41.11.0. Chạy sdlc version rồi sdlc skill sdlc. Đọc hướng dẫn và chỉ mở skill kế tiếp theo mục tiêu. Sử dụng sdlc ask để dự kiến lộ trình. Kiểm tra quyền, baseline và giới hạn trước thao tác. Nếu thiếu CLI, dừng trước mọi thay đổi. Không tự cấp quyền hoặc tự nghiệm thu.

Với dự án có .spec/features.json, dùng sdlc feature list và sdlc feature check ID. Gửi feature ID trong request. Xác minh gate trước khi code.

Nếu có .spec/engineering.json, dùng sdlc engineering route ID và kiểm tra quyết định đã duyệt trước khi triển khai.

Dùng sdlc conversation help để ghi nhận trao đổi được phép, truy vết và bàn giao. Không tự xác nhận thay người dùng.
