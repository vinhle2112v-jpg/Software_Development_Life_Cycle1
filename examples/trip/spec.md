# TRIP-01 · 1.0.0 · Ví dụ giả lập về quyền sửa

SIM-HO-01, revision 1. Chỉ xét sửa khoản chi, loại chuyển tiền thật và thay đổi cách chia. DOM-01 phân biệt người tạo với người trả.
Theo DEC-01, FR-01 và BRL-01 chỉ cho phép sửa khi nhóm hoạt động, khoản chưa khóa và tác nhân là người tạo. SEC-01 đòi hỏi 0 lần ghi thành công trái phép trên UI và API.

| Truy vết | Tình huống và kết quả |
|---|---|
| FR-01, BRL-01 → AC-01 | An là người tạo, sửa số tiền hợp lệ khi nhóm hoạt động và khoản chưa khóa. Đọc lại thấy giá trị mới. |
| R-01, SCN-01, SEC-01 → AC-02 | Bình là trưởng nhóm nhưng không tạo khoản. Cả UI và API từ chối sửa, dữ liệu giữ nguyên. |
| BRL-01, SEC-01 → AC-03 | Nhóm đã đóng hoặc khoản bị khóa. Cả hai kênh từ chối ngay cả người tạo và giữ dữ liệu cũ. |

C-01 chuyển cho QA. Trước phát hành phải xác minh mọi đường sửa đều chặn sai quyền. Trượt thì dừng phát hành. Bản đầu tiên để thử quy trình. Không dùng làm phê duyệt dự án thật.
