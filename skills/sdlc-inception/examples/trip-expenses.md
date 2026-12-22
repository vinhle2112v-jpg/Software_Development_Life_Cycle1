# Chạy thử Phase 1 · Chia tiền chuyến đi

Dữ kiện, lời duyệt và các ID nguồn trong tình huống này đều là giả lập. Không sử dụng làm bằng chứng cho sản phẩm thật.

## 01 · Discovery

**Người dùng** — “Nhóm mình đi du lịch, mỗi người trả một ít. Mình muốn ghi các khoản chi, chia đều hoặc theo số tiền, xem ai nợ ai và chuyển khoản ít lần nhất.”

**Agent** — “Khi chốt chuyến đi, bước nào tốn công nhất? App sẽ tự chuyển tiền hay chỉ gợi ý?”

**Người dùng** — “Cả nhóm mất thời gian đối chiếu tin nhắn để tính ai nợ ai. Chỉ gợi ý, mọi người tự chuyển.”

**Agent** — “Một người tổng hợp hay mọi người cùng nhập? Phạm vi bản đầu dự kiến thế nào?”

**Người dùng** — “Mọi người cùng nhập qua link, không đăng ký. Web trên điện thoại, VND, tối đa 20 người.”

**Agent** — “Nếu có thể tất toán trong 3 lần mà app gợi ý 4 lần thì có chấp nhận được không?”

**Người dùng** — “Không. Mình cần số lần ít nhất.”

**Bản tóm tắt TRIP-01/r1** — Nhóm cần một sổ chi chung thay cho dò tin nhắn. Từ khoản chi đầu tiên đến danh sách tất toán, mỗi thành viên phải kiểm tra được phần mình. Đo thời gian từ lúc kết thúc nhập chi đến khi nhóm thống nhất số dư, so với cách đối chiếu cũ cùng bộ dữ liệu. Chưa có số nền. Tối ưu chính xác là ràng buộc cứng. Loại chuyển tiền thật, ngoại tệ và ứng dụng native. Ghi nhận mất thiết bị và rò link là ngoại lệ quan trọng.

## 02 · Đọc kết quả Research có sẵn

Giả sử hồ sơ cùng phạm vi ghi BLOCKED, RQ-12 còn mở về xử lý và thời gian lưu dữ liệu. Mong muốn giữ 90 ngày là lựa chọn sản phẩm. Chưa có kết luận áp dụng cho bên vận hành.

**Agent trả** — “NEED_RESEARCH. Cần người phụ trách xác minh điều kiện lưu và xóa dữ liệu trước khi chọn chính sách. Mình giữ nguyên các kết quả về phép chia và phương án tất toán.” Đặt BLOCKED, chưa trình duyệt. Không lặp lại nghiên cứu sản phẩm tương tự.

## 03 · Tiếp tục khi nhận được bằng chứng mới

Giả sử hồ sơ cập nhật đã có kết luận phù hợp cho RQ-12, kiểm tra khả thi ở quy mô 20 thành viên EV-20 và quy tắc khách mời DEC-03. Tình huống giả lập này không áp đặt một thời hạn lưu cụ thể.

| Tiêu chí | A · Tin nhắn và bảng tính | B · Một người nhập | C · Web nhóm qua link |
|---|---|---|---|
| Nhiều người tự ghi và kiểm tra | Tổng hợp thủ công | FAIL, sai yêu cầu | PASS theo hành trình |
| Tối ưu chính xác | Thiếu căn cứ | Cùng phép tính với C | PASS giả định theo EV-20 |
| Chi phí và vận hành | Thấp, tốn công nhóm | Ít quyền hơn | Cần quy trình mất phiên và đổi máy |
| Quyền truy cập | Lệ thuộc nhóm chat | Một người giữ dữ liệu | CONDITIONAL, phải kiểm tra thu hồi quyền |

Chọn C. B chỉ có thể trở thành MVP khi người dùng đồng ý đổi yêu cầu. Nếu EV-20 chưa có và giới hạn khả thi là quyết định cốt lõi, giữ NEED_RESEARCH. Nếu bằng chứng loại mức 20 nhưng chứng minh được mức 10, trình REDUCE_SCOPE khi quy mô có thể thương lượng.

## 04 · Risk

| ID | Kịch bản và mức | Biện pháp, chủ trách nhiệm và cách kiểm |
|---|---|---|
| R-01 | Link bị chuyển tiếp, người ngoài đọc chi phí. Vừa × cao → HIGH | DEC-03 giả định đã chọn duyệt tham gia. Người phụ trách kiểm thử phải xác nhận khách chờ duyệt và link thu hồi đều không đọc được dữ liệu trước phát hành. Nếu trượt, chặn phát hành |
| R-02 | Bình đã rời nhóm, An sửa chi phí cũ làm Bình nợ lại. Vừa × cao → HIGH | Chủ sản phẩm chốt quy tắc khóa khoản liên quan trước duyệt spec. Kiểm tra cả sửa và xóa. Nếu chưa chốt, dừng duyệt spec |

Giả định phương án kiểm soát khả thi và người có thẩm quyền cho phép chuyển có điều kiện. Mức hiện tại vẫn HIGH đến khi có bằng chứng giảm rủi ro.

## Bàn giao

**Agent** — “GO_WITH_CONDITIONS cho TRIP-01/r1. Đề xuất web chia tiền VND cho tối đa 20 người, mọi người cùng ghi, app chỉ gợi ý. C-01 yêu cầu kiểm tra quyền trước phát hành. C-02 yêu cầu chốt hành vi với người đã rời nhóm trước duyệt spec. Bạn có đồng ý chuyển phạm vi và hai điều kiện này sang phân tích yêu cầu không?”

**Người dùng giả lập** — “Đồng ý bản r1 và hai điều kiện trên.”

Ghi HANDOFF_READY. Phase 2 nhận các yêu cầu dự kiến về chia tiền, quyền và trạng thái thành viên. Ví dụ nghiệm thu cần phát triển gồm chia 100.000đ cho ba người, từ chối người chưa được duyệt và xử lý sửa sau khi Bình rời nhóm.

**Thay đổi tiếp theo** — Nếu khách hàng thêm chức năng chuyển tiền thật, ghi CH-02, tạo r2, mở lại dữ liệu, tích hợp, nghĩa vụ và rủi ro giao dịch. Chỉ kế thừa các phép chia còn phù hợp. Xác nhận r1 chỉ áp dụng cho r1.
