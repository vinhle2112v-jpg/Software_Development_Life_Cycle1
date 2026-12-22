# Điều phối AI v43.23.0

Đây là bản tích hợp thử nghiệm cục bộ cho một chủ máy, trước cổng nghiệm thu v40. Dữ liệu tài khoản, nội dung dự án, prompt, cơ sở dữ liệu và khóa không thuộc bộ phân phối. Chỉ cài trên máy và thư mục tin cậy. Xem [hướng dẫn cài và chạy](README.md).

## Nâng cấp an toàn

1. Dừng mọi watch hoặc service phiên bản trước. Đối chiếu các tác vụ RUNNING và mọi yêu cầu chưa rõ chi phí. Sao lưu riêng cả thư mục SDLC_STATE_DIR sau khi các kết nối đã đóng. Giữ CLI cũ.
2. Từ source, chạy `python3 setup_project.py ../my-app --env ../venv39 --apply` với cùng scope của dự án. Đặt bin của môi trường mới trên PATH. Kiểm tra `sdlc version`.
3. Từ dự án, chạy `sdlc ai check`. SQLite v1 sẽ tự sao lưu vào before-v2.sqlite rồi chuyển lên schema 2. Bước đầu bị chặn nếu còn RUNNING hoặc đã có tệp sao lưu cùng tên. Không dùng v33 truy cập trực tiếp kho v2.
4. Chạy `sdlc ai status` và `sdlc ai inspect ID`. Nếu chỉ tiêu đề version trong SKILL.md thay đổi từ 33.0.0 sang 43.23.0, job đang dở có thể tiếp tục sau khi STALE và duyệt lại basis mới. Các đầu vào khác thay đổi sau khi đã có kết quả yêu cầu task mới. Không tự sửa digest. Giữ nguyên adapter đã được ghim.
5. Rollback cài đặt và rollback dữ liệu là hai thao tác riêng. Chỉ khôi phục v1 với CLI cũ, kho mới và worker đã tắt. Đối chiếu các tác động bên ngoài sau mốc sao lưu trước khi cấp việc.

## Bảng điều khiển

```sh
sdlc ai serve 8765
```

Mở URL có mã tạm trong terminal trên cùng máy. Server chỉ bind 127.0.0.1, yêu cầu bearer ngẫu nhiên và kiểm tra origin. Không chuyển tiếp cổng, chia sẻ liên kết hoặc ghi terminal vào log công khai. Dùng Ctrl+C để hủy phiên. Web cho phép xem đầu ra, tạm dừng, duyệt theo digest và đánh giá kết quả. Chạy watch riêng nếu cần tự động thực thi. Không xác thực nhiều người dùng. Trình duyệt giữ mã trong sessionStorage cho tab đó.

## Agent và model

Mỗi dự án dùng một adapter của tài khoản. Đăng ký vai trò trước khi xếp task hoặc sau khi kết thúc các task chưa phân công. Dùng model thực tế được adapter cho phép. Ví dụ với Ollama đã có model cục bộ.

```sh
sdlc ai agent QA qwen3:8b 32000 1 sdlc-code-review
sdlc ai agent REVIEW qwen3:8b 32000 2 sdlc-code-review
sdlc ai agents
sdlc ai window 3600 80000 30 0
sdlc ai window 604800 300000 150 0
sdlc ai metrics
```

Đối số agent lần lượt là tên, model, trần token mỗi bước, thứ hạng và các skill được phép. Khi không chỉ định agent trong JSON, hệ thống chọn thứ hạng nhỏ nhất thỏa điều kiện và ghim phân công trước khi duyệt. Mỗi vai trò chỉ có một slot. Nếu muốn hai task cùng loại chạy đồng thời, chỉ định rõ trường agent khác nhau. Dùng `sdlc ai pool 2` cho một lượt song song (tối đa 8), hoặc nhiều tiến trình watch với cùng kho. Không cấp việc cho slot có kết quả chưa đối chiếu. Lệnh disable và enable kiểm soát agent. Không có quyền thay đổi source qua lệnh của mô hình.

## Hạn mức

Mỗi window khai báo số giây, trần token, số lượt và micro USD của tài khoản. Chạy lại lệnh với cùng số giây để thay chính sách. Cửa sổ trượt tính theo lúc ghi nhận kết quả, kể cả lần từ chối và lượt còn giữ chỗ. Đây là giới hạn cục bộ. Thông tin provider được xử lý riêng. Forecast dùng trung bình số token các bước thành công có cùng skill, thiếu mẫu thì dùng mức giữ chỗ. Không suy ra số token còn lại từ phần trăm quota.

