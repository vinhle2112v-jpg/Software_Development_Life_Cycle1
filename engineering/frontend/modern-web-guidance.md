# Modern Web Guidance · FE-02 · 1.0.0

Hướng dẫn do dự án biên soạn cho Web Platform. Áp dụng khi xây dựng trang mới, đổi hành vi tương tác, bổ sung API trình duyệt, cập nhật phạm vi hỗ trợ hoặc xử lý hồi quy. Dùng cùng FE-01 và FE-22. Đây là hướng dẫn nội bộ, không phải bản sao một plugin bên ngoài.

## Đi từ tác vụ tới giải pháp

1. Ghi tác vụ tối thiểu người dùng cần hoàn thành. Ví dụ người dùng có thể điền, xác thực và gửi form, đọc lỗi và chỉnh lại. Xác định dữ liệu không được đưa vào URL, storage và telemetry.
2. Đọc quy chuẩn dự án, component có sẵn, phiên bản framework thật và chính sách browser. Chốt engine, phiên bản tối thiểu, WebView nếu có, thiết bị cảm ứng, bàn phím, ngôn ngữ và công nghệ hỗ trợ. Đánh dấu chưa xác minh nếu không đủ dữ liệu.
3. Kiểm tra tính năng gốc có đáp ứng hành vi đã duyệt hay không. Ví dụ chọn a có href khi điều hướng, button khi thay đổi trạng thái, input có label và autocomplete cho dữ liệu nhập. Chỉ thêm ARIA để bù phần ngữ nghĩa thực sự thiếu. Một role không tự tạo hành vi phím.
4. Kiểm tra thông số trên trang chuẩn và MDN, đối chiếu Baseline với phiên bản mục tiêu. Lưu URL, ngày kiểm tra và kết quả thử. Baseline không tự xác nhận thiết bị nhúng, chính sách quyền hay mức WCAG.
5. Chọn phương án tối giản đủ đáp ứng. Nếu khả năng thiếu chỉ ảnh hưởng trang trí, giữ trải nghiệm nền. Nếu ảnh hưởng tác vụ chính, dùng đường thay thế đã kiểm thử, component tương thích hoặc xin điều chỉnh ma trận hỗ trợ. Với polyfill, ghi chi phí tải, phiên bản, giới hạn và điều kiện loại bỏ.
6. Đo trong môi trường mục tiêu. Đối chiếu đặc tả thuộc tính, hợp đồng API và quyền. Lưu test ID, build, browser kèm phiên bản, viewport, mạng, phương thức nhập, kết quả và tệp đã lọc dữ liệu người dùng.

## Ví dụ quyết định

| Nhu cầu | Nền tảng có thể dùng | Khi thiếu hỗ trợ | Bằng chứng |
|---|---|---|---|
| Mở chi tiết | details và summary nếu đúng ngữ nghĩa | Nội dung luôn đọc được | Kích hoạt bằng Enter, kiểm trạng thái mở |
| Nhập thông tin | form, label, input đúng type | Gửi qua server nếu kiến trúc hỗ trợ | Thử gửi phím Enter và lỗi liên trường |
| Hộp thoại | dialog với showModal và tên truy cập | Component đã xác minh focus hoặc màn hình riêng | Focus ban đầu, Tab, Escape, trả focus |
| Bố cục theo khung chứa | CSS Grid và container queries | Bố cục một cột hoặc media query | Ảnh cùng component ở sidebar và nội dung chính |
| Sao chép văn bản | Clipboard API khi ngữ cảnh an toàn và có quyền | Chọn và sao chép thủ công | Thử từ chối quyền, không hiển thị thành công giả |
| Chuyển cảnh | CSS transition nhẹ, có đường giảm chuyển động | Trạng thái cuối hiển thị ngay | Thử ngắt giữa chừng, kiểm focus |
| Hoạt động offline | Service worker và dữ liệu được phép lưu | Thông báo ngoại tuyến và thử lại chủ động | Đổi phiên, ngắt mạng, nâng bản cache |

### Ví dụ tăng cường CSS

~~~css
.summary { display: grid; gap: 1rem; grid-template-columns: 1fr; }
@supports (container-type: inline-size) {
  .region { container-type: inline-size; }
  @container (min-width: 38rem) {
    .summary { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
}
@media (prefers-reduced-motion: reduce) {
  .summary { transition: none; }
}
~~~

Giữ đường đọc một cột. Chọn breakpoint theo nội dung và kiểm văn bản dài ở mức phóng to thực tế. Với JavaScript, kiểm tra sự tồn tại của API và xử lý Promise bị từ chối, thiếu quyền, hủy hoặc đổi ngữ cảnh.

## Kiểm chứng trước khi bàn giao

- Đọc HTML ban đầu và DOM sau tương tác. Thử lúc JavaScript chậm, mạng lỗi, dữ liệu rỗng, người dùng gửi lặp, quyền bị thu hồi và phiên hết hạn.
- Dùng Tab, Shift+Tab, Enter, Escape theo mẫu điều khiển. Kiểm tên truy cập, thứ tự đọc, focus nhìn thấy, lỗi, độ tương phản, zoom và điều hướng không dùng chuột. Dùng trình đọc màn hình thật cho tiêu chí liên quan. Quét tự động chỉ là một nguồn bằng chứng.
- Kiểm ảnh với kích thước định trước, responsive images, tải font và JS theo route. Tránh hoãn tài nguyên LCP. Ghi ngưỡng hiệu năng theo dự án. Mốc gợi ý cho p75 thực địa gồm LCP 2.500 ms, INP 200 ms và CLS 0,1. Đo tách nhóm thiết bị và không tự suy ra số liệu thực địa từ lab.
- Ghi nhận chính sách CSP, cookie, dữ liệu cá nhân, thư viện bên ngoài và cache dùng chung. Kiểm quyền ở server. Đăng xuất và đổi tài khoản không để lại nội dung riêng của phiên trước.
- Nếu thiếu engine hoặc thiết bị bắt buộc, giữ kết quả UNKNOWN và ghi phần cần thử tiếp. Không tự thay yêu cầu hỗ trợ hoặc tự chấp nhận ảnh baseline mới.

## Nguồn cần đối chiếu theo phiên bản

HTML Living Standard https://html.spec.whatwg.org/ · MDN https://developer.mozilla.org/ · Baseline https://web.dev/baseline · Web Vitals https://web.dev/articles/vitals · WCAG 2.2 https://www.w3.org/TR/WCAG22/ · APG https://www.w3.org/WAI/ARIA/apg/ · Fetch https://fetch.spec.whatwg.org/

Các đường dẫn là nguồn tra cứu. Gói không tải tài liệu từ xa hoặc xác nhận tự động trạng thái mới nhất của từng API.
