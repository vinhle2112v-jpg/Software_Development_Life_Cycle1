// Gọi một dịch vụ email giả định. Tên trường và mã lỗi phải lấy từ tài liệu nhà cung cấp thật.

export interface EmailJob {
  /** Mã việc của mình, giữ nguyên qua mọi lần thử. Cũng là khóa đối soát. */
  id: string;
  to: string;
  template: "leave_approved" | "leave_rejected";
}

export type SendResult =
  | { kind: "accepted"; providerId: string }
  /** Thử lại cũng vô ích, cần người sửa. */
  | { kind: "rejected"; status: number }
  /** Chắc chắn chưa gửi. Có thể thử lại ở lượt sau. */
  | { kind: "not_sent"; retryAfterMs: number }
  /** Có thể đã gửi. Phải đối soát, không được ghi là thất bại. */
  | { kind: "unknown" };

export interface ClientOptions {
  baseUrl: string;
  apiKey: string;
  fetch?: typeof fetch;
  sleep?: (ms: number) => Promise<void>;
  random?: () => number;
  attempts?: number;
  timeoutMs?: number;
  /** Bên kia yêu cầu chờ lâu hơn mức này thì trả việc về hàng chờ. */
  maxWaitMs?: number;
}

export function createEmailClient(options: ClientOptions) {
  const {
    baseUrl,
    apiKey,
    fetch: request = fetch,
    sleep = (ms) => new Promise<void>((resolve) => setTimeout(resolve, ms)),
    random = Math.random,
    attempts = 3,
    timeoutMs = 5_000,
    maxWaitMs = 10_000,
  } = options;

  async function send(job: EmailJob): Promise<SendResult> {
    // Một lần không rõ kết quả thì cả chuỗi là không rõ, dù lần sau bị từ chối.
    let maybeSent = false;
    for (let attempt = 1; ; attempt++) {
      let response: Response | null = null;
      let body: unknown = null;
      try {
        response = await request(`${baseUrl}/emails`, {
          method: "POST",
          headers: {
            Authorization: `Bearer ${apiKey}`,
            "Content-Type": "application/json",
            // Cùng khóa cho mọi lần thử, để bên kia nhận ra bản trùng.
            "Idempotency-Key": job.id,
          },
          body: JSON.stringify({ to: job.to, template: job.template, reference: job.id }),
          signal: AbortSignal.timeout(timeoutMs),
        });
        body = await response.json().catch(() => null);
      } catch {
        // Mất kết nối hoặc hết hạn chờ: bên kia có thể đã nhận.
        maybeSent = true;
      }

      if (response?.ok) {
        const providerId = (body as { id?: unknown } | null)?.id;
        if (typeof providerId === "string") return { kind: "accepted", providerId };
        maybeSent = true; // Đã nhận nhưng không đọc được mã.
      } else if (response && (response.status >= 500 || response.status === 408)) {
        maybeSent = true;
      } else if (response && response.status !== 429) {
        return maybeSent ? { kind: "unknown" } : { kind: "rejected", status: response.status };
      }

      const backoff = Math.round(random() * Math.min(maxWaitMs, 500 * 2 ** attempt));
      const asked = retryAfter(response);
      const wait = Math.max(backoff, asked);
      if (attempt >= attempts || asked > maxWaitMs) {
        return maybeSent ? { kind: "unknown" } : { kind: "not_sent", retryAfterMs: wait };
      }
      await sleep(wait);
    }
  }

  /** Hỏi bên kia bằng mã của mình. Chỉ kết luận khi bên kia trả lời rõ ràng. */
  async function reconcile(job: EmailJob): Promise<SendResult> {
    try {
      const response = await request(
        `${baseUrl}/emails?reference=${encodeURIComponent(job.id)}`,
        {
          headers: { Authorization: `Bearer ${apiKey}` },
          signal: AbortSignal.timeout(timeoutMs),
        },
      );
      if (!response.ok) return { kind: "unknown" };
      const { items } = (await response.json()) as { items?: { id: string }[] };
      if (!Array.isArray(items)) return { kind: "unknown" };
      const found = items[0];
      return found
        ? { kind: "accepted", providerId: found.id }
        : { kind: "not_sent", retryAfterMs: 0 };
    } catch {
      return { kind: "unknown" };
    }
  }

  return { send, reconcile };
}

/** Retry-After có thể là số giây hoặc một thời điểm. */
function retryAfter(response: Response | null): number {
  const value = response?.headers.get("Retry-After");
  if (!value) return 0;
  const ms = /^\d+$/.test(value) ? Number(value) * 1000 : Date.parse(value) - Date.now();
  return Number.isNaN(ms) ? 0 : Math.max(0, ms);
}