`sdlc ai sync` chỉ dùng cho adapter Codex có tùy chọn --quota. Mỗi lượt thực thi của adapter kiểm tra quota trước. Watch thăm dò lại sau 300 giây khi đã có tín hiệu giới hạn từ provider nhưng thiếu mốc reset. Nếu nguồn không thể xác minh, adapter Codex không gọi model. Không tự chuyển tài khoản hay mua thêm credit. Nếu bị đóng băng, xác thực lại theo nhà cung cấp rồi kiểm tra tín hiệu, thaw và duyệt lại. Mốc reset đã biết cho phép kiểm tra lại, không đảm bảo tài khoản được cấp hạn mức mới.

## Trí nhớ và bàn giao

```sh
sdlc ai remember D1 ADR-1 0 "Giữ nguyên tên API v1"
sdlc ai memory API
sdlc ai inspect REVIEW-01
sdlc ai output REVIEW-01
sdlc ai review REVIEW-01 accept "Đã đối chiếu với đặc tả"
sdlc ai handoff REVIEW-01 RESULT-01
sdlc ai export REVIEW-01 ../review.txt CHECKSUM
```

Mỗi ghi chú có ID, nguồn, thời điểm hết hạn Unix (0 nếu không đặt) và nội dung. Thêm `"memory":["D1","RESULT-01"]` vào task mới trước khi trình duyệt. Giới hạn 10 ghi chú, tổng 16 KiB. Lệnh forget gỡ ghi chú khỏi danh mục. Các snapshot cũ vẫn lưu nội dung. Không lưu thông tin cần xóa tuyệt đối tại đây. Kết quả được chuyển giao là bước cuối đã được chấp nhận. Review là quyết định cục bộ một lần, không thay thế phê duyệt release. Export chỉ tạo tệp .txt mới ngoài dự án nếu checksum khớp và nguồn còn hiệu lực.

Có thể thêm `"expected":["14"]` cho tác vụ một bước cần so sánh văn bản chính xác sau khi bỏ khoảng trắng hai đầu. Mỗi bước cần một giá trị. Không đưa đáp án vào lời gọi model. Khi sai, ghi chi phí, lưu MISMATCH và chuyển PAUSED. Nếu không khai báo expected, kết quả văn bản vẫn cần người duyệt. Khi đánh giá reject, metrics đề xuất sửa ở task mới. Không tự thay đổi rule.

## Sao lưu và vận hành

```sh
sdlc ai check
sdlc ai backup ../private/runtime-backup.sqlite
SDLC_STATE_DIR=/absolute/new-private-store sdlc ai restore ../private/runtime-backup.sqlite
```

Bản sao chứa mọi dự án của chủ máy. Chỉ khôi phục file tin cậy vào kho trống. Duy trì biến môi trường mới trong suốt phiên phục hồi. Dự án dừng sau khi khôi phục, các lượt đang chạy được đối chiếu thủ công. Chạy check để kiểm tra SQLite, khóa ngoại, hash và cân đối tài khoản. Sao lưu không được mã hóa sẵn.

Có thể build trên Linux từ gốc source bằng `docker build -f examples/supervisor/Dockerfile -t sdlc-local:39 .` rồi chạy `docker run --rm --network none sdlc-local:39 version`. Khi sử dụng lâu dài, gắn thư mục dự án tại /project, kho bền vững có mode 0700 tại /state và adapter tin cậy ở đường dẫn tuyệt đối riêng ngoài dự án. UID 10001 cần quyền tương ứng. Container không kèm model, thông tin xác thực, Docker socket hoặc quyền quản trị. Không chia sẻ file SQLite qua NFS hoặc nhiều host.

## Thử mô hình ngoại tuyến

Sao chép gguf.py ra thư mục riêng, dùng Python 3.12 với llama-cpp-python 0.3.38 và model Qwen/Qwen2.5-0.5B-Instruct-GGUF (qwen2.5-0.5b-instruct-q4_k_m.gguf) cạnh script với tên model.gguf. Adapter kiểm SHA-256 đã ghim. Cấu hình provider gguf, model qwen2.5-0.5b-q4 và PATH tới Python đã cài thư viện. Chỉ dùng cho bài kiểm tra nhỏ, không đánh giá chất lượng phát triển phần mềm bằng phép thử này.
