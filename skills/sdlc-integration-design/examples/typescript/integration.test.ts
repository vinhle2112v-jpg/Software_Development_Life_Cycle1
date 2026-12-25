import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { test } from "node:test";
import { createEmailClient, type ClientOptions, type EmailJob } from "./client.ts";
import { createWebhookHandler, MemoryDeliveryStore } from "./webhook.ts";

const JOB: EmailJob = { id: "job-1", to: "an@example.com", template: "leave_approved" };
type Reply = Response | Error;

function client(replies: Reply[], options: Partial<ClientOptions> = {}) {
  const requests: { url: string; key: string | null }[] = [];
  const waits: number[] = [];
  const email = createEmailClient({
    baseUrl: "https://email.example.com",
    apiKey: "test-key",
    random: () => 1,
    sleep: async (ms) => void waits.push(ms),
    fetch: async (url, init) => {
      requests.push({ url: String(url), key: new Headers(init?.headers).get("Idempotency-Key") });
      const reply = replies.shift();
      assert.ok(reply, "gọi nhiều hơn dự kiến");
      if (reply instanceof Error) throw reply;
      return reply;
    },
    ...options,
  });
  return { email, requests, waits };
}
const ok = () => Response.json({ id: "prov-1" }, { status: 202 });
const status = (code: number, headers: Record<string, string> = {}) =>
  new Response("{}", { status: code, headers });

test("mất phản hồi thì thử lại với cùng khóa", async () => {
  const { email, requests, waits } = client([new Error("timeout"), status(503), ok()]);
  assert.deepEqual(await email.send(JOB), { kind: "accepted", providerId: "prov-1" });
  assert.deepEqual(requests.map((r) => r.key), ["job-1", "job-1", "job-1"]);
  assert.deepEqual(waits, [1000, 2000]);
});

test("hết lượt mà có lần không rõ kết quả thì không được kết luận là chưa gửi", async () => {
  const lost = client([new Error("reset"), status(429), status(429)]);
  assert.deepEqual(await lost.email.send(JOB), { kind: "unknown" });
  const later = client([new Error("reset"), status(400)]);
  assert.deepEqual(await later.email.send(JOB), { kind: "unknown" });
  const slow = client([status(408)], { attempts: 1 });
  assert.deepEqual(await slow.email.send(JOB), { kind: "unknown" });
  const unreadable = client([new Response("ok", { status: 200 })], { attempts: 1 });
  assert.deepEqual(await unreadable.email.send(JOB), { kind: "unknown" });
});

test("lỗi do mình gửi sai thì không thử lại", async () => {
  const { email, requests } = client([status(422)]);
  assert.deepEqual(await email.send(JOB), { kind: "rejected", status: 422 });
  assert.equal(requests.length, 1);
});

test("tôn trọng Retry-After, chờ quá lâu thì trả việc về hàng chờ", async () => {
  const short = client([status(429, { "Retry-After": "3" }), ok()]);
  assert.equal((await short.email.send(JOB)).kind, "accepted");
  assert.deepEqual(short.waits, [3000]);
  const long = client([status(429, { "Retry-After": "120" })]);
  assert.deepEqual(await long.email.send(JOB), { kind: "not_sent", retryAfterMs: 120_000 });
});

test("bên kia treo thì bị ngắt theo hạn chờ", async () => {
  const email = createEmailClient({
    baseUrl: "https://email.example.com",
    apiKey: "test-key",
    attempts: 1,
    timeoutMs: 20,
    fetch: (_url, init) =>
      new Promise((_resolve, reject) => {
        const keepAlive = setTimeout(() => reject(new Error("không bị ngắt")), 2_000);
        init?.signal?.addEventListener("abort", () => {
          clearTimeout(keepAlive);
          reject(new Error("aborted"));
        });
      }),
  });
  const started = Date.now();
  assert.deepEqual(await email.send(JOB), { kind: "unknown" });
  assert.ok(Date.now() - started < 1_500);
});

test("đối soát chỉ kết luận khi bên kia trả lời rõ", async () => {
  const found = client([Response.json({ items: [{ id: "prov-9" }] })]);
  assert.deepEqual(await found.email.reconcile(JOB), { kind: "accepted", providerId: "prov-9" });
  assert.match(found.requests[0]!.url, /reference=job-1$/);
  const missing = client([Response.json({ items: [] })]);
  assert.equal((await missing.email.reconcile(JOB)).kind, "not_sent");
  const broken = Response.json({ items: [] }, { status: 500 });
  for (const reply of [broken, new Error("down"), Response.json({})]) {
    assert.equal((await client([reply]).email.reconcile(JOB)).kind, "unknown");
  }
});

const NOW = 1_900_000_000_000;

function webhook(secrets = ["test-secret"]) {
  const store = new MemoryDeliveryStore();
  store.deliveries.set("job-1", "accepted");
  const handle = createWebhookHandler({ secrets, store, now: () => NOW });
  const post = (
    event: unknown,
    { secret = "test-secret", age = 0, tamper = "" } = {},
  ) => {
    const body = typeof event === "string" ? event : JSON.stringify(event);
    const t = NOW / 1000 - age;
    const v1 = createHmac("sha256", secret).update(`${t}.${body}`).digest("hex");
    return handle(
      new Request("https://app.example.com/webhooks/email", {
        method: "POST",
        headers: { "Webhook-Signature": `t=${t},v1=${v1}` },
        body: body + tamper,
      }),
    );
  };
  return { store, handle, post };
}
const event = (id: string, state: string, reference = "job-1") => ({ id, reference, status: state });

test("từ chối webhook giả, bị sửa, quá cũ hoặc thiếu chữ ký", async () => {
  const { store, handle, post } = webhook();
  const delivered = event("e1", "delivered");
  assert.equal((await post(delivered, { secret: "other" })).status, 401);
  assert.equal((await post(delivered, { tamper: " " })).status, 401);
  assert.equal((await post(delivered, { age: 301 })).status, 401);
  const url = "https://app.example.com/webhooks/email";
  assert.equal((await handle(new Request(url, { method: "POST", body: "{}" }))).status, 401);
  assert.equal(store.deliveries.get("job-1"), "accepted");
  assert.equal((await post(delivered, { age: 299 })).status, 204);
  assert.equal(store.deliveries.get("job-1"), "delivered");
  assert.throws(() => webhook([""]));
});

test("chấp nhận cả khóa cũ và khóa mới trong lúc đổi khóa", async () => {
  const { post } = webhook(["new-secret", "test-secret"]);
  assert.equal((await post(event("e1", "delivered"))).status, 204);
  assert.equal((await post(event("e2", "delivered"), { secret: "new-secret" })).status, 204);
});

test("nhận trùng và sai thứ tự không kéo lùi trạng thái", async () => {
  const { store, post } = webhook();
  await post(event("e2", "bounced"));
  await post(event("e1", "delivered"));
  await post(event("e2", "bounced"));
  assert.equal(store.deliveries.get("job-1"), "bounced");
});

test("sự kiện lạ được bỏ qua, sự kiện đến sớm được yêu cầu gửi lại", async () => {
  const { store, post } = webhook();
  assert.equal((await post(event("e1", "opened"))).status, 204);
  assert.equal((await post("không phải JSON")).status, 204);
  const early = event("e3", "delivered", "job-2");
  await assert.rejects(post(early), /unknown reference/);
  store.deliveries.set("job-2", "accepted");
  await post(early);
  assert.equal(store.deliveries.get("job-2"), "delivered");
});
