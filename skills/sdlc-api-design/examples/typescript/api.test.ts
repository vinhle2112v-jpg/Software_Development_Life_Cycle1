import assert from "node:assert/strict";
import { test } from "node:test";
import type { LeaveRequest, LeaveRequestPage, Problem } from "./contract.ts";
import { createHandler } from "./handler.ts";
import { MemoryLeaveStore } from "./store.ts";

const URL_BASE = "https://api.example.com/v1/leave-requests";
const VALID = { type: "annual", startDate: "2030-03-04", endDate: "2030-03-05" };

function setup() {
  // Đồng hồ đứng yên: mọi đơn trùng createdAt, buộc phân trang phải dùng khóa phụ.
  const store = new MemoryLeaveStore(() => new Date("2030-01-01T00:00:00Z"));
  const logged: unknown[] = [];
  const handle = createHandler({
    store,
    // Giả lập đăng nhập. Dự án thật phải xác minh token.
    authenticate: async (request) =>
      /^Bearer test-(\w+)$/.exec(request.headers.get("Authorization") ?? "")?.[1] ?? null,
    logError: (_id, error) => logged.push(error),
  });
  const call = (user: string | null, method: string, path = "", init: RequestInit = {}) => {
    const headers = new Headers(init.headers);
    if (user) headers.set("Authorization", `Bearer test-${user}`);
    return handle(new Request(URL_BASE + path, { ...init, method, headers }));
  };
  const create = (user: string, body: unknown, key: string = crypto.randomUUID()) =>
    call(user, "POST", "", {
      headers: { "Content-Type": "application/json", "Idempotency-Key": key },
      body: typeof body === "string" ? body : JSON.stringify(body),
    });
  const cancel = (user: string, id: string, tag?: string) =>
    call(user, "POST", `/${id}/cancel`, { headers: tag ? { "If-Match": tag } : {} });
  return { store, logged, call, create, cancel };
}

async function read<T>(response: Response): Promise<T> {
  return (await response.json()) as T;
}

async function expectProblem(response: Response, status: number, code: string) {
  const body = await read<Problem>(response);
  assert.equal(response.status, status);
  assert.equal(response.headers.get("Content-Type"), "application/problem+json");
  assert.equal(body.code, code);
  assert.equal(body.status, status);
  return body;
}

test("tạo đơn trả 201 và Location đọc lại được", async () => {
  const { create, call } = setup();
  const response = await create("an", VALID);
  assert.equal(response.status, 201);
  const created = await read<LeaveRequest>(response);
  assert.equal(created.status, "pending");
  assert.equal(created.reason, null);
  assert.equal(response.headers.get("Location"), `/v1/leave-requests/${created.id}`);
  const again = await call("an", "GET", `/${created.id}`);
  assert.deepEqual(await read(again), created);
});

test("hai yêu cầu cùng khóa gửi đồng thời chỉ tạo một đơn", async () => {
  const { create, call } = setup();
  const responses = await Promise.all([
    create("an", VALID, "same-key-1"),
    create("an", { ...VALID, reason: null }, "same-key-1"),
  ]);
  assert.deepEqual(responses.map((r) => r.status), [201, 201]);
  const [first, second] = await Promise.all(responses.map((r) => read<LeaveRequest>(r)));
  assert.deepEqual(first, second);
  assert.equal((await read<LeaveRequestPage>(await call("an", "GET"))).items.length, 1);
});

test("cùng khóa khác nội dung bị từ chối, khóa của người khác không ảnh hưởng", async () => {
  const { create, call } = setup();
  const mine = await read<LeaveRequest>(await create("an", VALID, "same-key-1"));
  const reused = await create("an", { ...VALID, type: "sick" }, "same-key-1");
  await expectProblem(reused, 422, "idempotency_key_reused");
  assert.equal((await read<LeaveRequestPage>(await call("an", "GET"))).items.length, 1);
  const other = await create("binh", VALID, "same-key-1");
  assert.equal(other.status, 201);
  assert.notEqual((await read<LeaveRequest>(other)).id, mine.id);
});

test("báo mọi trường sai trong một lần và không lưu gì", async () => {
  const { create, call } = setup();
  const body = { type: "other", startDate: "2030-02-30", owner: "binh" };
  const problem = await expectProblem(await create("an", body), 422, "validation_failed");
  assert.deepEqual(
    problem.errors?.map((e) => [e.pointer, e.code]).sort(),
    [
      ["/endDate", "required"],
      ["/owner", "unknown_field"],
      ["/startDate", "invalid"],
      ["/type", "invalid"],
    ],
  );
  assert.deepEqual((await read<LeaveRequestPage>(await call("an", "GET"))).items, []);
});

test("kiểm tra đúng tại biên", async () => {
  const { create } = setup();
  assert.equal((await create("an", { ...VALID, endDate: VALID.startDate })).status, 201);
  const early = await create("an", { ...VALID, endDate: "2030-03-03" });
  const problem = await expectProblem(early, 422, "validation_failed");
  assert.equal(problem.errors?.[0]?.code, "before_start");
  assert.equal((await create("an", { ...VALID, reason: "ạ".repeat(500) })).status, 201);
  assert.equal((await create("an", { ...VALID, reason: "ạ".repeat(501) })).status, 422);
  assert.equal((await create("an", { ...VALID, reason: "a\0b" })).status, 422);
});

