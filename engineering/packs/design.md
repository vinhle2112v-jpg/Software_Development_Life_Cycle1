# UI/UX & Product Design Engineering · v23.0.0

Nối nghiên cứu người dùng với hành trình, trạng thái và tiêu chí nghiệm thu quan sát được.

**Chủ trì** — sdlc-ux-design

**Kích hoạt** — ui web mobile

**Phụ thuộc** — testing

**Bằng chứng** — Bản thiết kế theo phiên bản, biên bản thử tác vụ và ảnh đã lọc

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## design-01 · Discovery

Ghi giả định có thể thay đổi quyết định và dữ liệu nghiên cứu xác nhận.

Nghiệm thu khi unvalidatedAssumptions không vượt ngưỡng duyệt.

## design-02 · Information architecture

Lập sơ đồ nội dung, đường vào và lối thoát cho mỗi màn hình.

Nghiệm thu khi orphanScreens bằng 0.

## design-03 · Task flow

Chốt nhóm người thử, tiêu chí thành công và đo tác vụ hoàn tất không trợ giúp.

Nghiệm thu khi taskSuccessBps đạt tối thiểu ngưỡng duyệt.

## design-04 · Interaction states

Vẽ loading, empty, error, denied, offline và success khi áp dụng, ghi hành động phục hồi.

Nghiệm thu khi missingStates bằng 0.

## design-05 · Design systems

Đối chiếu component và token màu, chữ, khoảng cách với thư viện đã duyệt.

Nghiệm thu khi tokenOverrides không vượt ngưỡng duyệt.

## design-06 · Responsive design

Thử màn hình nhỏ, zoom, chuỗi dịch dài và phông chữ hệ thống.

Nghiệm thu khi overflowCases bằng 0.

## design-07 · Inclusive design

Duyệt tác vụ bằng bàn phím và công nghệ hỗ trợ, bổ sung nhận xét thủ công.

Nghiệm thu khi criticalAccessibilityIssues bằng 0.

## design-08 · Handoff

Gắn frame với component, trạng thái, bản dịch và test ID theo revision.

Nghiệm thu khi unmappedComponents bằng 0.
