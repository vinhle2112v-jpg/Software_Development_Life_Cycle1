import type { Pool } from "./store.ts";

export interface BackfillReport {
  scanned: number;
  updated: number;
  /** Đơn vẫn chưa có phòng ban. Phải bằng 0 mới được chạy 003_enforce.sql. */
  missing: number;
}

/**
 * Bước 2, điền dữ liệu cũ theo lô. Mỗi lô là một giao dịch ngắn, nên không giữ
 * khóa lâu và có thể dừng rồi chạy lại bất cứ lúc nào.
 */
export async function backfillDepartments(
  pool: Pool,
  { batch = 1000, pauseMs = 100 } = {},
): Promise<BackfillReport> {
  let after = "00000000-0000-0000-0000-000000000000";
  const report: BackfillReport = { scanned: 0, updated: 0, missing: 0 };
  for (;;) {
    // Đi theo khóa chính. Nếu chỉ lọc "department_id IS NULL", nhân viên không có
    // phòng ban sẽ bị lấy lại mãi và vòng lặp không bao giờ kết thúc.
    const { rows } = await pool.query(
      `WITH batch AS (
         SELECT id FROM leave_requests WHERE id > $1 ORDER BY id LIMIT $2
       ), changed AS (
         UPDATE leave_requests l SET department_id = e.department_id
         FROM batch b, employees e
         WHERE l.id = b.id AND e.id = l.owner_id
           AND l.department_id IS NULL AND e.department_id IS NOT NULL
         RETURNING l.id
       )
       SELECT (SELECT count(*)::int FROM batch) AS scanned,
              (SELECT count(*)::int FROM changed) AS updated,
              (SELECT id FROM batch ORDER BY id DESC LIMIT 1) AS last`,
      [after, batch],
    );
    const row = rows[0];
    report.scanned += row.scanned;
    report.updated += row.updated;
    if (row.scanned < batch) break;
    after = row.last;
    // Nhường tài nguyên cho người dùng và bản sao.
    await new Promise((resolve) => setTimeout(resolve, pauseMs));
  }
  const { rows } = await pool.query(
    "SELECT count(*)::int AS missing FROM leave_requests WHERE department_id IS NULL",
  );
  report.missing = rows[0].missing;
  return report;
}
