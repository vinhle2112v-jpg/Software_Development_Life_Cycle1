# Plugin & Agent Integration 32.11.0

Bản tích lũy dùng chung cho mọi dự án. Mỗi dự án tự định nghĩa scope, quy tắc, dữ liệu và người có thẩm quyền. Các ví dụ chỉ là dữ liệu thử. Tên và ID chuẩn nằm trong [danh mục 30 thành phần](modules.json).

| Mốc | Thành phần | Kết quả kiểm tra được |
|---|---|---|
| 11.0.0 | PLG-01…05 | Đóng gói, manifest, cài, nâng cấp và di chuyển, gỡ và hoàn tác |
| 11.1.0 | AGT-01…07 | Nhận diện host, adapter, năng lực, khởi động, nạp từng skill, chỉ dẫn, bàn giao |
| 11.2.0 | UX-01…05 và PRJ-01…05 | CLI, câu tự nhiên, lệnh, duyệt, tiến độ, tạo dự án, tiếp nhận, workspace, cấu hình và cách ly |
| 11.3.0 | INT-01…05 | Gửi sự kiện, hook, công cụ MCP, Git và kiểm soát quyền |
| 11.4.0 | OPS-01…03 | Tương thích phiên bản, chẩn đoán, phân phối và gói mở rộng |

## Chạy lần đầu

Dùng Python 3.10+ có SQLite. Ví dụ shell POSIX dưới đây bắt đầu ở thư mục sdlc-skills đã giải nén. Đặt môi trường Python bên ngoài repo. Dùng thư mục dự án mới để thử.

~~~sh
python3 -B launch.py doctor
python3 -m venv ../sdlc-env
. ../sdlc-env/bin/activate
python3 -m pip install --no-index dist/sdlc_framework_local-32.11.0-py3-none-any.whl
mkdir ../demo-sdlc
cd ../demo-sdlc
sdlc install --agent codex --mode standard --dry-run
sdlc install --agent codex --mode standard
sdlc init DEMO-01
sdlc doctor
sdlc ask "Nghiên cứu yêu cầu xuất báo cáo"
sdlc skill sdlc
~~~

Host phải tìm thấy sdlc trong PATH. Có thể chạy trực tiếp python3 /đường/dẫn/launch.py từ dự án để thử CLI. Nếu chỉ định thư mục, đặt --root DIR trước lệnh. Dùng onboard SCOPE thay init cho repo có sẵn. Xác minh phát hiện ban đầu trong .spec/project.json trước khi duyệt baseline. OBSERVED và UNVERIFIED chưa phải bằng chứng đã duyệt. Lệnh ask và các lệnh ý định trong [danh mục](commands.json) trả về đề xuất. Agent đọc skill được chọn, lấy tài liệu cần thiết qua lệnh skill NAME RELATIVE_DOC và xin quyết định khi thiếu đầu vào.

## Chọn một cách tích hợp cho mỗi host

* Cài theo dự án như trên. Minimal chỉ có bộ điều phối, standard có thêm 7 đầu mối phase, full hiển thị 121 skill. Tất cả dùng cùng runtime. Xem [thư mục host](hosts.json). Dùng agent detect hoặc chỉ định --agent. Chọn generic nếu host không hỗ trợ tự tìm skill. Với generic, đọc .sdlc/entries qua host. Dùng --instructions khi muốn thêm hướng dẫn vào tệp dự án được hỗ trợ. --workspace áp dụng tại gốc đã chọn, --global nhắm thư mục người dùng. Kiểm tra trước bằng --dry-run.
* Cài plugin gốc từ marketplace cục bộ. Cài wheel như trên và chạy nhóm lệnh tương ứng tại gốc gói đã giải nén. Giữ nguyên thư mục nguồn. Plugin cung cấp đầu mối sdlc để nạp các skill theo nhu cầu. Gỡ plugin qua trình quản lý của host.

~~~sh
codex plugin marketplace add "$PWD" --json
codex plugin add sdlc-framework@sdlc-local --json
~~~

~~~sh
claude plugin marketplace add "$PWD"
claude plugin install sdlc-framework@sdlc-local --scope user
claude plugin list
~~~

