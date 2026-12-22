# Engineering Pack Orchestration & Optimization · v30.0.0

Áp dụng giới hạn tải context sau khi xác định đủ phạm vi bắt buộc. Ghi tài nguyên bị hoãn và điều kiện đọc tiếp.

**Chủ trì** — sdlc-architecture

**Kích hoạt** — all

**Phụ thuộc** — testing

**Bằng chứng** — Kế hoạch đã ghim, báo cáo ngân sách, bao phủ và quyết định liên pack

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## orchestration-01 · Routing

So tín hiệu, pack bắt buộc và pack đã chọn, chuyển xung đột về chủ chính sách.

Nghiệm thu khi missingRequiredPacks bằng 0.

## orchestration-02 · Dependency closure

Mở rộng phụ thuộc trước khi tạo lịch và kiểm tra chu trình.

Nghiệm thu khi missingPrerequisites bằng 0.

## orchestration-03 · Context budget

Ước tính trên JSON trả về của từng trang tài nguyên, ghi sai số với tokenizer của host.

Nghiệm thu khi estimatedTokens không vượt ngưỡng duyệt.

## orchestration-04 · Knowledge reuse

Chỉ dùng lại kết quả khi cùng scope, phiên bản, digest và thời hạn.

Nghiệm thu khi staleReferences bằng 0.

## orchestration-05 · Cross-pack traceability

Gắn mỗi kiểm soát với requirement, task, test và báo cáo liên quan.

Nghiệm thu khi orphanControls bằng 0.

## orchestration-06 · Scheduling

Chốt số công việc độc lập có thể chạy cùng lúc, tuần tự hóa khi trùng tài nguyên ghi.

Nghiệm thu khi parallelTasks không vượt ngưỡng duyệt.

## orchestration-07 · Consolidated acceptance

Đối chiếu bằng chứng tất cả nhóm bắt buộc và giữ UNKNOWN khi thiếu.

Nghiệm thu khi missingEvidence bằng 0.

## orchestration-08 · Optimization feedback

So chi phí, thời gian và lỗi trước sau, ghi ADR khi thay đổi quy tắc điều phối.

Nghiệm thu khi unreviewedPolicyChanges bằng 0.
