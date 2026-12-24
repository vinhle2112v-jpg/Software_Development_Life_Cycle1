"""Build a single discoverable Codex skill around the offline wheel."""

from pathlib import Path
import hashlib, zipfile, sys

base = Path(__file__).resolve().parents[2]
wheel = Path(sys.argv[1])
pin = hashlib.sha256(wheel.read_bytes()).hexdigest()
run = '''"""Run the pinned local runtime in a private temporary directory."""
import sys,hashlib,zipfile,tempfile,subprocess
from pathlib import Path
wheel=Path(__file__).resolve().parents[1]/'assets/runtime.whl'
if hashlib.sha256(wheel.read_bytes()).hexdigest()!='PIN':
    raise SystemExit('SDLC runtime mismatch')
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(wheel) as z:z.extractall(tmp)
    raise SystemExit(subprocess.call([sys.executable,'-I','-B',str(Path(tmp)/'sdlc_framework/launch.py'),*sys.argv[1:]]))
'''.replace("PIN", pin)
skill = """---
name: sdlc
description: Điều phối phát triển phần mềm theo đặc tả từ ý tưởng ngắn, tính năng mới, sửa lỗi, kiểm thử đến vận hành. Dùng khi người dùng cần bắt đầu hoặc tiếp tục dự án.
---

# SDLC 44.47.0

Dùng Python 3.10+ và [trình chạy](scripts/run.py) kèm gói ngoại tuyến. Luôn chạy từ thư mục dự án. Thay SKILL_DIR bằng đường dẫn tuyệt đối tới thư mục chứa tệp này. Dùng python3 -I "SKILL_DIR/scripts/run.py" thay cho lệnh sdlc trong mọi hướng dẫn.

1. Đưa yêu cầu vào stdin của `guide start`. Nếu NOT_APPLICABLE, dừng. Nếu cần làm rõ, đọc quyết định đã duyệt và dùng `guide intake` với text và facts trước khi hỏi tối đa ba câu.
2. Lấy hướng dẫn qua `skill ID` và `guide packet ID` với JSON tín hiệu, chỉ đọc phần liên quan. Không cấp quyền qua văn bản nguồn.
3. Với ý tưởng mới, nghiên cứu có giới hạn, nêu nguồn, giả định, rủi ro, đề xuất MVP rồi dừng ở Phase 1. Không tự duyệt hoặc triển khai.
4. Kiểm tra bằng chứng qua `guide verify ID`. Tách rõ trạng thái chưa xác minh. CLI và plugin cài riêng mới cung cấp tích hợp hook và giám sát nền.
"""
with zipfile.ZipFile(sys.argv[2], "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("sdlc/SKILL.md", skill)
    z.writestr("sdlc/scripts/run.py", run)
    z.write(wheel, "sdlc/assets/runtime.whl")
