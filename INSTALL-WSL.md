# Cài SDLC v44.47.0 và Codex trên Windows

Dùng Windows 11 hoặc Windows 10 22H2 có hỗ trợ WSL2, bật ảo hóa CPU, có Internet và quyền quản trị. Mở **Windows PowerShell 64-bit → Run as administrator** bằng chính tài khoản bạn sẽ dùng. Dán cả dòng sau một lần.

```powershell
& { $p = Join-Path $env:TEMP ("sdlc-" + [guid]::NewGuid() + ".ps1"); Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/vinhle2112v-jpg/Software_Development_Life_Cycle1/63449c1b74fb912231444c0fb979e95735a0a2b7/install-wsl.ps1' -OutFile $p -ErrorAction Stop; if ((Get-FileHash $p -Algorithm SHA256).Hash -ne 'ffda927579b83dcdcb33d7f7186460c84791b31297c59d54cdf3e7d6c8ce12af') { throw 'SHA256 mismatch' }; powershell.exe -NoProfile -ExecutionPolicy Bypass -File $p }
```

Lệnh kiểm tra SHA-256 của [script](install-wsl.ps1) trước khi chạy. ExecutionPolicy chỉ áp dụng cho tiến trình cài. Trình cài Codex và các gói hệ thống tải từ mạng khi cần.

## Bảy bước

1. Bật tính năng Windows, cập nhật WSL, ưu tiên Ubuntu-24.04, Ubuntu hoặc Ubuntu-22.04 chạy WSL2. Nếu thiếu, đặt phiên bản mặc định cho distro mới là 2 và cài Ubuntu-24.04. Khi được nhắc, chọn **Restart** rồi đăng nhập lại cùng tài khoản. Windows chạy bản sao trong `%LOCALAPPDATA%\SDLC-Setup` qua HKCU RunOnce một lần. Nếu chính sách chặn RunOnce, chạy lại lệnh trên. Tạo tài khoản Linux nếu được hỏi.
2. Nhập mật khẩu sudo khi Ubuntu yêu cầu (không hiện ký tự). Cài công cụ hệ thống và Python ≥ 3.10. Tạo thư mục công cụ, dự án và vùng lưu trạng thái riêng.
3. Dùng Codex CLI hiện có hoặc cài từ chatgpt.com. Đăng nhập ChatGPT trong trình duyệt nếu cần. Giữ nguyên phiên đăng nhập sẵn có.
4. Tải framework vào `~/tools/Software_Development_Life_Cycle1`, cố định bản cài mới ở commit `db87a02`. Kiểm tra SHA-256 của ZIP và wheel. Nếu bản cũ khác nguồn hoặc các tệp cần dùng đã thay đổi, xem lại và sao lưu trước khi di chuyển thư mục cũ rồi chạy lại.
5. Cài CLI vào `~/.venvs/sdlc44`, kiểm tra bằng doctor và thêm PATH vào `~/.bashrc`.
6. Đăng ký marketplace `sdlc-local` và kiểm tra plugin `sdlc-framework` đã bật. Nếu CLI cũ thiếu lệnh plugin, cập nhật Codex rồi chạy lại.
7. Đọc hạn mức. AVAILABLE là còn hạn mức, LIMITED là chạm giới hạn, UNKNOWN là chưa xác định được. Kiểm tra bằng `/status` trong Codex nếu cần.

Khi thấy **Setup complete**, mở cửa sổ Ubuntu mới của đúng distro đã in ở bước 1. Có thể kiểm tra lại bằng các lệnh sau.

```bash
sdlc version
sdlc doctor
codex plugin list -m sdlc-local
```

Kỳ vọng phiên bản 44.47.0, health OK, 121 skill, 30 module và plugin installed, enabled. Trình cài đăng ký [giám sát viết code](automation/README.md) trong Task Scheduler. Máy chưa có nhiệm vụ sẽ ở trạng thái IDLE. Chạy lại lệnh mới để nâng cấp bản cài trước. Nếu lỗi, xử lý thông báo tại bước dừng rồi chạy lại cùng lệnh.

## Kiểm thử trước khi phát hành

Chạy `pwsh -NoProfile -File tests/install-wsl.tests.ps1` để kiểm tra cú pháp và chọn distro. Trên máy Windows thử nghiệm, kiểm tra cài mới qua khởi động lại, đăng nhập, sau đó chạy lại để xác nhận không thêm PATH hoặc marketplace trùng. Thử cả trường hợp có Ubuntu WSL2 sẵn.

## Nâng cấp v39, v41 và v43

Dừng worker, đối chiếu việc đang chạy và sao lưu trước khi đổi phiên bản. Bản cài ở detached HEAD 654169a, 12020a9 hoặc db87a02 sạch sẽ được nâng cấp, giữ lại môi trường ảo cũ. Các nhánh tự quản lý hoặc tệp khác bản chuẩn cần kiểm tra riêng. Mở terminal Ubuntu mới. Dùng `sdlc conversation help` và xem [hướng dẫn hội thoại](shared/conversation/README.md). Nếu đã cài các wrapper skill riêng trong dự án, chạy `sdlc update --dry-run` rồi kiểm tra và áp dụng `sdlc update` tại dự án đó.

Đọc [cách kích hoạt bộ nhớ và tư vấn](shared/advisory/README.md). Ghi nhớ mặc định tắt. Trong dự án đã onboard, chạy `sdlc memory enable` một lần rồi mở Codex, xem xét và tin cậy hook qua `/hooks`.

Kiểm tra thêm bằng `sdlc guide stocktake` và `sdlc guide benchmark`. Mở Codex ở thư mục dự án rồi thử `$sdlc Tôi muốn xây dựng HRM.`
