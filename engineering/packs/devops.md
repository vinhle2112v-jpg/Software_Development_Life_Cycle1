# DevOps & Infrastructure Engineering · v20.0.0

Chốt môi trường, trách nhiệm thay đổi, điều kiện dừng và cách khôi phục trước triển khai.

**Chủ trì** — sdlc-pipeline-management

**Kích hoạt** — production config

**Phụ thuộc** — testing

**Bằng chứng** — Pipeline manifest, kế hoạch IaC, digest và kết quả diễn tập

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## devops-01 · Build reproducibility

Ghim công cụ và dependency. So đầu vào giữa hai build sạch.

Nghiệm thu khi unlockedInputs bằng 0.

## devops-02 · Continuous integration

Chặn khi job bắt buộc bị bỏ qua, thất bại hoặc chạy nhầm commit.

Nghiệm thu khi failedRequiredJobs bằng 0.

## devops-03 · Infrastructure as code

Rà bản plan theo môi trường, tác động thay thế tài nguyên và quyền duyệt.

Nghiệm thu khi unapprovedChanges bằng 0.

## devops-04 · Configuration

So snapshot đã lọc với baseline, kiểm tra secret chỉ xuất hiện dưới dạng tham chiếu.

Nghiệm thu khi configurationDrift bằng 0.

## devops-05 · Artifact promotion

Chuyển cùng artifact qua các môi trường và đối chiếu digest sau mỗi bước.

Nghiệm thu khi digestMismatches bằng 0.

## devops-06 · Deployment strategy

Chốt nhóm canary, thời gian quan sát và ngưỡng dừng theo tỷ lệ lỗi.

Nghiệm thu khi canaryErrorBps không vượt ngưỡng duyệt.

## devops-07 · Rollback

Diễn tập quay về bản tương thích dữ liệu trong lab. Đo đến khi dịch vụ ổn định.

Nghiệm thu khi rollbackSeconds không vượt ngưỡng duyệt.

## devops-08 · Operational handover

Kiểm tra dashboard, quyền trực, cảnh báo, runbook và chủ xử lý sau phát hành.

Nghiệm thu khi missingRunbooks bằng 0.
