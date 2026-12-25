# Chia component bằng TypeScript

Đọc khi dự án dùng TypeScript. Code mẫu nằm ở [API đơn nghỉ](../../sdlc-api-design/references/typescript.md) và [phần lưu trữ PostgreSQL](../../sdlc-data-design/references/postgres.md).

## Trước và sau

```ts
// Sai: mọi thứ trong một hàm. Không thử được quy tắc nếu thiếu database.
export async function POST(request: Request) {
  const id = new URL(request.url).searchParams.get("id");
  const { rows } = await pool.query("SELECT * FROM leave_requests WHERE id = $1", [id]);
  if (rows[0].status !== "pending") return new Response("Lỗi", { status: 500 });
  await pool.query("UPDATE leave_requests SET status = 'cancelled' WHERE id = $1", [id]);
  await sendEmail(rows[0].owner_id, "Đơn đã hủy");
  return Response.json({ ok: true });
}
```

```ts
// Đúng: interface nêu đủ kết quả có thể xảy ra, người gọi là tham số bắt buộc.
export type CancelResult =
  | { kind: "cancelled"; request: LeaveRequest }
  | { kind: "not_found" | "not_cancellable" | "version_mismatch" };

export interface LeaveStore {
  cancel(owner: string, id: string, version: number): Promise<CancelResult>;
}

// Phần HTTP nhận những gì nó cần, không tự tạo.
export function createHandler(deps: { store: LeaveStore; authenticate: Authenticate }) {
  /* đổi yêu cầu thành lời gọi, đổi kết quả thành mã HTTP */
}

// Nơi lắp ráp duy nhất, chạy một lần lúc khởi động.
const handler = createHandler({ store: new PostgresLeaveStore(pool), authenticate });
```

Kiểu `CancelResult` giúp trình biên dịch nhắc khi nơi gọi quên một trường hợp.

## Chặn phụ thuộc sai

[boundaries.ts](../examples/typescript/boundaries.ts) đọc các lệnh `import` tương đối, so với danh sách được phép và tìm vòng:

```ts
const problems = await checkBoundaries("src", {
  "contract.ts": [],
  "store.ts": ["contract.ts"],
  "handler.ts": ["contract.ts", "store.ts", "validate.ts"],
});
```

Chạy ca thử từ gốc gói, cần Node.js 22.18 trở lên:

```sh
node --test "skills/sdlc-component-design/examples/typescript/*.test.ts"
```

Ví dụ chỉ nhận biết đường dẫn viết thẳng, không hiểu alias và `import()` có đường dẫn tính toán. Dự án lớn nên dùng công cụ có sẵn như `dependency-cruiser` hoặc quy tắc import của ESLint.

## Thứ tự chuyển từ code cũ

1. Viết test qua HTTP cho hành vi hiện tại, kể cả hành vi có vẻ sai.
2. Chuyển các câu SQL vào một lớp lưu trữ, chưa đổi quy tắc.
3. Đổi kết quả thành giá trị có tên.
4. Truyền lớp lưu trữ vào từ ngoài.
5. Viết test cho quy tắc bằng bản lưu trong bộ nhớ.
6. Báo hành vi sai đã tìm thấy cho chủ sản phẩm, sửa ở một thay đổi riêng.
