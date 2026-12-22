# Giám sát Codex trên Windows và WSL2

Chạy [lệnh PowerShell mới](../INSTALL-WSL.md) kể cả trên bản cài cũ. Gói CLI v39 giữ nguyên. Công cụ bổ sung nằm tại `~/.local/share/sdlc-code`. Dùng Codex CLI Linux đăng nhập ChatGPT theo mặc định, không dùng CODEX_HOME tùy chỉnh hoặc API key. CLI phải hỗ trợ exec --json, --ignore-user-config và resume.

Windows tạo Scheduled Task cho người dùng hiện tại, quyền Limited, chạy ngay, khi đăng nhập và mỗi 5 phút. Máy cần bật, thức, có mạng và người dùng còn đăng nhập. Task có thể khởi động WSL khi cửa sổ Ubuntu đã đóng. Không chạy khi tắt máy. Mỗi lượt tick chỉ gọi mô hình khi đến hạn và có việc đã duyệt. Worker này tách khỏi hàng đợi đề xuất văn bản của sdlc ai watch, không tự nhận các phiên IDE, chat hoặc Codex khác.

## Nghiệm thu trong Ubuntu

```bash
sdlc-code status
codex login status
sdlc-code verify --approve
```

Nếu xác thực lỗi, đăng nhập lại bằng `codex login`. Verify dùng hạn mức thật tối đa hai lượt trong Git tạm. Nó tạo tệp chứa giá trị ngẫu nhiên, xóa tệp, rồi yêu cầu đúng UUID phiên khôi phục giá trị từ ngữ cảnh. Thư mục thử được xóa sau kiểm thử. Codex có thể lưu lịch sử. PASS không chứng minh đã trải qua một kỳ reset thật.

## Bắt đầu công việc

Ở thư mục gốc Git sạch, đã có commit, chỉ dùng dự án đáng tin cậy và được phép gửi cho Codex. Ví dụ sau sẽ sửa code và dùng hạn mức của bạn.

```bash
sdlc-code start --approve "Chỉ thêm unit test cho hàm tính tổng, chạy test rồi dừng. Không commit hay push."
sdlc-code status
```

Một nhiệm vụ mỗi người dùng. Chỉ thị cần nêu phạm vi và điều kiện dừng. Chế độ workspace-write cho phép sửa cả thư mục dự án. Không có bộ lọc đường dẫn theo prompt, không tự kiểm tra gate của 121 skill. Không đưa secrets vào prompt hoặc dự án. Lệnh start chạy lượt đầu ở foreground, để lệnh kết thúc trước khi đóng terminal.

- WAITING giữ UUID nếu đã có phiên. Chờ cửa sổ bị giới hạn hồi, kiểm tra lại sau 15 phút khi thiếu mốc reset. Chỉ tự tiếp tục sau lỗi giới hạn rõ ràng và quota xác nhận LIMITED hoặc khi chưa bắt đầu và đã biết hết quota. Kiểm tra lại AVAILABLE trước mỗi lần gọi.
- PAUSED khi xác thực lỗi, quota không rõ, kết quả bất định, tiến trình bị ngắt hoặc tệp đã thay đổi. Xem git status và git diff trong dự án. Chạy `sdlc-code retry --approve` tại gốc ban đầu nếu đã đối chiếu. Tối đa 4 lượt mỗi việc, mỗi lượt 30 phút. Không tự chạy lại lượt thiếu UUID sau khi đã gọi.
- DONE chỉ xác nhận Codex đã kết thúc lượt. Kiểm tra diff, test và nghiệm thu riêng.
- `sdlc-code cancel` hủy giữa các lượt. Không thu hồi yêu cầu đang chạy. Không hoàn tác file.

Trạng thái và lịch sử nằm ở `~/.local/state/sdlc-ai/coding`. job.json có prompt dạng rõ. Không chia sẻ tệp này. Checkpoint lưu dấu kiểm tra nội dung file Git và file chưa track không bị ignore, không sao lưu file. Tránh submodule, file đặc biệt, thay đổi tài khoản hoặc sửa song song. Không dùng cho deploy hoặc thao tác không thể đảo ngược.

Kiểm tra lịch theo đúng tên đã in cuối trình cài trong PowerShell. Dùng Disable-ScheduledTask hoặc Unregister-ScheduledTask với đúng TaskName để tắt hoặc xóa lịch.

```powershell
Get-ScheduledTask -TaskName 'SDLC-Codex-*' | Get-ScheduledTaskInfo
```

## Biên bản kiểm thử

- Linux, 361 kiểm thử unittest đạt, gồm 7 kiểm thử coding. Chạy lại bằng `python3 -m unittest discover -s tests`.
- `bash tests/coding-smoke.sh` đạt với Codex giả lập, qua CLI đã cài, file dở, chờ quota và phục hồi ở tiến trình mới.
- PowerShell 7.4 kiểm tra cú pháp và chọn distro đạt. Payload Ubuntu thử với apt và đăng nhập giả lập, plugin thật. Chưa chạy Task Scheduler trên Windows.
- Codex CLI 0.172.0-alpha.2 thật nhận cùng UUID ở exec và exec resume, cả hai lượt bị từ chối làm mới đăng nhập. Quota UNKNOWN. Verify dừng trước khi gọi. Chưa nghiệm thu ghi file thật hoặc hồi hạn mức thật.
- Để nghiệm thu cuối, kiểm tra LastTaskResult bằng 0 sau một lượt chạy, verify phải PASS. Khi gặp giới hạn tự nhiên, ghi lại WAITING, mốc reset, UUID, số lượt và kết quả sau kỳ hồi. Kiểm tra không chạy trùng, giữ đúng UUID nếu đã có, file đúng và test qua. Không cố tiêu hết hạn mức để thử.
