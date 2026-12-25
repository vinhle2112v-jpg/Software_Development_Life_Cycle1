# Bảng quyết định cho giao diện

Mở đúng bảng đang cần. Design system đã duyệt của dự án luôn được ưu tiên.

## Chọn component

| Người dùng cần | Gợi ý | Tránh |
|---|---|---|
| Chọn một trong 2 đến 5 mục | Nút chọn radio, thấy hết các mục | Danh sách thả xuống |
| Chọn một trong nhiều mục | `select`, hoặc ô có tìm kiếm khi rất dài | Tự làm khi `select` đủ dùng |
| Bật tắt có tác dụng ngay | Công tắc | Công tắc trong form phải bấm Lưu |
| Đồng ý hoặc chọn nhiều | Ô đánh dấu | Hai nút Có và Không |
| Đi tới nơi khác | Liên kết `a` | Nút bấm chuyển trang bằng script |
| Thực hiện hành động | `button` | `div` có `onclick` |
| So sánh nhiều dòng theo cột | Bảng | Lưới thẻ |
| Xác nhận việc khó hoàn tác | Hộp thoại nêu tên đối tượng và hậu quả | "Bạn có chắc không?" |
| Việc dễ hoàn tác | Làm ngay, cho nút Hoàn tác | Hộp thoại xác nhận |

## Trạng thái cần có

| Trạng thái | Câu hỏi phải trả lời |
|---|---|
| Đang tải lần đầu | Có giữ chỗ để không nhảy bố cục không, quá lâu thì sao |
| Đang tải lại | Dữ liệu cũ còn hiện không |
| Trống vì chưa có gì | Bước đầu tiên là gì |
| Trống vì bộ lọc | Bỏ lọc bằng cách nào |
| Lỗi một phần | Phần còn lại dùng được không |
| Lỗi toàn bộ | Thử lại ở đâu, có mất dữ liệu đã nhập không |
| Không có quyền | Ẩn, khóa kèm lý do, hay cho biết xin ai |
| Đang gửi | Chặn gửi hai lần ra sao |
| Không rõ kết quả | Gửi lại có an toàn không |
| Thành công | Thấy kết quả ở đâu, làm gì tiếp |
| Nội dung quá dài | Xuống dòng, cắt hay cuộn, xem đủ ở đâu |

## Câu báo lỗi

| Thay vì | Viết |
|---|---|
| Dữ liệu không hợp lệ | Chọn ngày từ ngày bắt đầu trở đi |
| Có lỗi xảy ra | Chưa lưu được vì mất kết nối. Hãy thử lại, nội dung vẫn còn |
| Lỗi 403 | Chỉ người quản lý mới duyệt được đơn này |
| Trường này bắt buộc | Chọn ngày nghỉ cuối cùng |

## Khả năng tiếp cận

Mức dưới đây theo [WCAG 2.2](https://www.w3.org/TR/WCAG22/) mức AA. Mức áp dụng do dự án chốt.

| Phần | Cần đạt |
|---|---|
| Chữ thường | Tương phản từ 4,5:1 |
| Chữ lớn, từ 24px hoặc 18,66px đậm | Từ 3:1 |
| Viền ô nhập, biểu tượng có nghĩa, dấu focus | Từ 3:1 với nền cạnh nó |
| Vùng bấm | Từ 24x24 px, hoặc đủ khoảng cách. Nên 44x44 px trên điện thoại |
| Phóng to | Dùng được ở chiều rộng 320px mà không cuộn ngang, trừ bảng và hình |
| Chuyển động | Tắt hoặc giảm khi người dùng chọn giảm chuyển động |

Công cụ quét tự động chỉ tìm được một phần lỗi. Vẫn phải tự đi qua bằng bàn phím.

## Đặt tên token

| Lớp | Ví dụ | Ai dùng |
|---|---|---|
| Giá trị gốc | `green-700` | Chỉ lớp dưới |
| Theo mục đích | `color-action`, `color-danger` | Component |
| Riêng cho component | `button-padding` | Chỉ khi thật sự khác |

Tên theo mục đích giúp đổi nền tối mà không sửa component. Không đặt tên như `color-green-button`.
