# Áp dụng với PostgreSQL

Đọc khi dự án dùng PostgreSQL. Ví dụ là phần lưu trữ thật cho [API đơn nghỉ](../../sdlc-api-design/references/typescript.md). Quy tắc nghiệp vụ là giả định.

## Các tệp

| Tệp | Mở khi cần | Điểm đáng xem |
|---|---|---|
| [schema.sql](../examples/postgres/schema.sql) | Bảng, ràng buộc và chỉ mục | Thứ tự cột của chỉ mục khớp thứ tự đọc |
| [store.ts](../examples/postgres/store.ts) | Giao dịch và cập nhật có điều kiện | Giữ khóa gửi lại trước khi tạo đơn |
| [001_expand.sql](../examples/postgres/migrations/001_expand.sql) | Thêm cột khi đang chạy | `lock_timeout` |
| [backfill.ts](../examples/postgres/backfill.ts) | Điền dữ liệu theo lô | Đi theo khóa chính, báo số còn thiếu |
| [002_index.sql](../examples/postgres/migrations/002_index.sql) | Thêm chỉ mục không chặn ghi | Xử lý chỉ mục INVALID |
| [003_enforce.sql](../examples/postgres/migrations/003_enforce.sql) | Bắt buộc có giá trị | `NOT VALID` rồi `VALIDATE` |
| [postgres.test.ts](../examples/postgres/postgres.test.ts) | Ca thử đồng thời và migration | 20 yêu cầu cùng khóa, ghi liên tục khi đổi cấu trúc |

Chạy thử với một database chỉ dùng để thử, cần Node.js 22.18 trở lên và thư viện `pg`:

```sh
SDLC_TEST_DATABASE_URL=postgres://USER@127.0.0.1:5432/DATABASE node --test "skills/sdlc-data-design/examples/postgres/*.test.ts"
```

Test tạo một schema riêng và chỉ xóa schema đó. Không trỏ tới database thật.

## Vì sao cần lock_timeout

`ALTER TABLE` cần khóa toàn bảng, dù chỉ trong chốc lát. Nếu một truy vấn dài đang chạy, lệnh này phải đợi, và mọi truy vấn đến sau cũng xếp hàng phía sau nó. Đặt giới hạn để lệnh bỏ cuộc sớm, rồi thử lại lúc ít tải.

## Trước khi chạy thật

1. Chạy trên bản sao có lượng dữ liệu gần thực tế, ghi thời gian từng bước.
2. Kiểm tra bản sao lưu bằng cách khôi phục thử.
3. Kiểm tra công cụ migration có tự bọc giao dịch không. `CREATE INDEX CONCURRENTLY` không chạy được trong giao dịch.
4. Theo dõi thời gian chờ khóa và độ trễ bản sao khi điền dữ liệu.
5. Ghi ai có quyền dừng và dấu hiệu nào thì dừng.

## Ví dụ chưa có

Phân quyền tài khoản database, chia bảng theo thời gian, và tác vụ dọn khóa gửi lại quá hạn. Thời hạn giữ do chủ dữ liệu quyết định.
