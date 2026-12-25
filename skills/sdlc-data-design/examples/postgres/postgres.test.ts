// Cần PostgreSQL thật và thư viện pg. Đặt SDLC_TEST_DATABASE_URL tới một database
// CHỈ dùng để thử. Test tạo một schema riêng và chỉ xóa schema đó.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { after, before, beforeEach, test } from "node:test";
import { createHandler } from "../../../sdlc-api-design/examples/typescript/handler.ts";
import { backfillDepartments } from "./backfill.ts";
import { PostgresLeaveStore } from "./store.ts";

const url = process.env.SDLC_TEST_DATABASE_URL;
const options = { skip: url ? false : "SDLC_TEST_DATABASE_URL is not set" };
const schema = `sdlc_example_${process.pid}`;
const INPUT = {
  type: "annual",
  startDate: "2030-03-04",
  endDate: "2030-03-05",
  reason: null,
} as const;
let pool: any;
let store: PostgresLeaveStore;

const sql = (name: string) => readFile(new URL(name, import.meta.url), "utf8");
const count = async (table: string) =>
  (await pool.query(`SELECT count(*)::int AS n FROM ${table}`)).rows[0].n as number;

if (url) {
  before(async () => {
    const module = process.env.SDLC_PG_MODULE ?? "pg";
    const { default: pg } = await import(module);
    pool = new pg.Pool({ connectionString: url, options: `-c search_path=${schema}`, max: 10 });
    await pool.query(`CREATE SCHEMA ${schema}`);
    store = new PostgresLeaveStore(pool);
  });
  beforeEach(async () => {
    await pool.query("DROP TABLE IF EXISTS leave_requests, idempotency_keys, employees");
    await pool.query(await sql("schema.sql"));
  });
  after(async () => {
    await pool.query(`DROP SCHEMA ${schema} CASCADE`);
    await pool.end();
  });
}

test("20 yêu cầu cùng khóa cùng lúc chỉ tạo một đơn", options, async () => {
  const results = await Promise.all(
    Array.from({ length: 20 }, () => store.create("an", "same-key", "f", INPUT)),
  );
  assert.equal(await count("leave_requests"), 1);
  for (const result of results) assert.deepEqual(result, results[0]);
  assert.deepEqual(await store.create("an", "same-key", "other", INPUT), { kind: "key_reused" });
  const other = await store.create("binh", "same-key", "f", INPUT);
  assert.notDeepEqual(other, results[0]);
});

test("tạo đơn lỗi thì không giữ khóa, gửi lại vẫn tạo được", options, async () => {
  const bad = { ...INPUT, endDate: "2030-03-01" };
  await assert.rejects(store.create("an", "retry-key", "f", bad), /leave_dates_in_order/);
  assert.equal(await count("idempotency_keys"), 0);
  assert.equal((await store.create("an", "retry-key", "f", INPUT)).kind, "saved");
});

test("hủy và duyệt cùng lúc chỉ một bên thắng", options, async () => {
  for (let i = 0; i < 20; i++) {
    const created = await store.create("an", `race-${i}`, "f", INPUT);
    assert.ok(created.kind === "saved");
    const { id } = created.request;
    const [cancelled, approved] = await Promise.all([
      store.cancel("an", id, 1),
      pool.query(
        `UPDATE leave_requests SET status = 'approved', version = version + 1
         WHERE id = $1 AND version = 1 AND status = 'pending'`,
        [id],
      ),
    ]);
    const final = await store.find("an", id);
    assert.equal(final?.version, 2);
    assert.equal(final?.status, approved.rowCount === 1 ? "approved" : "cancelled");
    assert.equal(cancelled.kind, approved.rowCount === 1 ? "version_mismatch" : "cancelled");
  }
});

test("đọc theo trang không mất đơn khi trùng thời gian tạo", options, async () => {
  await pool.query(
    `INSERT INTO leave_requests (owner_id, type, start_date, end_date, created_at)
     SELECT 'an', 'annual', '2030-03-04', '2030-03-05', '2030-01-01T00:00:00.123Z'
     FROM generate_series(1, 25)`,
  );
  const seen = new Set<string>();
  let after = null;
  for (let page = 0; page < 10; page++) {
    const rows = await store.list("an", null, after, 7);
    if (rows.length === 0) break;
    for (const row of rows) {
      assert.ok(!seen.has(row.id));
      seen.add(row.id);
    }
    after = rows.at(-1)!;
  }
  assert.equal(seen.size, 25);
});

