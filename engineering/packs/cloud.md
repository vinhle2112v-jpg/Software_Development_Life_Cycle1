# Cloud & Platform Engineering · v21.0.0

Chốt khu vực dữ liệu, mô hình dịch vụ và chia sẻ trách nhiệm với nhà cung cấp.

**Chủ trì** — sdlc-infrastructure-design

**Kích hoạt** — cloud

**Phụ thuộc** — devops

**Bằng chứng** — Bản đồ vùng, quyền dịch vụ, dự toán và báo cáo phục hồi

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## cloud-01 · Service selection

So dịch vụ quản lý với tự vận hành theo SLA, nhân lực và khả năng di chuyển.

Nghiệm thu khi unsupportedDependencies bằng 0.

## cloud-02 · Region & residency

Đối chiếu cả bản sao, log và backup với khu vực được duyệt.

Nghiệm thu khi outsideApprovedRegions bằng 0.

## cloud-03 · Identity & tenancy

Tách danh tính theo workload, môi trường và chủ sở hữu vòng đời.

Nghiệm thu khi unownedServiceIdentities bằng 0.

## cloud-04 · Network topology

Đối chiếu luồng vào ra trong cấu hình với tài nguyên được phép.

Nghiệm thu khi unexpectedConnections bằng 0.

## cloud-05 · Capacity & quotas

So hạn ngạch với dự báo đỉnh và dung lượng khi mất vùng.

Nghiệm thu khi headroomBps đạt tối thiểu ngưỡng duyệt.

## cloud-06 · Resilience

Diễn tập chuyển vùng trên môi trường tách biệt và đo độ trễ khôi phục.

Nghiệm thu khi failoverSeconds không vượt ngưỡng duyệt.

## cloud-07 · FinOps

Dự toán theo kỳ và đơn vị tiền đã chốt, gồm lưu trữ, egress và hỗ trợ.

Nghiệm thu khi forecastMinor không vượt ngưỡng duyệt.

## cloud-08 · Portability

Xác minh quy trình xuất dữ liệu, phục hồi và gỡ phụ thuộc nhà cung cấp.

Nghiệm thu khi unexportableDatasets bằng 0.
