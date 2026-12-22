# 04 · Đánh giá rủi ro

Viết mỗi rủi ro thành một kịch bản “Vì [nguyên nhân], [sự kiện] có thể xảy ra, khiến [đối tượng] chịu [hậu quả]”. Lỗi đã xảy ra là sự cố cần xử lý. Rủi ro tương ứng là khả năng tái diễn hoặc lan rộng.

## Phát hiện có chọn lọc

- Nghiệp vụ, UX và tài chính — ai có thể hiểu sai, ghi nhầm, mất tiền hoặc không đạt mục tiêu?
- Quyền, riêng tư và nghĩa vụ — ai có thể xem hoặc sửa sai phạm vi, dữ liệu nào khó thu hồi?
- Dữ liệu và tích hợp — điều gì xảy ra khi mất mạng, gửi lặp, thay đổi thứ tự, phiên bản cũ hoặc bên thứ ba gián đoạn?
- Kỹ thuật và vận hành — giới hạn tải, phụ thuộc cá nhân, khả năng khôi phục, chi phí và bảo trì?
- Agent — giả định nào đang bị coi là thật, quyết định nào chưa có người duyệt, nguồn nào đã cũ?

Đọc hồ sơ cũ trước. Chỉ giữ rủi ro có tác động đến lựa chọn, điều kiện hoặc nghiệm thu. Gộp kịch bản có chung nguyên nhân và biện pháp. Không gộp các hậu quả cần chủ trách nhiệm khác nhau.

## Xếp mức ban đầu

Khả năng thấp khi cần nhiều điều kiện hiếm cùng xuất hiện, vừa khi có kịch bản hợp lý, cao khi thao tác thường ngày hoặc đã lặp lại. Tác động thấp khi khôi phục dễ và cục bộ, vừa khi gián đoạn luồng chính có thể phục hồi, cao khi ảnh hưởng tiền, quyền, dữ liệu khó khôi phục hoặc nghĩa vụ bắt buộc. Ghi căn cứ cho cả hai trục. Nếu thiếu dữ liệu, ghi UNKNOWN và mô tả tình huống xấu hợp lý.

| Khả năng / Tác động | Thấp | Vừa | Cao |
|---|---|---|---|
| Thấp | LOW | LOW | HIGH |
| Vừa | LOW | MEDIUM | HIGH |
| Cao | MEDIUM | HIGH | CRITICAL |

Đây là mặc định định tính, nhường ưu tiên cho quy chuẩn dự án. Một nghĩa vụ bắt buộc chưa rõ hoặc thiệt hại nghiêm trọng khó đảo ngược cần xem xét riêng kể cả khi hiếm. UNKNOWN có thể đổi phạm vi thì chặn quyết định cho đến khi có căn cứ.

## Xử lý và tái đánh giá

| Cách xử lý | Hồ sơ cần có |
|---|---|
| Tránh | Bỏ luồng gây rủi ro và kiểm tra MVP còn đạt mục tiêu |
| Giảm thiểu | Biện pháp phòng ngừa, cách phát hiện, cách khôi phục và kiểm tra hiệu quả |
| Chia sẻ hoặc chuyển giao | Phần bên khác chịu, căn cứ cam kết, trách nhiệm dự án vẫn giữ |
| Chấp nhận | Người có thẩm quyền, lý do, giới hạn, ngày hoặc tín hiệu xem lại và bằng chứng xác nhận |

Phân biệt mức **hiện tại** với mức **dự kiến sau xử lý**. Chỉ hạ mức thực tế sau khi có kết quả kiểm tra. Ghi một chủ trách nhiệm cho mỗi việc, hạn theo ngày hoặc mốc, tín hiệu cảnh báo và phương án nếu kiểm tra trượt.

- CRITICAL còn tồn tại, HIGH chưa có phương án xử lý thỏa đáng hoặc thiếu căn cứ quyết định quan trọng → chặn. Nếu có cách thu nhỏ để loại bỏ nguồn rủi ro, trình phạm vi mới.
- HIGH có biện pháp cụ thể, người chịu trách nhiệm và mốc kiểm chứng → chỉ được chuyển có điều kiện nếu việc kiểm chứng có thể chờ mà không làm đổi tính khả thi và người quyết định đồng ý. Chặn mốc tiếp theo nếu việc đến hạn chưa xong.
- MEDIUM/LOW → giao việc tương xứng hoặc ghi chấp nhận có căn cứ. Không cho phép chấp nhận rủi ro thay thế nghĩa vụ bắt buộc.

Xét thay đổi hồi tố có thể làm mất hiệu lực một quyết định cũ. Ghi cách tái hiện, phương án kiểm soát và người có quyền quyết định.

Khi xảy ra sự cố, thay đổi nguồn, dữ liệu hoặc phạm vi, mở lại rủi ro theo ID và lưu mức cũ, mức mới, căn cứ và thay đổi kéo theo.
