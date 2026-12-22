# Quản lý AI cục bộ v43.23.0

Supervisor dành cho **một người dùng trên một máy**, chạy tác vụ tạo đề xuất văn bản theo các bước đã duyệt. Mỗi tác vụ chọn một trong 121 skill. Supervisor chuyển chỉ dẫn skill, nội dung các file được chọn, bước hiện tại và tối đa hai kết quả gần nhất đến adapter. Mỗi lần thử dùng phiên mới. Việc áp dụng code, kiểm tra gate, nghiệm thu sản phẩm và deploy vẫn thuộc quy trình SDLC của dự án. Trạng thái COMPLETED chỉ xác nhận đã nhận đủ kết quả văn bản. Không có quyền phát hành tự động.

## Dùng thử với dự án đã onboard

Dùng Python 3.10+ với SQLite hỗ trợ JSON. Ví dụ chạy trên Linux từ gốc bản phân phối, với dự án riêng đã có README.md và .spec/project.json. Xem [hướng dẫn cài đặt](../../audit/GUIDE-v32.md) và sử dụng wheel 43.23.0. Nếu chưa onboard, dùng `sdlc --root ../my-app onboard LOCAL`. Chỉ sử dụng dữ liệu được phép đưa vào mô hình. Kiểm tra cả nội dung file và adapter trước khi duyệt.

```sh
APP="$(cd ../my-app && pwd)"
TOOL="$PWD/examples/supervisor"
chmod +x "$TOOL/ollama.py"
mkdir -p -m 700 "$HOME/.config/sdlc-local"
CFG="$HOME/.config/sdlc-local/account.json"
# Ví dụ cho mô hình đã cài trong Ollama cục bộ. Không ghi đè cấu hình đang dùng.
test ! -e "$CFG" && printf '{"account":"LOCAL","provider":"ollama","model":"qwen3:8b","adapter":"%s/ollama.py","tokens":500000,"micro_usd":0}\n' "$TOOL" > "$CFG"
sdlc --root "$APP" ai init "$CFG" 100000
sdlc --root "$APP" ai add "$TOOL/task.json"
sdlc --root "$APP" ai inspect REVIEW-01
```

Kiểm tra spec, file, quyền chia sẻ, model, hạn mức và giá trị basis in ra. Thay BASIS bằng digest vừa duyệt. Lệnh watch hoạt động đến khi nhận stop hoặc bị đóng. Dùng terminal thứ hai để kiểm tra, dừng hoặc thay đổi trạng thái.

```sh
sdlc --root "$APP" ai approve REVIEW-01 BASIS
sdlc --root "$APP" ai watch 30
```

```sh
sdlc --root "$APP" ai dashboard
sdlc --root "$APP" ai overview
sdlc --root "$APP" ai history
sdlc --root "$APP" ai output REVIEW-01
sdlc --root "$APP" ai stop
```

`tick` chỉ xử lý tối đa một bước. `start` gỡ cờ dừng dự án, sau đó cần chạy lại watch nếu đã thoát. `stop-all` ngăn cấp việc mới cho mọi dự án đã đăng ký. `freeze` và `thaw` tác động tới tài khoản dùng chung. Các lệnh dừng không thu hồi được yêu cầu đã gửi. `pause ID` và `cancel ID` chỉ áp dụng giữa các lượt. Dùng `inspect` và `approve` để tiếp tục sau pause. Lịch sử CLI hiển thị 500 sự kiện gần nhất.

## Codex

Adapter thử nghiệm [codex_adapter.py](codex_adapter.py) yêu cầu Codex CLI tương thích trên POSIX đã đăng nhập ChatGPT. Dùng lệnh sau để chỉ kiểm tra hạn mức trước khi quyết định kích hoạt.

```sh
python3 examples/supervisor/codex_adapter.py --quota
```

Để sử dụng, chọn trước khi init một dự án mới, đặt provider thành codex, account thành một bí danh ổn định cho đúng tài khoản, model thành tên model được hỗ trợ và adapter là đường dẫn tuyệt đối đến codex_adapter.py có quyền thực thi. Kiểm tra đúng tài khoản mặc định của tài khoản hệ điều hành chạy worker. Worker chỉ truyền PATH và SYSTEMROOT, không chuyển API key hoặc CODEX_HOME tùy chỉnh. Không đổi tài khoản giữa các lần chạy. Không dùng adapter này cho API trả phí. Lệnh chạy Codex ở chế độ read-only, ephemeral trong thư mục tạm với cấu hình người dùng bị bỏ qua. Đây không phải cách ly toàn bộ filesystem. Chỉ chạy adapter đáng tin cậy với tài khoản hệ điều hành giới hạn quyền. Không thực thi kết quả mô hình như mã.

