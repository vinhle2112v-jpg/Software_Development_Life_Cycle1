# Maintenance & Legacy Engineering · v29.0.0

Lập bản đồ hành vi hiện có, điểm phụ thuộc và phạm vi thay đổi nhỏ nhất có thể đảo ngược.

**Chủ trì** — sdlc-maintenance-analysis

**Kích hoạt** — legacy migration

**Phụ thuộc** — testing

**Bằng chứng** — Baseline cũ, diff hành vi, biên bản di chuyển và kiểm thử hồi quy

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## maintenance-01 · Legacy inventory

Đối chiếu module đang chạy, nguồn build, người phụ trách và vòng đời hỗ trợ.

Nghiệm thu khi unknownOwners bằng 0.

## maintenance-02 · Characterization tests

Ghi lại hành vi quan trọng trước khi sửa, phân biệt lỗi đã biết với hành vi phải giữ.

Nghiệm thu khi uncoveredCriticalPaths bằng 0.

## maintenance-03 · Impact analysis

Truy vết consumer trực tiếp, gián tiếp và tác vụ nền theo đồ thị phụ thuộc.

Nghiệm thu khi unreviewedConsumers bằng 0.

## maintenance-04 · Refactoring

Tách thay đổi cấu trúc khỏi thay đổi nghiệp vụ, chạy lại fixture cũ.

Nghiệm thu khi unexpectedBehaviorChanges bằng 0.

## maintenance-05 · Incremental migration

Chuyển theo lô có checkpoint và so nguồn đích trước khi chuyển đọc.

Nghiệm thu khi unmatchedRows bằng 0.

## maintenance-06 · Deprecation

Thông báo lộ trình, đo client còn dùng và xác nhận điều kiện ngừng hỗ trợ.

Nghiệm thu khi remainingClients bằng 0.

## maintenance-07 · Dependency upgrades

Kiểm kê phiên bản hết hỗ trợ và thử nâng trong môi trường tách biệt.

Nghiệm thu khi unsupportedVersions không vượt ngưỡng duyệt.

## maintenance-08 · Change closure

Gắn yêu cầu sửa, commit, bằng chứng và xác nhận sau triển khai với change ID.

Nghiệm thu khi openCriticalRegressions bằng 0.