Đã thử cài cục bộ trên Linux với hai CLI. Copilot, Cursor, Gemini và OpenCode đã kiểm tra cấu trúc tệp trong thư mục thử. Cần xác minh cách host thực tế nạp các tệp. Chưa kiểm thử Windows, macOS, hội thoại mô hình trực tiếp hay phát hành lên kho công khai.

## Bảo trì bản cài theo dự án

Chỉ chạy trong kho tin cậy. Sao lưu riêng dữ liệu, cấu hình và sổ Governance. Loại .sdlc/undo.json khỏi Git vì có thể chứa bản sao chỉ dẫn riêng. Xem .sdlc/installation.json và .spec/framework.lock. Dùng update --check để xem thay đổi từ gói cục bộ. Dùng update --mode full để đổi chế độ. Không tự tải phiên bản mới. Nếu doctor báo ATTENTION hãy kiểm tra các tệp chỉnh tay trước. uninstall gỡ phần do trình cài quản lý. rollback hoàn tác thao tác cài gần nhất còn snapshot, không hoàn tác nghiệp vụ hay hạ phiên bản wheel.

Với bản chép tay 10.3.0, hoàn tất các phiên đang mở và giữ môi trường cũ để tra cứu. Chạy migrate --agent codex --dry-run rồi migrate --agent codex trên bản sao repo. Kiểm tra doctor và git status. Nếu cần chạy rollback trước thay đổi kế tiếp. Chỉ di chuyển các tệp nhận diện được theo [dấu vết bản cũ](legacy.json).

## Hợp đồng và quyền thực thi

[Liên kết 121 skill](bindings.json) được ghi trong Skill Contract 1.8. Mỗi loại dưới đây có contracts/NAME.schema.json và examples/NAME.json. Dùng sdlc integration-check adapter integration/examples/adapter.json từ gốc gói để thử.

| Hợp đồng | Bên cung cấp và bên kiểm tra |
|---|---|
| plugin | Gói khai báo phiên bản và điểm vào cho trình cài |
| installation | Trình cài ghi phạm vi và tệp để chẩn đoán hoặc khôi phục |
| adapter | Host khai báo danh tính, phiên và thao tác cho bridge 1.1 |
| capability | Hồ sơ năng lực cho bước chọn host |
| command | Bộ định tuyến ánh xạ lệnh tới ý định |
| configuration | Bộ nạp kiểm tra giới hạn và điều cấm |
| hook | Host chọn sự kiện và mức kiểm soát |
| tool | MCP công bố công cụ và phạm vi |
| handoff | Host nhận đối chiếu phiên, baseline, quyền và ngân sách |
| extension | Bộ mở rộng kiểm tra loại và dữ liệu trước khi bật |

Dùng agent list, agent capabilities codex, agent configure codex và agent verify FILE để chuẩn bị manifest. Host phải xác thực danh tính độc lập. Một trường verified trong JSON không chứng minh người dùng đã đăng nhập. Bảo vệ thư mục Governance bằng quyền hệ điều hành. Chặn agent tự sửa policy hoặc tự chọn danh tính người duyệt. Dùng tài khoản riêng cho hành động đặc quyền.

Lệnh config tổng hợp .sdlc/config/{organization,user,workspace,project,feature,execution}.json, cộng các điều cấm và lấy giới hạn chặt nhất. Dùng workspace để xem repo và workspace FILE để kiểm tra bản đồ đường dẫn tương đối. Gói mở rộng chỉ mang dữ liệu. Thử extension validate FILE, extension install FILE rồi extension enable ID. Có thể list, disable và remove. Các mẫu trong extensions/ bao gồm technology, domain, organization, tool và agent.

## Điều phối và bàn giao

Đọc [hướng dẫn runtime](../skills/sdlc/README.md) và [Governance](../shared/governance-contract/README.md) để chuẩn bị sổ và sự kiện. GOV là thư mục sổ cho dự án. PROJECT, REQUEST, ADAPTER, EVENT và RECEIVER là đường dẫn JSON. RUN là ID yêu cầu. Dùng manifest adapter 1.1 cho bridge. Ví dụ adapter 1.0 chỉ dành cho runtime cũ. Gọi trực tiếp sdlc.py sẽ bỏ qua lớp kiểm tra của bridge.

