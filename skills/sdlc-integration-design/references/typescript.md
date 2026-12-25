# Tích hợp bằng TypeScript

Đọc khi dự án dùng TypeScript. Dịch vụ email, tên trường và dạng chữ ký trong ví dụ là giả định. Chỉ dùng chuẩn Web và Node, không cần cài thư viện.

## Các tệp

| Tệp | Mở khi cần | Điểm đáng xem |
|---|---|---|
| [client.ts](../examples/typescript/client.ts) | Gọi ra ngoài | Bốn kết quả có tên, một lần không rõ thì cả chuỗi là không rõ |
| [webhook.ts](../examples/typescript/webhook.ts) | Nhận webhook | Ký trên đúng byte nhận được, đổi khóa không gián đoạn |
| [integration.test.ts](../examples/typescript/integration.test.ts) | Ca thử | Mất phản hồi, treo, giả mạo, nhận trùng, sai thứ tự |

Chạy từ gốc gói, cần Node.js 22.18 trở lên:

```sh
node --test "skills/sdlc-integration-design/examples/typescript/*.test.ts"
```

## Đúng và sai

Kết quả không rõ phải là một giá trị riêng:

```ts
// Sai: hết hạn chờ bị coi là chưa gửi, lượt sau sẽ gửi trùng.
try {
  await send(job);
  job.status = "sent";
} catch {
  job.status = "failed";
}

// Đúng: trình biên dịch nhắc nếu quên một trường hợp.
const result = await email.send(job);
switch (result.kind) {
  case "accepted": return markAccepted(job.id, result.providerId);
  case "rejected": return askHuman(job.id, result.status);
  case "not_sent": return retryLater(job.id, result.retryAfterMs);
  case "unknown": return reconcileLater(job.id);
}
```

Kiểm tra chữ ký trước khi đọc nội dung:

```ts
// Sai: JSON.stringify có thể cho ra chuỗi khác với nội dung đã ký.
const event = await request.json();
verify(JSON.stringify(event), signature);

// Đúng: ký trên các byte nhận được, so sánh bằng timingSafeEqual.
const raw = Buffer.from(await request.arrayBuffer());
if (!isAuthentic(raw, signature, secrets, Date.now())) return new Response(null, { status: 401 });
```

## Đưa vào dự án thật

1. Nếu nhà cung cấp có SDK chính thức, kiểm tra SDK đã tự thử lại chưa, rồi chỉ giữ một nơi thử lại.
2. Dùng hàm kiểm tra chữ ký của SDK nếu có. Dạng chữ ký mỗi bên khác nhau.
3. Thay `MemoryDeliveryStore` bằng bảng có ràng buộc duy nhất trên mã sự kiện. Lưu mã và đổi trạng thái trong cùng giao dịch.
4. Tác vụ gửi phải tự giữ việc trước khi gọi, để hai tiến trình không cùng gửi một việc. Với PostgreSQL có thể dùng `FOR UPDATE SKIP LOCKED` hoặc cột thời hạn giữ việc.
5. Khóa API và khóa webhook lấy từ nơi giữ bí mật. Không ghi vào log.
6. Đặt giới hạn kích thước webhook ở gateway, vì ví dụ chỉ kiểm tra sau khi đã đọc hết nội dung.
7. Thử lại toàn bộ bảng lỗi với sandbox thật và ghi ngày thử.
