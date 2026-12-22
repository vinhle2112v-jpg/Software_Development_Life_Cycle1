# Software Architecture & System Design · v18.0.0

Nêu ranh giới, mức tải, đội sở hữu và chi phí thay đổi. Ưu tiên cấu trúc đơn giản đáp ứng tiêu chí.

**Chủ trì** — sdlc-architecture

**Kích hoạt** — all

**Phụ thuộc** — Không có

**Bằng chứng** — ADR đã duyệt, sơ đồ module và đồ thị import từ bản dựng

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## architecture-01 · Architecture Fundamentals

Gắn mỗi thành phần với trách nhiệm và chủ sở hữu. Đối chiếu inventory với sơ đồ.

Nghiệm thu khi unownedComponents bằng 0.

## architecture-02 · Architecture Styles

So modular monolith với các dịch vụ độc lập theo nhu cầu triển khai, khả năng cô lập lỗi và nhân lực trực.

Nghiệm thu khi deployableUnits không vượt ngưỡng duyệt.

## architecture-03 · Architecture Patterns

Chốt hướng phụ thuộc giữa lõi, cổng và adapter. Kiểm tra import khớp hướng đã duyệt.

Nghiệm thu khi layerViolations bằng 0.

## architecture-04 · Domain-Driven Design

Định nghĩa thuật ngữ theo bounded context và bất biến aggregate. So các sự kiện qua ranh giới.

Nghiệm thu khi ambiguousTerms bằng 0.

## architecture-05 · Design Principles

Kiểm tra trách nhiệm đơn nhất và điểm thay đổi thật trước khi thêm lớp trung gian.

Nghiệm thu khi unusedAbstractions không vượt ngưỡng duyệt.

## architecture-06 · Design Patterns

Ghi vấn đề lặp lại, phương án đơn giản hơn và điều kiện gỡ pattern trong ADR.

Nghiệm thu khi unjustifiedPatterns bằng 0.

## architecture-07 · System Decomposition

Tách module theo nghiệp vụ. Kiểm kê nơi cùng ghi một tài sản và làm rõ quyền sở hữu.

Nghiệm thu khi sharedWriters không vượt ngưỡng duyệt.

## architecture-08 · Codebase Architecture

Khai báo cây thư mục, điểm vào công khai và đường dẫn sinh tự động. So với diff.

Nghiệm thu khi unknownDirectories bằng 0.

## architecture-09 · Dependency Management

Xuất đồ thị phụ thuộc, đối chiếu cạnh cho phép và chu trình. Kiểm tra cả module cô lập.

Nghiệm thu khi forbiddenImports bằng 0.

## architecture-10 · Communication Architecture

Chọn đồng bộ khi cần kết quả ngay, hàng đợi khi chấp nhận trễ. Xác nhận timeout và hành vi lỗi.

Nghiệm thu khi unboundedCalls bằng 0.

## architecture-11 · Data Architecture

Gắn nguồn sự thật, schema và cơ chế đồng bộ. So nơi đọc và ghi với Data Contract.

Nghiệm thu khi ownershipConflicts bằng 0.

## architecture-12 · Integration Architecture

Lập danh sách đối tác, phiên bản và ánh xạ lỗi ở adapter. Thử hợp đồng khi nhà cung cấp chậm.

Nghiệm thu khi unmappedInterfaces bằng 0.

## architecture-13 · Event-Driven Architecture

Nếu dùng sự kiện, chốt producer, consumer, version và quy tắc phát lại. Kiểm kê schema thiếu.

Nghiệm thu khi unversionedEvents bằng 0.

## architecture-14 · Scalability Architecture

Dự báo tải đỉnh, điểm nghẽn và tín hiệu mở rộng. Đo dung lượng bền vững trong lab.

Nghiệm thu khi peakRequestsPerSecond đạt tối thiểu ngưỡng duyệt.

## architecture-15 · Reliability Architecture

Gắn luồng quan trọng với chế độ suy giảm. Đo thời gian phục hồi trong diễn tập cô lập.

Nghiệm thu khi recoverySeconds không vượt ngưỡng duyệt.

## architecture-16 · Security Architecture

Ánh xạ mỗi ranh giới tin cậy với SEC-04 và quyền tối thiểu. Đối chiếu sơ đồ dữ liệu.

Nghiệm thu khi uncontrolledBoundaries bằng 0.

## architecture-17 · Deployment Architecture

Ánh xạ tiến trình, kho và kết nối theo môi trường. So cấu hình dự kiến với bản xuất đã lọc.

Nghiệm thu khi unmappedNodes bằng 0.

## architecture-18 · Architecture Documentation

Lưu sơ đồ context, container, component và sequence theo revision. So với thay đổi interface.

Nghiệm thu khi staleDiagrams bằng 0.

## architecture-19 · Architecture Decision

Lưu lý do chọn, phương án loại, rủi ro, chủ sở hữu và điều kiện xem lại cho mỗi thay đổi lớn.

Nghiệm thu khi missingDecisions bằng 0.

## architecture-20 · Architecture Evolution

Xác định bước chuyển, khoảng chạy song song và điều kiện rollback. Diễn tập client cũ.

Nghiệm thu khi incompatibleTransitions bằng 0.

## architecture-21 · Architecture Validation

So baseline với graph và cấu hình bản dựng. Mở change request cho sai lệch chưa duyệt.

Nghiệm thu khi driftCount bằng 0.

## architecture-22 · Technical Debt Management

Ghi tác động, lãi chi phí, hạn và chủ xử lý. Đếm khoản nợ quá hạn theo mức ưu tiên.

Nghiệm thu khi overdueDebt không vượt ngưỡng duyệt.

## architecture-23 · Architecture Cost Analysis

Tính cả hạ tầng và vận hành theo tiền tệ, kỳ và tải đã chốt. So với dự toán.

Nghiệm thu khi monthlyCostMinor không vượt ngưỡng duyệt.

## architecture-24 · Architecture Fitness Functions

Đưa bất biến vào CI và dùng fixture vi phạm để xác nhận kiểm tra thực sự chặn.

Nghiệm thu khi failedFitnessChecks bằng 0.
