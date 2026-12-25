-- Ví dụ cho PostgreSQL. Quy tắc nghiệp vụ trong tệp này là giả định.
-- Dữ liệu của API đơn nghỉ trong ../../../sdlc-api-design/examples/openapi.yaml.

CREATE TABLE leave_requests (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id    text NOT NULL,
  type        text NOT NULL CHECK (type IN ('annual', 'sick')),
  start_date  date NOT NULL,
  end_date    date NOT NULL,
  reason      text CHECK (char_length(reason) <= 500),
  status      text NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
  version     integer NOT NULL DEFAULT 1 CHECK (version >= 1),
  -- Đúng tới mili giây như API trả ra. Nếu lưu chi tiết hơn, cursor sẽ bỏ sót dòng.
  created_at  timestamptz(3) NOT NULL DEFAULT now(),
  CONSTRAINT leave_dates_in_order CHECK (end_date >= start_date)
);

-- Phục vụ: đơn của một người, mới nhất trước, đọc theo cursor.
-- Thứ tự cột phải khớp ORDER BY, id là khóa phụ để thứ tự luôn duy nhất.
CREATE INDEX leave_requests_owner_newest
  ON leave_requests (owner_id, created_at DESC, id DESC);

CREATE TABLE idempotency_keys (
  owner_id    text NOT NULL,
  operation   text NOT NULL,
  key         text NOT NULL,
  fingerprint text NOT NULL,
  -- Chỉ null bên trong giao dịch đang tạo. Chứa lý do nghỉ, nên cũng là dữ liệu cá nhân.
  response    jsonb,
  created_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (owner_id, operation, key)
);

-- Phục vụ việc dọn khóa quá hạn.
CREATE INDEX idempotency_keys_created ON idempotency_keys (created_at);