test("phân biệt lỗi cú pháp, header và kiểu nội dung", async () => {
  const { create, call } = setup();
  await expectProblem(await create("an", "{"), 400, "malformed_json");
  await expectProblem(await create("an", VALID, "short"), 400, "idempotency_key_required");
  const text = await call("an", "POST", "", {
    headers: { "Content-Type": "text/plain", "Idempotency-Key": "long-enough" },
    body: JSON.stringify(VALID),
  });
  await expectProblem(text, 415, "unsupported_media_type");
});

test("chưa đăng nhập trả 401", async () => {
  const { call } = setup();
  const response = await call(null, "GET");
  assert.equal(response.headers.get("WWW-Authenticate"), "Bearer");
  await expectProblem(response, 401, "unauthenticated");
});

test("đơn của người khác trông giống hệt đơn không tồn tại", async () => {
  const { create, call, cancel } = setup();
  const { id } = await read<LeaveRequest>(await create("an", VALID));
  const other = await expectProblem(await call("binh", "GET", `/${id}`), 404, "not_found");
  const missing = await expectProblem(await call("binh", "GET", "/none"), 404, "not_found");
  assert.deepEqual({ ...other, requestId: "" }, { ...missing, requestId: "" });
  await expectProblem(await cancel("binh", id, '"v1"'), 404, "not_found");
  const mine = await read<LeaveRequest>(await call("an", "GET", `/${id}`));
  assert.equal(mine.status, "pending");
  assert.deepEqual((await read<LeaveRequestPage>(await call("binh", "GET"))).items, []);
});

test("đọc hết các trang không mất và không lặp đơn, kể cả khi có đơn mới", async () => {
  const { create, call } = setup();
  const expected = new Set<string>();
  for (let i = 0; i < 5; i++) {
    expected.add((await read<LeaveRequest>(await create("an", VALID))).id);
  }
  const seen: string[] = [];
  let query = "?limit=2";
  for (let pages = 0; pages < 10; pages++) {
    const page = await read<LeaveRequestPage>(await call("an", "GET", query));
    seen.push(...page.items.map((item) => item.id));
    if (page.nextCursor === null) break;
    if (pages === 0) await create("an", VALID);
    query = `?limit=2&cursor=${page.nextCursor}`;
  }
  assert.equal(new Set(seen).size, seen.length);
  for (const id of expected) assert.ok(seen.includes(id));
});

test("từ chối cursor hỏng, cursor của bộ lọc khác và giới hạn sai", async () => {
  const { create, call } = setup();
  await create("an", VALID);
  await create("an", VALID);
  const first = await read<LeaveRequestPage>(await call("an", "GET", "?limit=1"));
  const mixed = await call("an", "GET", `?status=pending&cursor=${first.nextCursor}`);
  await expectProblem(mixed, 400, "invalid_cursor");
  await expectProblem(await call("an", "GET", "?cursor=abc"), 400, "invalid_cursor");
  const loose = Buffer.from(JSON.stringify(["2030", "x", null])).toString("base64url");
  await expectProblem(await call("an", "GET", `?cursor=${loose}`), 400, "invalid_cursor");
  for (const query of ["?limit=0", "?limit=101", "?limit=x", "?status=other"]) {
    await expectProblem(await call("an", "GET", query), 400, "invalid_parameter");
  }
  assert.equal((await call("an", "GET", "?limit=100")).status, 200);
});

test("hủy đơn cần đúng phiên bản và gửi lại được", async () => {
  const { create, cancel, store } = setup();
  const created = await create("an", VALID);
  const { id } = await read<LeaveRequest>(created);
  const tag = created.headers.get("ETag")!;
  await expectProblem(await cancel("an", id), 428, "if_match_required");
  await expectProblem(await cancel("an", id, '"v9"'), 412, "version_mismatch");
  const first = await cancel("an", id, tag);
  assert.equal(first.status, 200);
  const retry = await cancel("an", id, tag);
  assert.equal(retry.status, 200);
  assert.deepEqual(await read(retry), await read(first));

  const approved = await read<LeaveRequest>(await create("an", VALID));
  store.approve(approved.id);
  await expectProblem(await cancel("an", approved.id, '"v1"'), 412, "version_mismatch");
  await expectProblem(await cancel("an", approved.id, '"v2"'), 409, "not_cancellable");
});

test("lỗi hệ thống không lộ chi tiết nhưng có trong log", async () => {
  const { store, call, logged } = setup();
  store.list = async () => {
    throw new Error("password=secret at db.internal");
  };
  const response = await call("an", "GET");
  const text = JSON.stringify(await expectProblem(response, 500, "internal_error"));
  assert.doesNotMatch(text, /secret|db\.internal/);
  assert.equal(logged.length, 1);
});