test("API chạy trên PostgreSQL, ID lạ và cursor lạ không gây lỗi 500", options, async () => {
  const errors: unknown[] = [];
  const handle = createHandler({
    store,
    authenticate: async (request) => request.headers.get("Authorization"),
    logError: (_id, error) => errors.push(error),
  });
  const base = "https://api.example.com/v1/leave-requests";
  const call = (path: string, init: RequestInit = {}) =>
    handle(new Request(base + path, { ...init, headers: { Authorization: "an", ...init.headers } }));
  const created = await call("", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Idempotency-Key": "api-key-1" },
    body: JSON.stringify({ type: "sick", startDate: "2030-03-04", endDate: "2030-03-04" }),
  });
  assert.equal(created.status, 201);
  const body = (await created.json()) as { id: string; startDate: string; createdAt: string };
  assert.equal(body.startDate, "2030-03-04");
  assert.equal(new Date(body.createdAt).toISOString(), body.createdAt);
  assert.deepEqual(await (await call(`/${body.id}`)).json(), body);
  assert.equal((await call("/khong-phai-uuid")).status, 404);
  const cursor = (...parts: unknown[]) =>
    "?cursor=" + Buffer.from(JSON.stringify([...parts, null])).toString("base64url");
  assert.equal((await call(cursor("2030", body.id))).status, 400);
  assert.equal((await call(cursor(body.createdAt, "x"))).status, 200);
  const nul = await call("", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Idempotency-Key": "api-key-2" },
    body: JSON.stringify({ ...INPUT, reason: "a\u0000b" }),
  });
  assert.equal(nul.status, 422);
  assert.deepEqual(errors, []);
});

test("truy vấn danh sách dùng chỉ mục, không quét cả bảng", options, async () => {
  await pool.query(
    `INSERT INTO leave_requests (owner_id, type, start_date, end_date, created_at)
     SELECT 'user-' || (n % 200), 'annual', '2030-03-04', '2030-03-05', now() - n * interval '1 minute'
     FROM generate_series(1, 20000) n`,
  );
  await pool.query("ANALYZE leave_requests");
  const { rows } = await pool.query(
    `EXPLAIN (FORMAT JSON) SELECT id FROM leave_requests
     WHERE owner_id = 'user-7' AND (created_at, id) < (now(), gen_random_uuid())
     ORDER BY created_at DESC, id DESC LIMIT 20`,
  );
  const plan = JSON.stringify(rows[0]);
  assert.match(plan, /leave_requests_owner_newest/);
  assert.doesNotMatch(plan, /Seq Scan|"Sort"/);
});

test("đổi cấu trúc khi người dùng vẫn đang tạo đơn", options, async () => {
  await pool.query("CREATE TABLE employees (id text PRIMARY KEY, department_id text)");
  await pool.query("INSERT INTO employees VALUES ('an', 'D1'), ('binh', NULL)");
  await pool.query(
    `INSERT INTO leave_requests (owner_id, type, start_date, end_date)
     SELECT CASE WHEN n % 50 = 0 THEN 'binh' ELSE 'an' END, 'annual', '2030-03-04', '2030-03-05'
     FROM generate_series(1, 500) n`,
  );
  await pool.query(await sql("migrations/001_expand.sql"));
  // Bản ứng dụng cũ không biết cột mới nhưng vẫn ghi được.
  assert.equal((await store.create("an", "old-app-1", "f", INPUT)).kind, "saved");

  // Bản mới ghi cột mới, liên tục trong lúc các bước sau chạy.
  let running = true;
  let written = 0;
  const traffic = (async () => {
    while (running) {
      await pool.query(
        `INSERT INTO leave_requests (owner_id, type, start_date, end_date, department_id)
         VALUES ('an', 'sick', '2030-03-04', '2030-03-04', 'D1')`,
      );
      written++;
    }
  })();
  try {
    const first = await backfillDepartments(pool, { batch: 40, pauseMs: 0 });
    // Nhân viên chưa có phòng ban: vòng lặp vẫn dừng và báo đúng số còn thiếu.
    assert.equal(first.missing, 10);
    await assert.rejects(pool.query(await sql("migrations/003_enforce.sql")));
    await pool.query("ALTER TABLE leave_requests DROP CONSTRAINT IF EXISTS leave_department_present");

    await pool.query("UPDATE employees SET department_id = 'D2' WHERE id = 'binh'");
    const second = await backfillDepartments(pool, { batch: 40, pauseMs: 0 });
    assert.deepEqual([second.updated, second.missing], [10, 0]);
    await pool.query(await sql("migrations/002_index.sql"));
    await pool.query(await sql("migrations/003_enforce.sql"));
  } finally {
    running = false;
    await traffic;
  }
  assert.ok(written > 0);
  const { rows } = await pool.query(
    `SELECT indisvalid FROM pg_index WHERE indexrelid = '${schema}.leave_requests_department'::regclass`,
  );
  assert.equal(rows[0].indisvalid, true);
  await assert.rejects(store.create("an", "old-app-2", "f", INPUT), /department_id/);
});

test("migration bỏ cuộc khi không lấy được khóa thay vì chặn người dùng", options, async () => {
  const reader = await pool.connect();
  const migrator = await pool.connect();
  try {
    await reader.query("BEGIN");
    await reader.query("SELECT 1 FROM leave_requests");
    const started = Date.now();
    await assert.rejects(migrator.query(await sql("migrations/001_expand.sql")), /lock timeout/);
    assert.ok(Date.now() - started < 10_000);
  } finally {
    for (const db of [reader, migrator]) {
      await db.query("ROLLBACK");
      db.release();
    }
  }
});
