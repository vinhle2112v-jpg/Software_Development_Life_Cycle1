# Nối hợp đồng với TypeScript

Đọc khi dự án dùng TypeScript. Ví dụ chỉ dùng chuẩn Web và Node, không cần cài thư viện. Quy tắc về đơn nghỉ là giả định.

## Các tệp

| Tệp | Mở khi cần | Điểm đáng xem |
|---|---|---|
| [openapi.yaml](../examples/openapi.yaml) | Mẫu hợp đồng đầy đủ | Lỗi, ví dụ, cursor và `If-Match` |
| [contract.ts](../examples/typescript/contract.ts) | Kiểu dữ liệu dùng chung | Tệp nên được sinh từ hợp đồng |
| [validate.ts](../examples/typescript/validate.ts) | Kiểm tra đầu vào | Trả mọi lỗi trong một lần, chặn ngày không có thật |
| [handler.ts](../examples/typescript/handler.ts) | Từ HTTP sang nghiệp vụ | Một bảng lỗi duy nhất, không lộ lỗi nội bộ |
| [store.ts](../examples/typescript/store.ts) | Lưu trữ và nguyên tử | Mọi hàm nhận người gọi, khóa và đơn ghi cùng lúc |
| [api.test.ts](../examples/typescript/api.test.ts) | Ca kiểm chứng | Gửi đồng thời, trùng thời gian tạo, đơn của người khác |

Chạy thử từ gốc gói, cần Node.js 22.18 trở lên:

```sh
node --test "skills/sdlc-api-design/examples/typescript/*.test.ts"
```

Node chỉ bỏ phần kiểu, không kiểm tra kiểu. Dự án thật cần chạy thêm `tsc --noEmit`.

## Đúng và sai

Kiểm tra chủ sở hữu ngay trong truy vấn:

```ts
// Sai: ai biết ID cũng đọc được đơn.
const leave = await store.findById(id);

// Đúng: không thể quên người gọi. Không thấy thì trả 404.
const leave = await store.find(owner, id);
```

Đổi trạng thái bằng một câu lệnh có điều kiện:

```ts
// Sai: giữa hai dòng này, quản lý có thể vừa duyệt đơn.
const leave = await store.find(owner, id);
if (leave?.status === "pending") await store.setStatus(id, "cancelled");

// Đúng: database kiểm tra và ghi trong một thao tác, rồi xét số dòng đã đổi.
// UPDATE leave_requests SET status = 'cancelled', version = version + 1
// WHERE id = $1 AND owner_id = $2 AND status = 'pending' AND version = $3
const result = await store.cancel(owner, id, version);
```

Không ép kiểu dữ liệu từ ngoài vào:

```ts
// Sai: "as" không kiểm tra gì khi chạy.
const input = (await request.json()) as NewLeaveRequest;

// Đúng: chỉ dùng dữ liệu sau khi kiểm tra.
const checked = validateNewLeaveRequest(await request.json());
```

## Đưa vào dự án thật

1. **Giữ framework và thư viện dự án đang dùng.** Handler nhận `Request` và trả `Response` chuẩn Web. Next.js Route Handlers và Hono dùng trực tiếp dạng này. Express cần một lớp chuyển đổi.
2. **Sinh kiểu dữ liệu từ hợp đồng,** ví dụ bằng `openapi-typescript`. Nếu dự án đã có thư viện kiểm tra như Zod, dùng thư viện đó thay cho `validate.ts`.
3. **Thay `MemoryLeaveStore`.** Bản này mất dữ liệu khi khởi động lại. Trong database:
   - Ràng buộc duy nhất trên `(owner, operation, key)`.
   - Ghi khóa và đơn trong cùng giao dịch. Khi trùng khóa, đọc lại kết quả đã lưu và so nội dung.
   - Chỉ mục theo `(owner, created_at DESC, id DESC)`. Cursor phải giữ đủ độ chính xác của thời gian trong database.
   - Có việc dọn khóa quá hạn.
4. **Thay `authenticate`** bằng cách xác minh phiên hoặc token của dự án.
5. **Thêm phần ví dụ không có:** giới hạn kích thước nội dung, giới hạn tần suất, phản hồi 405 và hạn chờ. Thường đặt ở gateway hoặc framework.
6. **Chạy contract test:** so phản hồi thật, cả khi thành công và khi lỗi, với schema trong hợp đồng.
