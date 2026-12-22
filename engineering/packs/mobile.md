# Mobile Engineering · v24.0.0

Chốt nền tảng, phiên bản hệ điều hành, thiết bị yếu nhất và quyền tối thiểu.

**Chủ trì** — sdlc-component-design

**Kích hoạt** — mobile

**Phụ thuộc** — design

**Bằng chứng** — Ma trận thiết bị, bản dựng thử, hành trình và kết quả kiểm tra quyền

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## mobile-01 · Platform selection

So native và đa nền tảng theo API thiết bị, khả năng tiếp cận và năng lực bảo trì.

Nghiệm thu khi unsupportedDevices không vượt ngưỡng duyệt.

## mobile-02 · App lifecycle

Mô phỏng đưa app xuống nền, khởi động lại và phục hồi bản nháp hợp lệ.

Nghiệm thu khi lostDraftCases bằng 0.

## mobile-03 · Permissions

Ghép quyền với mục đích, thời điểm xin và luồng khi bị từ chối.

Nghiệm thu khi unjustifiedPermissions bằng 0.

## mobile-04 · Offline sync

Mô phỏng mất mạng, gửi lại và xử lý xung đột trên thiết bị thử.

Nghiệm thu khi unresolvedDuplicates bằng 0.

## mobile-05 · Local storage

Đối chiếu phân loại dữ liệu với kho hệ điều hành, backup và logout.

Nghiệm thu khi unprotectedRecords bằng 0.

## mobile-06 · Deep links

Kiểm tra điều hướng từ liên kết hợp lệ khi chưa đăng nhập và khi trạng thái đã đổi.

Nghiệm thu khi invalidRoutes bằng 0.

## mobile-07 · Device performance

Đo khởi động lạnh trên nhóm thiết bị mục tiêu với cùng bản dựng.

Nghiệm thu khi coldStartMs không vượt ngưỡng duyệt.

## mobile-08 · Store release

So khai báo cửa hàng với SDK thực tế, quyền và chính sách thu thập.

Nghiệm thu khi missingDisclosures bằng 0.
