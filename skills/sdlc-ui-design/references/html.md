# Dựng form bằng HTML

Đọc khi cần dựng thử hoặc bàn giao form cho lập trình viên. Ví dụ không dùng framework để thấy rõ phần trình duyệt làm sẵn. Mở [leave-form.html](../examples/leave-form.html) bằng trình duyệt, dùng ô cuối trang để giả lập phản hồi của máy chủ.

## Nối nhãn, gợi ý và lỗi

```html
<!-- Sai: không có nhãn, lỗi chỉ là chữ đỏ mà trình đọc màn hình không biết thuộc ô nào. -->
<input placeholder="Ngày kết thúc">
<span class="red">Không hợp lệ</span>

<!-- Đúng: bấm vào nhãn sẽ vào ô, lỗi được đọc cùng với ô. -->
<label for="endDate">Đến hết ngày</label>
<input type="date" id="endDate" name="endDate" required
       aria-invalid="true" aria-describedby="endDate-error">
<div id="endDate-error">Chọn ngày từ ngày bắt đầu trở đi</div>
```

Chỉ đặt `aria-invalid` khi ô đang sai. Nhóm radio dùng `fieldset` và `legend`.

## Khi đang gửi

Dùng `aria-disabled="true"` và tự bỏ qua lần bấm tiếp theo. Thuộc tính `disabled` có thể làm mất focus, khiến người dùng bàn phím phải bắt đầu lại.

## Thông báo kết quả

Đặt sẵn một vùng `role="status"` trống trong trang, rồi đổi chữ bên trong. Thêm cả vùng mới vào trang thì một số trình đọc màn hình sẽ không đọc.

## Nối với API

- API trả `errors[].pointer` như `/endDate`. Đổi thành tên ô để hiện lỗi đúng chỗ. Xem [dạng lỗi](../../sdlc-api-design/references/decisions.md).
- Tạo một khóa gửi lại cho mỗi nội dung. Người dùng bấm lại sau khi mất mạng thì gửi cùng khóa.
- Nếu lỗi thuộc trường mà màn hình không có, hiện ở vùng chung. Không bỏ qua im lặng.

## Cách thử

| Thử | Làm | Cần thấy |
|---|---|---|
| Bàn phím | Tab từ đầu tới cuối, Enter để gửi | Thứ tự hợp lý, luôn thấy focus |
| Gửi form trống | Bấm Gửi đơn | Mọi lỗi hiện, focus vào ô sai đầu tiên |
| Mất mạng | Chọn "Mất kết nối" rồi gửi hai lần | Dữ liệu còn nguyên, cùng một khóa |
| Màn hình hẹp | Rộng 320px | Không cuộn ngang |
| Phóng to | 200% | Không mất chữ hoặc nút |
| Nền tối | Đổi giao diện hệ thống | Chữ và viền vẫn rõ |
| Trình đọc màn hình | NVDA hoặc VoiceOver | Đọc nhãn, gợi ý và lỗi của từng ô |

Ví dụ chưa được thử với trình đọc màn hình thật.

## Khi dùng React hoặc framework khác

Giữ nguyên HTML ở trên, chỉ đổi cách cập nhật. Với React, tạo ID bằng `useId`. Nếu dự án có thư viện component, dùng thư viện đó và kiểm tra lại bảng thử, vì thư viện không tự viết nhãn và câu lỗi.
