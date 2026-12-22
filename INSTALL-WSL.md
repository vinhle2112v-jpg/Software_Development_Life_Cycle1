# Cài SDLC v39 và Codex trên Windows

Dùng Windows 11 hoặc Windows 10 22H2 có hỗ trợ WSL2, bật ảo hóa CPU, có Internet và quyền quản trị. Mở **Windows PowerShell 64-bit → Run as administrator** bằng chính tài khoản bạn sẽ dùng. Dán cả dòng sau một lần.

```powershell
& { $p = Join-Path $env:TEMP ("sdlc-" + [guid]::NewGuid() + ".ps1"); Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/vinhle2112v-jpg/Software_Development_Life_Cycle1/eee59fe6c1046c5426131fb1cc6be3015af166fd/install-wsl.ps1' -OutFile $p -ErrorAction Stop; if ((Get-FileHash $p -Algorithm SHA256).Hash -ne '301026f288cc8cecf03daae744151f187ba678288dc868762e8dc6cc90ee5a24') { throw 'SHA256 mismatch' }; powershell.exe -NoProfile -ExecutionPolicy Bypass -File $p }
```

Lệnh kiểm tra SHA-256 của [script](install-wsl.ps1) trước khi chạy. ExecutionPolicy chỉ áp dụng cho tiến trình cài. Trình cài Codex và các gói hệ thống tải từ mạng khi cần.

## Bảy bước

1. Bật tính năng Windows, cập nhật WSL, ưu tiên Ubuntu-24.04, Ubuntu hoặc Ubuntu-22.04 chạy WSL2. Nếu thiếu, đặt phiên bản mặc định cho distro mới là 2 và cài Ubuntu-24.04. Khi được nhắc, chọn **Restart** rồi đăng nhập lại cùng tài khoản. Windows chạy bản sao trong `%LOCALAPPDATA%\SDLC-Setup` qua HKCU RunOnce một lần. Nếu chính sách chặn RunOnce, chạy lại lệnh trên. Tạo tài khoản Linux nếu được hỏi.
2. Nhập mật khẩu sudo khi Ubuntu yêu cầu (không hiện ký tự). Cài công cụ hệ thống và Python ≥ 3.10. Tạo thư mục công cụ, dự án và vùng lưu trạng thái riêng.
3. Dùng Codex CLI hiện có hoặc cài từ chatgpt.com. Đăng nhập ChatGPT trong trình duyệt nếu cần. Giữ nguyên phiên đăng nhập sẵn có.
4. Tải framework vào `~/tools/Software_Development_Life_Cycle1`, cố định bản cài mới ở commit `654169a`. Kiểm tra SHA-256 của ZIP và wheel. Nếu bản cũ khác nguồn hoặc các tệp cần dùng đã thay đổi, xem lại và sao lưu trước khi di chuyển thư mục cũ rồi chạy lại.
5. Cài CLI vào `~/.venvs/sdlc39`, kiểm tra bằng doctor và thêm PATH vào `~/.bashrc`.
6. Đăng ký marketplace `sdlc-local` và kiểm tra plugin `sdlc-framework` đã bật. Nếu CLI cũ thiếu lệnh plugin, cập nhật Codex rồi chạy lại.
7. Đọc hạn mức. AVAILABLE là còn hạn mức, LIMITED là chạm giới hạn, UNKNOWN là chưa xác định được. Kiểm tra bằng `/status` trong Codex nếu cần.

Khi thấy **Setup complete**, mở cửa sổ Ubuntu mới của đúng distro đã in ở bước 1. Có thể kiểm tra lại bằng các lệnh sau.

```bash
sdlc version
sdlc doctor
codex plugin list -m sdlc-local
```

Kỳ vọng phiên bản 39.0.0, health OK, 121 skill, 30 module và plugin installed, enabled. Chưa chọn dự án, chạy tác vụ AI hay bật lịch tự động. Nếu lỗi, xử lý thông báo tại bước dừng rồi chạy lại cùng lệnh.

## Kiểm thử trước khi phát hành

Chạy `pwsh -NoProfile -File tests/install-wsl.tests.ps1` để kiểm tra cú pháp và chọn distro. Trên máy Windows thử nghiệm, kiểm tra cài mới qua khởi động lại, đăng nhập, sau đó chạy lại để xác nhận không thêm PATH hoặc marketplace trùng. Thử cả trường hợp có Ubuntu WSL2 sẵn.