~~~sh
sdlc plan PROJECT REQUEST
sdlc preflight FILE
sdlc run GOV PROJECT REQUEST ADAPTER EVENT
sdlc progress GOV ACTOR SCOPE RUN
sdlc report GOV ACTOR SCOPE RUN md
~~~

Gửi lần lượt sự kiện create, dispatch và kết quả với seq đúng. Agent hoặc host thực hiện thao tác được cho phép rồi trả bằng chứng. Các lệnh pause, checkpoint, resume, cancel dùng cùng dãy đối số như run. Với tác động bên ngoài chưa rõ, đối chiếu kết quả trước khi thử lại. Xem [nghiệm thu và phản hồi](../shared/reporting/README.md) để lưu quyết định của người duyệt và theo dõi sửa đổi.

Bàn giao khi PAUSED, PLANNED, WAITING_INPUT hoặc BLOCKED. Với Git hãy giữ worktree sạch, lưu gói ngoài repo. Dùng handoff GOV PROJECT RUN RECEIVER > ../packet.json rồi verify-handoff GOV PROJECT RUN RECEIVER ../packet.json. Host nhận kiểm tra lại trạng thái và lập kế hoạch trong phiên được cấp quyền. Gói không chuyển quyền. Muốn tiếp tục phiên cũ phải giữ đúng adapter của phiên đó.

Các truy vấn git status, revision, diff, history, branch, tags, worktrees chỉ đọc. git trailers FEATURE TASK REQUIREMENT RULE SPEC RUN sinh nội dung liên kết để người dùng kiểm tra trước khi commit.

## Hooks và MCP stdio

[Danh mục hook](hooks.json) mô tả 24 điểm tích hợp. Dùng hook NAME để xem hoặc hook NAME FILE để kiểm tra đầu vào. Chỉ những thao tác qua runtime đã gắn kiểm tra mới bị chặn tại đó. Host phải đăng ký callback riêng. [Ví dụ Claude](examples/claude-hooks.json) gọi host-hook cho một số thao tác ghi. Hook không cách ly shell và không bao phủ mọi công cụ. Dùng sandbox cùng quyền tệp ở host khi cần cưỡng chế.

Đặt thư mục làm việc đúng dự án hoặc thêm --root DIR trước mcp trong [cấu hình mẫu](examples/mcp.json). Khởi động lại kết nối khi đổi quyền hoặc phiên.

| Lệnh sau sdlc | Số công cụ | Phạm vi |
|---|---:|---|
| mcp | 6 | Tra cứu skill, dự án, baseline, kế hoạch, ngữ cảnh và lệnh |
| mcp GOV ACTOR | 15 | Thêm truy vấn sổ đã khởi tạo đúng scope, gồm tiến độ, truy vết và báo cáo đã lưu |
| mcp GOV ACTOR --bridge REQUEST ADAPTER | 22 | Thêm kiểm tra quyền, đăng ký artifact, bằng chứng, thay đổi, checkpoint, phản hồi và yêu cầu duyệt |

Chỉ mở bridge cho agent có mcp_bridge trong policy và manifest, file_read và quyền phù hợp với bước RUNNING. Bảy công cụ bổ sung nhận payload dạng chuỗi JSON ngắn, ví dụ {} cho kiểm tra quyền hoặc {"id":"review1","source":"host"} để yêu cầu duyệt. Chỉ ghi PENDING_HUMAN_REVIEW cho phản hồi và yêu cầu duyệt. Người có quyền xử lý bằng feedback và acceptance. Dùng report để cập nhật bản lưu. MCP không cấp công cụ tự duyệt, đẩy mã hoặc triển khai. Xem [danh mục công cụ](tools.json).

## Tự kiểm tra từ mã nguồn

~~~sh
python3 -B -m unittest discover -s tests
python3 -B skills/sdlc/examples/demo.py
python3 -B examples/reporting/demo.py
python3 build_local.py
~~~

Chạy từ gốc gói. Build tạo lại wheel cục bộ. Các demo dùng dữ liệu ví dụ độc lập với cấu hình dự án.
