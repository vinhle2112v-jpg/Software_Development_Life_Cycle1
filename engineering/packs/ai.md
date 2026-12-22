# AI, ML & LLM Engineering · v27.0.0

Chốt mục tiêu đo, nguồn dữ liệu hợp lệ, giới hạn quyền và phương án chuyển người xử lý.

**Chủ trì** — sdlc-architecture

**Kích hoạt** — ai-processing

**Phụ thuộc** — testing

**Bằng chứng** — Model card, phiên bản prompt, tập đánh giá có quyền sử dụng và báo cáo sai số

[Quy trình, hợp đồng đo và nghiệm thu](README.md)

## ai-01 · Use case suitability

Đo phương án quy tắc đơn giản trước khi chọn mô hình và ghi lợi ích thực.

Nghiệm thu khi unjustifiedModels bằng 0.

## ai-02 · Dataset governance

Ghi nguồn, quyền sử dụng, phạm vi xử lý và bằng chứng loại dữ liệu bị rút.

Nghiệm thu khi unlicensedSamples bằng 0.

## ai-03 · Evaluation design

Tách tập theo thời gian hoặc nhóm thực thể, kiểm tra trùng với tập đánh giá.

Nghiệm thu khi overlappingSamples bằng 0.

## ai-04 · Model quality

Chốt thước đo theo tác vụ, phân nhóm và điều kiện không đủ mẫu.

Nghiệm thu khi taskScoreBps đạt tối thiểu ngưỡng duyệt.

## ai-05 · Retrieval quality

Đối chiếu phát biểu với đoạn tham chiếu và phạm vi truy cập của người dùng.

Nghiệm thu khi unsupportedClaims không vượt ngưỡng duyệt.

## ai-06 · Tool safety

Giới hạn công cụ và tác động ngoài, dùng môi trường mô phỏng kiểm tra yêu cầu phê duyệt.

Nghiệm thu khi unapprovedActions bằng 0.

## ai-07 · Inference budget

Tính chi phí theo 1.000 tác vụ gồm retry và gọi công cụ, chốt tiền tệ.

Nghiệm thu khi costPerThousandMinor không vượt ngưỡng duyệt.

## ai-08 · Drift & fallback

So tập chuẩn theo phiên bản, thử chuyển mô hình và chuyển xử lý thủ công.

Nghiệm thu khi fallbackFailures bằng 0.
