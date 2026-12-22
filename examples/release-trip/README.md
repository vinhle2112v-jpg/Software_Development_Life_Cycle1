# TRIP-01 · Hai kết quả phát hành

Mẫu dùng dữ liệu giả cho app chia tiền. Chạy từ gốc bộ skill, không cần tài khoản cloud hoặc sản phẩm thật.

    python3 -B -m unittest discover -s tests -p test_release.py -v

Muốn giữ ví dụ của lần chạy mới, đặt SDLC_RELEASE_EXPORT trỏ thư mục mới ngoài repo trước khi chạy lệnh. Kiểm thử tạo các bản chốt Phase 1–5 trong thư mục tạm và dọn sau khi chạy. Nội dung mã, báo cáo, nhà cung cấp, thời gian quan sát rút ngắn, quyền và diễn tập đều là mô phỏng. Không dùng biên nhận này cho dự án thật.

| Tình huống | Dữ liệu | Đối chiếu |
|---|---|---|
| Phát hành đủ | [Hợp đồng](success/release.json) và [lần triển khai](success/events/03-begin.json) | 5%, 25%, 100% rồi [RELEASED](success/outcome.json) |
| Quay lại | [Mẫu vượt ngưỡng](rollback/events/11-sample.json), [sự cố](rollback/events/12-incident.json), [quyết định](rollback/events/13-rollback.json) | Kiểm chứng lại bản 1.1.0, đóng incident rồi [ROLLED_BACK](rollback/outcome.json) |

Hai thư mục là hai kịch bản độc lập dùng cùng ID giả định. events lưu các yêu cầu theo thứ tự, reports lưu tệp minh họa. authority.json thuộc thư mục operations khi tích hợp. Các JSON tĩnh không có DB hoặc bản nguồn tạm đi kèm. Để tái tạo, chạy kiểm thử ở trên. Không phát lại event cũ. Mỗi lần có thời gian, checksum và ID môi trường thử riêng. Khi dùng thật, thay toàn bộ nguồn, quyền, policy, thời gian, ngưỡng và bằng chứng theo [hướng dẫn](../../skills/sdlc-release/workflow.md).
