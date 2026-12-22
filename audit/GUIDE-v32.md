# Hướng dẫn v32.11.0

## Cài cho một dự án

Dùng Python 3.10 trở lên có venv, pip và SQLite. Chạy ở thư mục mã nguồn đã giải nén, chọn đường dẫn riêng cho môi trường CLI và dự án. Mặc định chỉ in kế hoạch. Lần chạy có `--apply` tạo môi trường mới, cài wheel offline, kiểm tra xung đột, onboard, cài skill rồi chạy doctor. Nếu dự án đã có scope, truyền đúng `--scope`. Khi nâng cấp hãy dùng đường dẫn môi trường mới và giữ lại môi trường cũ để khôi phục. Cấu hình mode và agent cũ được giữ nếu không chỉ định agent.

```sh
python3 setup_project.py ../my-app --env ../sdlc32 --scope LOCAL
python3 setup_project.py ../my-app --env ../sdlc32 --scope LOCAL --apply
export PATH="$(cd ../sdlc32/bin && pwd):$PATH"
sdlc --root ../my-app doctor --project
sdlc --root ../my-app ask "Hãy giải thích kiến trúc hiện tại"
sdlc --root ../my-app ask "Thêm đăng nhập Google"
```

Trên Windows dùng thư mục Scripts của môi trường. Dùng `sdlc --root ../my-app rollback` để hoàn tác thao tác cài đặt được quản lý, rồi chuyển PATH về CLI tương ứng. Cấu hình dự án tạo khi onboard thuộc về dự án. Giữ các tệp này khi gỡ plugin.

### Codex

Chọn một cách nạp skill. Trình cài ở trên tạo skill trong dự án. Với plugin marketplace, cài wheel vào môi trường đang dùng, đưa sdlc vào PATH, chạy hai lệnh dưới đây từ repo và mở phiên Codex mới.

```sh
codex plugin marketplace add "$PWD"
codex plugin add sdlc-framework@sdlc-local
```

Để kết nối MCP stdio ở chế độ chỉ đọc, chỉ định executable sdlc của môi trường vừa cài và đối số `--root /absolute/project mcp`. Trước tiên gọi initialize, tools/list rồi sdlc_get_workflow với trường text. Lệnh ask chỉ xem trước. Ý định pause cần sự kiện pause hợp lệ để ghi checkpoint. Không cấp quyền ghi ledger cho phiên đọc.

## Nâng cấp hồ sơ kỹ thuật

Trước bước review, khai báo nguồn trong `.spec/trace/FEATURE.json`. Thay FEATURE bằng ID. Không tạo ID tự động từ đề xuất đang xét. Ví dụ rút gọn dùng dữ liệu giả.

```json
{
  "project":"DEMO","scope":"DEMO-01","feature":"LOGIN","version":"1.0.0",
  "records":{
    "REQ-1":{"kind":"requirement","body":"Cho phép đăng nhập bằng email"},
    "TASK-1":{"kind":"task","body":"Kiểm tra đầu vào trên máy chủ"},
    "TEST-1":{"kind":"test","body":"Email vượt giới hạn phải bị từ chối"},
    "EV-1":{"kind":"evidence","body":"Kết quả kiểm thử","file":"proof/result.txt","sha256":"REPLACE_WITH_FILE_SHA256"}
  }
}
```

Project, scope, feature và version phải khớp hồ sơ. CP-16 tham chiếu EV-1 ở các lớp bắt buộc. Tệp bằng chứng phải nằm trong dự án, dung lượng từ 1 byte đến 16 MiB. Khi nguồn thay đổi, chạy lại engineering route, đối chiếu và trình duyệt lại. Digest xác nhận nội dung đã được ràng buộc, người duyệt vẫn cần kiểm tra nguồn gốc và ý nghĩa. Các nhóm frontend/backend dùng mô tả test dạng văn bản vẫn giữ định dạng cũ.

### Kiểm tra dữ liệu

Với chuỗi TEXT và đơn vị unicode-codepoints, định dạng chuẩn cho cột bắt buộc là `CHECK length(email) <= 100, NOT NULL`. Cột nullable bỏ phần sau dấu phẩy. Hồ sơ có maxLength ngoài profile hỗ trợ bị chặn để thẩm định. Để kiểm tra kết quả migration, dùng bản sao SQLite sandbox đã đóng, không WAL, không trigger, tối đa 32 MiB, Python 3.11+ có deserialize. Bảng phải cho phép thử riêng cột này. Dữ liệu nhạy cảm và cơ sở dữ liệu đang chạy nằm ngoài phạm vi.

```sh
sdlc --root ../my-app physical LOGIN decision.json sandbox.sqlite User.email
```

Lệnh dùng bản sao trong RAM, đo giới hạn, vượt một ký tự và NULL. Lưu kết quả, SHA-256 snapshot, basis và commit cùng hồ sơ phát hành. Đây là phép thử riêng, không tự xác minh mọi migration hay cấp quyền phát hành.

## Chạy lại và đối chiếu

Cần PyYAML và jsonschema cho kiểm toán đầy đủ. Để đếm token offline, cài js-tiktoken 1.0.21 ở thư mục công cụ riêng và trỏ NODE_PATH đến node_modules. Dùng thư mục LAB có sẵn ngoài repo, tên kết quả mới mỗi lần. Các lệnh audit report và acceptance không có đối số vẫn đọc baseline lịch sử v30.

```sh
python3 launch.py --root ../LAB audit all run32
python3 launch.py --root ../LAB audit recheck run32
python3 launch.py --root ../LAB audit report run32
python3 launch.py --root ../LAB audit acceptance run32
```

Để tái hiện pilot, dùng các checkout và test trong thư mục pilots. Cài pytest 8, phụ thuộc dự án và CLI vào cùng môi trường. Onboard, install rồi chạy từ thư mục framework.

```sh
python audit/pilot.py ../click tests/test_basic.py tests/test_arguments.py
python audit/pilot.py ../requests tests/test_utils.py tests/test_hooks.py
```

Chỉ chạy mã đáng tin cậy trong bản sao tách biệt. Script bỏ NO_PROXY và no_proxy trong tiến trình pytest để tránh nhiễu ca thử proxy. Không gửi thông tin dự án đến mô hình.

### Chi phí và biên nhận

Dùng `sdlc --root ../LAB audit cost usage.json` với provider, model, receiptId, rateDate, input (gồm cached), cached, output, inputUSDPerM, cachedUSDPerM, outputUSDPerM. Kết quả chỉ tính chi phí văn bản theo đơn giá cung cấp. Thiếu biên nhận thì để chưa biết.

Dùng `sdlc --root ../LAB audit evidence run32 receipt.json` cho hồ sơ L4/L5. Tệp JSON cần version, project, revision (SHA Git), auditSHA256 của results.json và năm mục agentRun, deployment, rollback, monitoring, approval. Mỗi mục có project, revision, file tương đối và sha256 riêng. agentRun và approval cần actor khác nhau. Mỗi tệp tối đa 16 MiB. Kết quả BOUND_FOR_REVIEW chỉ xác nhận liên kết và tính toàn vẹn. Chủ dự án phải kiểm tra danh tính, chữ ký, quyền, kết quả thật và ghi quyết định qua Governance trước khi phát hành.
