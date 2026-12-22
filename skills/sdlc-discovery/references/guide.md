# 01 · Discovery

## Từ mong muốn đến vấn đề có thể kiểm chứng

Đọc yêu cầu gốc, phản hồi người dùng, tài liệu quy trình và hành vi hiện tại nếu có. Tách điều quan sát được, lời chủ sản phẩm, giả thuyết và giải pháp đề xuất. Nếu người dùng bắt đầu bằng công nghệ, hỏi họ đang cố hoàn thành công việc gì và điều gì đang cản trở.

| Dấu hiệu | Hỏi khi chưa tìm thấy câu trả lời | Kết quả cần ghi |
|---|---|---|
| Chỉ mới có ý tưởng | Lần gần nhất ai gặp khó khăn, trong hoàn cảnh nào? | Tác nhân chính, người chịu ảnh hưởng, tình huống và hậu quả |
| Đã có cách làm | Hiện họ xử lý ra sao, bước nào dễ sai hoặc tốn công? | Quy trình hiện tại và lựa chọn giữ nguyên |
| Nhiều nhóm người dùng | Ai trực tiếp thao tác, ai trả chi phí, ai duyệt phạm vi? | Vai trò và quyền quyết định |
| Kỳ vọng mơ hồ | Khi thử bản đầu, dấu hiệu nào cho thấy vấn đề đã được giải quyết? | Chỉ số, cách đo, mốc hiện tại và đích nếu có |
| Đề xuất quá rộng | Nếu chỉ hoàn thành một luồng từ đầu đến cuối thì chọn luồng nào? | Kết quả tối thiểu cùng phạm vi hoãn |
| Có ràng buộc | Thị trường, dữ liệu, nền tảng, thời gian hay nguồn lực nào không thể thay đổi? | Giới hạn cứng, ưu tiên mềm và lý do |
| Sửa sản phẩm cũ | So với bản đang dùng, hành vi nào phải đổi, hành vi nào đang được hệ thống khác dựa vào? | Phiên bản, ca lỗi, tác động, yêu cầu cần giữ |

## Chọn câu hỏi

Ưu tiên câu có nhiều hệ quả nhất, nhất là hành động thật so với mô phỏng, ai có quyền sửa, dữ liệu nào rời hệ thống. Câu có thể tra trong dự án thì tra trước. Câu cần chứng cứ thì chuyển sang Research. Câu chọn chính sách thuộc chủ sản phẩm. Với nhiều người bất đồng, ghi từng phương án, hệ quả và ai quyết định. Im lặng giữ trạng thái chờ.

Hỏi liệu tính năng có thực sự cần tích hợp bên ngoài. “Nút xác nhận màu gì?” thường hoãn được. Nếu câu trả lời khác đi vẫn không làm đổi phạm vi hoặc quyết định, dừng hỏi.

## Chốt phạm vi để đánh giá

1. Viết một câu “Khi ___, nhóm ___ cần ___ để ___”. Ghi trường nào là giả thuyết. Không tự đặt số liệu nền.
2. Viết một hành trình chính gồm điểm bắt đầu, hành động, kết quả quan sát được và một tình huống thất bại có hậu quả lớn.
3. Đối với từng tính năng, thử loại bỏ nó. Nếu hành trình vẫn giải quyết vấn đề và giữ được ràng buộc bắt buộc, đưa vào phần có thể hoãn. Tách luôn phần loại khỏi phiên bản đang xét.
4. Chọn cách đo giá trị sản phẩm riêng với điều kiện đúng của phần mềm. Tách chỉ số hiệu quả khỏi bất biến cần kiểm thử. Mốc đo chưa có thì ghi cách thu thập.
5. Gán ID cho giả định có thể làm thay đổi lựa chọn. Mỗi giả định có người xác nhận hoặc câu hỏi kiểm chứng, hậu quả nếu sai và thời điểm cần trả lời.

**Đủ để bàn giao** khi người nhận có thể mô tả vấn đề, người dùng, một luồng MVP, tín hiệu thành công, giới hạn chính và danh sách điều chưa biết. Nếu chưa biết đối tượng hay mục tiêu đến mức không thể phân biệt hai phạm vi, ghi WAITING_INPUT, hỏi đúng điểm đó rồi dừng. Không bắt người dùng duyệt từng trường.
