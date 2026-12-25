import type {
  LeaveRequest,
  LeaveStatus,
  NewLeaveRequest,
} from "../../../sdlc-api-design/examples/typescript/contract.ts";
import type {
  CancelResult,
  CreateResult,
  LeaveStore,
  Position,
} from "../../../sdlc-api-design/examples/typescript/store.ts";

export interface Client {
  query(text: string, values?: unknown[]): Promise<{ rows: any[]; rowCount: number | null }>;
}

/** Khớp với Pool của thư viện pg. */
export interface Pool extends Client {
  connect(): Promise<Client & { release(error?: boolean): void }>;
}

// Đổi ngày thành chuỗi ngay trong SQL. Thư viện pg mặc định đổi date thành Date
// theo múi giờ của máy, nên ngày có thể lệch một ngày khi chuyển sang UTC.
const COLUMNS = `id, type, status, version, reason,
  start_date::text AS "startDate", end_date::text AS "endDate",
  to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"') AS "createdAt"`;

const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;

export class PostgresLeaveStore implements LeaveStore {
  readonly #pool: Pool;
  constructor(pool: Pool) {
    this.#pool = pool;
  }

  async create(
    owner: string,
    key: string,
    fingerprint: string,
    input: NewLeaveRequest,
  ): Promise<CreateResult> {
    return inTransaction(this.#pool, async (db) => {
      // Giữ khóa trước khi tạo đơn. Yêu cầu trùng sẽ đợi ở đây tới khi giao dịch
      // đầu xong: nếu nó thành công thì không chèn được, nếu nó hủy thì chèn được.
      const claimed = await db.query(
        `INSERT INTO idempotency_keys (owner_id, operation, key, fingerprint)
         VALUES ($1, 'createLeaveRequest', $2, $3) ON CONFLICT DO NOTHING`,
        [owner, key, fingerprint],
      );
      if (claimed.rowCount === 0) {
        const { rows } = await db.query(
          `SELECT fingerprint, response FROM idempotency_keys
           WHERE owner_id = $1 AND operation = 'createLeaveRequest' AND key = $2`,
          [owner, key],
        );
        // Khóa vừa bị dọn giữa hai câu lệnh. Báo lỗi để client thử lại.
        if (!rows[0]) throw new Error("idempotency key expired during request");
        return rows[0].fingerprint === fingerprint
          ? { kind: "saved", request: rows[0].response as LeaveRequest }
          : { kind: "key_reused" };
      }
      const { rows } = await db.query(
        `INSERT INTO leave_requests (owner_id, type, start_date, end_date, reason)
         VALUES ($1, $2, $3, $4, $5) RETURNING ${COLUMNS}`,
        [owner, input.type, input.startDate, input.endDate, input.reason],
      );
      const request = rows[0] as LeaveRequest;
      await db.query(
        `UPDATE idempotency_keys SET response = $3
         WHERE owner_id = $1 AND operation = 'createLeaveRequest' AND key = $2`,
        [owner, key, JSON.stringify(request)],
      );
      return { kind: "saved", request };
    });
  }

  async find(owner: string, id: string): Promise<LeaveRequest | null> {
    // PostgreSQL báo lỗi khi đổi chuỗi lạ sang uuid. Với client, đó chỉ là không tìm thấy.
    if (!UUID.test(id)) return null;
    const { rows } = await this.#pool.query(
      `SELECT ${COLUMNS} FROM leave_requests WHERE id = $1 AND owner_id = $2`,
      [id, owner],
    );
    return (rows[0] as LeaveRequest | undefined) ?? null;
  }

  async list(
    owner: string,
    status: LeaveStatus | null,
    after: Position | null,
    limit: number,
  ): Promise<LeaveRequest[]> {
    if (after && !UUID.test(after.id)) return [];
    const values: unknown[] = [owner, limit];
    let where = "owner_id = $1";
    if (status) where += ` AND status = $${values.push(status)}`;
    if (after) {
      // So cả cặp trong một phép so sánh để dùng được chỉ mục.
      where += ` AND (created_at, id) < ($${values.push(after.createdAt)}, $${values.push(after.id)})`;
    }
    const { rows } = await this.#pool.query(
      `SELECT ${COLUMNS} FROM leave_requests WHERE ${where}
       ORDER BY created_at DESC, id DESC LIMIT $2`,
      values,
    );
    return rows as LeaveRequest[];
  }

  async cancel(owner: string, id: string, version: number): Promise<CancelResult> {
    if (!UUID.test(id)) return { kind: "not_found" };
    // Điều kiện nằm trong câu ghi, nên không có khoảng hở giữa đọc và ghi.
    const { rows } = await this.#pool.query(
      `UPDATE leave_requests SET status = 'cancelled', version = version + 1
       WHERE id = $1 AND owner_id = $2 AND version = $3 AND status = 'pending'
       RETURNING ${COLUMNS}`,
      [id, owner, version],
    );
    if (rows[0]) return { kind: "cancelled", request: rows[0] as LeaveRequest };

    // Không đổi dòng nào. Đọc lại chỉ để giải thích cho client, không để ghi tiếp.
    const current = await this.find(owner, id);
    if (!current) return { kind: "not_found" };
    if (current.status === "cancelled") return { kind: "cancelled", request: current };
    if (current.version !== version) return { kind: "version_mismatch" };
    return { kind: "not_cancellable" };
  }
}

export async function inTransaction<T>(pool: Pool, work: (db: Client) => Promise<T>): Promise<T> {
  const db = await pool.connect();
  let broken = false;
  try {
    await db.query("BEGIN");
    const result = await work(db);
    await db.query("COMMIT");
    return result;
  } catch (error) {
    // Không trả kết nối đang dở giao dịch về pool.
    await db.query("ROLLBACK").catch(() => (broken = true));
    throw error;
  } finally {
    db.release(broken);
  }
}
