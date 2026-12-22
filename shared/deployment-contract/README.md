# Deployment Contract 1.0

Xem [schema](schema.json) theo JSON Schema 2020-12, [mẫu](deployment.json) và [quy trình](../../skills/sdlc-release/workflow.md). Mọi trường trong mẫu đều bắt buộc. Thuộc tính mới cần phiên bản schema mới. CLI đối chiếu thêm thứ tự đợt mở, checksum, bằng chứng, scope, quyền, target, ID nguồn và trạng thái. Release mô tả kế hoạch và phạm vi chung. Deployment mô tả một lần triển khai trên một đích. Lấy trạng thái và kết quả thực từ ledger theo ID. Thay đổi cần bản mới, không sửa bản đã được duyệt.