Adapter kiểm tra hai cửa sổ qua account/rateLimits/read trước mỗi lần chạy. Nếu cả hai đã cạn, chờ thời điểm reset muộn nhất. Thiếu thời điểm thì watch kiểm tra lại theo chính sách [v39](PLATFORM.md). Nếu không đọc được hạn mức, adapter Codex trả UNKNOWN, worker đóng băng tài khoản và pause việc hiện tại. Xử lý xác thực, kiểm tra lại --quota, thaw rồi duyệt lại. Không suy ra số token còn lại từ tỷ lệ sử dụng. Nếu giới hạn xuất hiện giữa lúc gọi model và kết quả chưa rõ, đối chiếu thủ công.

## Phục hồi và ngân sách

- Tác vụ mẫu [task.json](task.json) có ID duy nhất, bước theo thứ tự, priority lớn chạy trước, depends chỉ nhận ID đã tạo. Chỉ cấp việc khi mọi phụ thuộc COMPLETED. Tối đa một bước mỗi slot, mặc định một slot mỗi dự án. Tránh chia việc có phụ thuộc thực tế thành các task độc lập.
- Giới hạn tokens và micro_usd trong task là mức giữ chỗ cho **mỗi lần gọi**. Cap dự án và tài khoản là tổng từ lúc đăng ký. Dùng cùng bí danh và cùng cấu hình cho các dự án chung tài khoản. `ai budget PROJECT_TOKENS ACCOUNT_TOKENS ACCOUNT_MICRO_USD` thay đổi cap, không xóa số đã dùng. Một USD bằng một triệu micro USD. Không tự tăng hạn mức. Adapter tích hợp khai báo 0 cho phí gọi trực tiếp trên máy hoặc gói thuê bao, chưa tính điện, phí thuê bao hay hóa đơn. Nhà cung cấp có thể trả mức dùng cao hơn dự kiến. Khi đó hệ thống ghi nhận thực tế, khóa tài khoản và dừng tác vụ. Không bảo đảm giới hạn cứng từng lời gọi.
- Khi adapter xác nhận chưa bắt đầu và trả QUOTA, hệ thống giữ nguyên số bước đã xong. `ai quota limited RESET_UNIX` ghi nhận hạn mức theo thời điểm UTC tính bằng giây. Bỏ mốc nếu chưa biết. Sau khi kiểm tra nguồn, `ai quota available` đánh thức các job cùng tài khoản. Việc này không vô hiệu hóa kiểm tra trước khi gọi của Codex. Sau 3 lần từ chối liên tiếp phải duyệt lại.
- Nếu tiến trình bị ngắt, chạy lại watch với cùng đường dẫn dự án và kho trạng thái. Bước đã lưu không chạy lại. Worker có 110 giây cho adapter và lease 135 giây. Sau khi lease hết, yêu cầu chưa rõ chuyển NEEDS_RECONCILIATION và giữ ngân sách. Xem log provider trước khi dùng `ai reconcile ID TOKENS MICRO_USD` để ghi số thực tế rồi duyệt lại hoặc hủy. Không tự thử lại yêu cầu không rõ kết quả.
- File đầu vào thay đổi trước khi chạy khiến task STALE. Kiểm tra thay đổi rồi duyệt basis mới nếu chưa xong bước nào. Nếu đã có kết quả từ phiên bản cũ, tạo task mới. Nếu thay đổi ngay trong lúc chạy, kết quả bị loại. Chỉ file đã khai báo, .spec/project.json và chỉ dẫn skill được theo dõi. Khai báo cả đặc tả và quyết định liên quan trong files.
- Lưu trạng thái trong SQLite WAL ở ~/.local/state/sdlc-ai hoặc thư mục tuyệt đối chỉ chủ sở hữu truy cập do SDLC_STATE_DIR chỉ định. Đặt ngoài mọi repo. Không có mã hóa tự động, phân quyền nhiều người dùng hay đồng bộ nhiều máy. Cần bảo vệ máy và sao lưu bằng SQLite backup. Adapter được ghim SHA-256 tại init. Khi thay đổi executable cần kế hoạch chuyển cấu hình và đối chiếu các việc đang mở trước khi chuyển.
- Chạy nền tùy chọn với [systemd user unit](sdlc-watch.service). Sao chép về ~/.config/systemd/user, sửa hai đường dẫn tuyệt đối và PATH rồi chạy `systemctl --user daemon-reload` và `systemctl --user enable --now sdlc-watch.service`. Dùng `systemctl --user disable --now sdlc-watch.service` để gỡ lịch. Hoạt động ngoài phiên đăng nhập phụ thuộc chính sách máy. Khi máy tắt, không có tiến trình chạy. Không tự cài service.
