# Maintenance Contract 1.0

Xem [schema](schema.json), [mẫu SCOPE-01](maintenance.json) và [quy trình](../../skills/sdlc-maintenance/workflow.md). Dữ liệu chỉ dùng cho mô phỏng. Các thuộc tính trong schema là phần cam kết đầu vào. Trạng thái, phê duyệt, chi phí đã dùng và kết quả nằm trong ledger. Tham chiếu Change bằng change_id và cycle trong cùng project. Một đợt bảo trì có thể chứa nhiều CR. Mọi tham chiếu phải khớp trước khi ghi. Dùng version riêng cho từng baseline, không sửa snapshot.
