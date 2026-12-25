# Mẫu và bảng cho ADR

Mở đúng phần đang cần. Nếu dự án đã có mẫu ADR, dùng mẫu đó.

## Mẫu văn bản

```markdown
# ADR-NNN: Quyết định viết ở thể khẳng định

- Trạng thái: Proposed
- Ngày:
- Người duyệt:
- Thay thế:

## Bối cảnh
Yêu cầu, ràng buộc và điều buộc phải quyết định bây giờ.

## Lựa chọn
| Tiêu chí (nguồn) | A | B | Giữ nguyên |
|---|---|---|---|

## Quyết định
Chọn gì, vì tiêu chí nào.

## Hệ quả
- Tốt hơn:
- Xấu hơn, chấp nhận vì:
- Phải làm theo:

## Xem lại khi
Dấu hiệu, đo ở đâu, ai theo dõi.
```

## Vòng đời

| Từ | Sang | Điều kiện |
|---|---|---|
| Proposed | UnderReview | Đủ lựa chọn, tiêu chí và hệ quả |
| UnderReview | Accepted | Người có quyền duyệt, có tên và ngày |
| UnderReview | Rejected | Có lý do. Vẫn giữ lại để khỏi đề xuất lại |
| Accepted | Superseded | Có ADR mới đã Accepted trỏ về |

Khi thay thế, chỉ được đổi trạng thái và thêm liên kết ở bản cũ. Ghi phần nào của bản cũ còn hiệu lực.

## Độ mạnh của bằng chứng

| Loại | Ví dụ | Dùng để |
|---|---|---|
| Đã đo trong dự án | Thử tải trên dữ liệu gần thật | Quyết định |
| Tài liệu chính thức | Giới hạn do nhà cung cấp công bố | Quyết định, kèm phiên bản và ngày |
| Kinh nghiệm nơi khác | Bài viết của công ty khác | Gợi ý điều cần đo |
| Phỏng đoán | "Chắc là đủ nhanh" | Ghi là giả định, nêu cách kiểm tra |

## Dấu hiệu xem lại

| Mơ hồ | Quan sát được |
|---|---|
| Khi tải tăng | Độ trễ p95 vượt 500 ms trong một tuần |
| Khi cần | Có đội thứ hai cần phát hành riêng |
| Khi công nghệ cũ đi | Phiên bản đang dùng còn sáu tháng hỗ trợ |
| Khi quá tốn kém | Hóa đơn tháng vượt mức đã duyệt |

Con số ở cột phải chỉ để minh họa. Lấy ngưỡng thật từ yêu cầu của dự án.

## Khi mọi người không đồng ý

1. Kiểm tra có đang trả lời cùng một câu hỏi không.
2. Tìm tiêu chí mà hai bên đánh trọng số khác nhau. Đó thường là câu hỏi cho chủ sản phẩm.
3. Nếu tranh luận về sự thật, đo thử trong thời gian giới hạn.
4. Người có quyền quyết định chọn. Ghi ý kiến phản đối vào ADR.
