# TRIP-01 · Bảo toàn lịch sử khi mở lại

Từ gốc gói chạy hai lệnh dưới đây. Mọi thao tác đều diễn ra trong thư mục tạm, không cần API, nhà cung cấp hay quyền production.

    python3 -B examples/maintenance-trip/demo.py
    python3 -B -m unittest discover -s tests -p test_maintenance.py -v

[Demo](demo.py) nhận FB-002. Việc từ chối trưởng nhóm phù hợp quy tắc cũ. Đây là đề xuất thay đổi nghiệp vụ, không phải lỗi cần sửa ngay. CR-001 bổ sung quyền sửa có giới hạn và lịch sử. Quan hệ từ BRL-01 đến REL-OLD minh họa [tác động](impact.json). Phạm vi không đổi, các phase 2–6 được chạy mô phỏng. Phê duyệt và bằng chứng đều giả lập. Sau khi xác nhận AC-04 và AC-07, vòng đầu đóng SUCCESSFUL. Phản hồi mới dẫn đến REOPENED ở vòng 2 và verify vẫn đọc được bản chốt vòng 1. Xem [kết quả](expected.json).

Các file events và reports minh họa định dạng theo thứ tự. Dùng demo.py để dựng lại vì checksum đóng gắn với timestamp thực của lần chạy. Không phát lại nguyên biên nhận hoặc digest cũ. project.json bật simulation chỉ để minh họa. Không dùng cờ này cho dự án thật. Bài test ImportRelease trong tests/test_maintenance.py tạo một chuỗi hồ sơ Phase 1–6 tổng hợp riêng, kiểm tra import và từ chối tham chiếu chưa xác minh.

Xem [workflow](../../skills/sdlc-maintenance/workflow.md) để áp dụng với dữ liệu thật.
