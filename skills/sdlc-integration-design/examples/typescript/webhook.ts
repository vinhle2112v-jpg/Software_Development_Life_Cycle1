import { createHmac, timingSafeEqual } from "node:crypto";

// Dạng chữ ký giả định: "t=<giây>,v1=<hex>". Phải theo đúng tài liệu nhà cung cấp thật.

export type DeliveryStatus = "accepted" | "delivered" | "bounced";

export interface DeliveryEvent {
  id: string;
  reference: string;
  status: DeliveryStatus;
}

export interface DeliveryStore {
  /**
   * Trong một giao dịch: ghi mã sự kiện (duy nhất) và chỉ cập nhật khi trạng thái
   * hiện tại nằm trong `from`. Trả false nếu sự kiện đã xử lý rồi.
   */
  apply(event: DeliveryEvent, from: readonly DeliveryStatus[]): Promise<boolean>;
}

/** Trạng thái được phép đứng trước. Sự kiện đến muộn sẽ không kéo lùi trạng thái. */
const ALLOWED_FROM: Record<DeliveryStatus, readonly DeliveryStatus[]> = {
  accepted: [],
  delivered: ["accepted"],
  bounced: ["accepted", "delivered"],
};

const TOLERANCE_SECONDS = 300;
const MAX_BYTES = 64 * 1024;

export function createWebhookHandler(options: {
  /** Nhiều khóa để đổi khóa mà không mất sự kiện. */
  secrets: readonly string[];
  store: DeliveryStore;
  now?: () => number;
}) {
  const { secrets, store, now = Date.now } = options;
  if (secrets.length === 0 || secrets.some((secret) => secret === "")) {
    throw new Error("webhook secret is required");
  }
  return async (request: Request): Promise<Response> => {
    // Ký trên đúng các byte nhận được. JSON đã đọc rồi viết lại sẽ khác byte.
    const raw = Buffer.from(await request.arrayBuffer());
    if (raw.length > MAX_BYTES) return new Response(null, { status: 413 });
    if (!isAuthentic(raw, request.headers.get("Webhook-Signature"), secrets, now())) {
      return new Response(null, { status: 401 });
    }
    const event = parseEvent(raw);
    // Loại sự kiện chưa biết: nhận và bỏ qua, nếu không bên kia sẽ gửi lại mãi.
    if (event === null) return new Response(null, { status: 204 });
    // Nếu lưu lỗi thì để lỗi thoát ra thành 5xx, bên kia sẽ gửi lại.
    await store.apply(event, ALLOWED_FROM[event.status]);
    return new Response(null, { status: 204 });
  };
}

function isAuthentic(
  raw: Buffer,
  header: string | null,
  secrets: readonly string[],
  nowMs: number,
): boolean {
  const parts = (header ?? "").split(",").map((part) => part.trim().split("="));
  const timestamp = parts.find(([name]) => name === "t")?.[1] ?? "";
  if (!/^\d{1,12}$/.test(timestamp)) return false;
  // Chặn việc phát lại một yêu cầu cũ bị chụp được.
  if (Math.abs(nowMs / 1000 - Number(timestamp)) > TOLERANCE_SECONDS) return false;
  const given = parts
    .filter(([name, value]) => name === "v1" && /^[0-9a-f]{64}$/.test(value ?? ""))
    .map(([, value]) => Buffer.from(value!, "hex"));
  return secrets.some((secret) => {
    const expected = createHmac("sha256", secret).update(`${timestamp}.`).update(raw).digest();
    return given.some((signature) => timingSafeEqual(signature, expected));
  });
}

function parseEvent(raw: Buffer): DeliveryEvent | null {
  try {
    const { id, reference, status } = JSON.parse(raw.toString("utf8")) as Record<string, unknown>;
    if (typeof id !== "string" || typeof reference !== "string") return null;
    if (status !== "accepted" && status !== "delivered" && status !== "bounced") return null;
    return { id, reference, status };
  } catch {
    return null;
  }
}

/** Chỉ dùng cho ví dụ và test. */
export class MemoryDeliveryStore implements DeliveryStore {
  readonly deliveries = new Map<string, DeliveryStatus>();
  readonly #seen = new Set<string>();

  async apply(event: DeliveryEvent, from: readonly DeliveryStatus[]): Promise<boolean> {
    if (this.#seen.has(event.id)) return false;
    const current = this.deliveries.get(event.reference);
    // Sự kiện đến trước khi mình kịp lưu việc gửi: báo lỗi để bên kia gửi lại.
    if (current === undefined) throw new Error("unknown reference");
    this.#seen.add(event.id);
    if (from.includes(current)) this.deliveries.set(event.reference, event.status);
    return true;
  }
}
