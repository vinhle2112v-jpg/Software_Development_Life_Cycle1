# Báo cáo @DEMO · r1

SAMPLE · feature · REP-3

| Thực thi | Tuân thủ | Nghiệm thu |
|---|---|---|
| COMPLETED | NON_COMPLIANT | PENDING_REVIEW |

Mã đối chiếu `33880622dca24cd9565a41a32167ef2e8c9781c455f7b9e23e00d0822614223a`

Đạt 2/3 · Miễn trừ 0 · Baseline BL · đã xác minh

## Việc cần xem xét
- BR-01 · VIOLATED · Mỗi kết luận có nguồn đối chiếu

## Thay đổi so với bản trước
- Rule mới · AC-01, BR-01, FR-01

## Đối chiếu từng rule

| ID | Quy định | Kiểm tra | Quan sát | Bằng chứng | Kết luận |
|---|---|---|---|---|---|
| FR-01 | Có kết luận đối với câu hỏi đã chốt | spec | OUTR1 SATISFIED | R1FR-01 | SATISFIED |
| BR-01 | Mỗi kết luận có nguồn đối chiếu | sources | OUTR1 VIOLATED | R1BR-01 | VIOLATED |
| AC-01 | Nêu rõ giới hạn của kết quả | limitations | OUTR1 SATISFIED | R1AC-01 | SATISFIED |

## RPT-01 · Hoàn thành

- run=R1 · project=DEMO · environment=sandbox · intent=research · objective=Nghiên cứu tính tương thích của định dạng · source=r1 · actor=agent · status=COMPLETED · done=1 · nodes=1
- run=R1 · dispatch=E507dde545c95492d8086ae4d4003d1a9 · node=N1 · outcome=PASS · usage=Ef8287a3e3a354e558481a185d4d6d031

## RPT-02 · Yêu cầu chức năng và phi chức năng

- id=FR-01 · rule=Có kết luận đối với câu hỏi đã chốt · status=SATISFIED · observed=OUTR1 SATISFIED · proof=R1FR-01

## RPT-03 · Quy tắc nghiệp vụ

- id=BR-01 · rule=Mỗi kết luận có nguồn đối chiếu · status=VIOLATED · observed=OUTR1 VIOLATED · proof=R1BR-01

## RPT-04 · Tiêu chí nghiệm thu

- id=AC-01 · rule=Nêu rõ giới hạn của kết quả · status=SATISFIED · observed=OUTR1 SATISFIED · proof=R1AC-01

## RPT-05 · Nguyên tắc và chính sách

- context=scope · actor=owner · id=C · module=GOV-01 · op=constitution · rationale=Đối soát · rule=Giữ lịch sử sửa tiền · scope=SAMPLE
- context=scope · actor=owner · data_class=internal · domain=Du lịch · id=P · module=GOV-02 · op=profile · scope=SAMPLE · tier=STANDARD
- context=scope · actor=owner · id=POL · module=GOV-03 · op=policy · owner=owner · rule=Chỉ soạn đặc tả · scope=SAMPLE

## RPT-06 · Phạm vi

- run=R1 · node=N1 · skill=sdlc-research · action=read · output=OUTR1

## RPT-07 · Thay đổi và phiên bản

- actor=agent · digest=c342b9b8cfa8006ad3c5fd04f7de256d4b2386aa1e599a004578b3a74d1cf426 · id=OUTR1 · module=ART-01 · op=artifact · output=research · revision=R1 · scope=SAMPLE · skill=sdlc-research · source=synthetic

## RPT-08 · Quyết định

Chưa có dữ liệu.

## RPT-09 · Giả định

Chưa có dữ liệu.

## RPT-10 · Kiểm chứng và bằng chứng

- live=True · actor=agent · check=spec · digest=69dcda9dee72485bd5b87327e4fb94fbcb4750f06e582de4f20c07de237700e6 · id=R1FR-01 · module=QUA-04 · op=evidence · result=PASS · scope=SAMPLE · source=simulated/R1FR-01 · target=OUTR1
- live=True · actor=agent · check=sources · digest=f0bf50791e0d9f9f06197227f38fa7ad601cb533277055130abf7524d40f1627 · id=R1BR-01 · module=QUA-04 · op=evidence · result=FAIL · scope=SAMPLE · source=simulated/R1BR-01 · target=OUTR1
- live=True · actor=agent · check=limitations · digest=4ee168b491efe3a09e3070b733b33f6d9ff7fa7d780c0b9d6811abca3ac61c09 · id=R1AC-01 · module=QUA-04 · op=evidence · result=PASS · scope=SAMPLE · source=simulated/R1AC-01 · target=OUTR1
- live=True · actor=agent · id=GR1 · module=QUA-01 · op=gate · scope=SAMPLE · target=OUTR1

## RPT-11 · Chất lượng và bảo mật

- context=scope · actor=agent · control=filtered · id=SEC · module=QUA-03 · op=security · scope=SAMPLE · source=QA-1 · status=PASS
- gate=GR1 · output=OUTR1 · checks=R1FR-01

## RPT-12 · Rủi ro và giới hạn

Chưa có dữ liệu.

## RPT-13 · Truy vết

- run=R1 · node=N1 · output=OUTR1 · skill=sdlc-research
- run=R1 · action=create · actor=agent · id=Ee90f0734e721477eb01a274fd422bcaa · module=OBS-01 · op=audit · outcome=PLANNED · scope=SAMPLE · source=R1
- run=R1 · action=dispatch · actor=agent · id=Ebc953870cb7e4e489dcb1f2c384de117 · module=OBS-01 · op=audit · outcome=RUNNING · scope=SAMPLE · source=R1
- run=R1 · action=return · actor=agent · id=E02f7686d5a6d497b9701dbf50107981d · module=OBS-01 · op=audit · outcome=COMPLETED · scope=SAMPLE · source=R1
- actor=agent · id=LR1 · module=ART-06 · op=link · other=OUTR1 · relation=result · scope=SAMPLE · target=E507dde545c95492d8086ae4d4003d1a9
- rule=FR-01 · baseline=BL · outputs=OUTR1 · evidence=R1FR-01
- rule=BR-01 · baseline=BL · outputs=OUTR1 · evidence=R1BR-01
- rule=AC-01 · baseline=BL · outputs=OUTR1 · evidence=R1AC-01
- run=R1 · snapshot=a3f60f4b644fae7b4fbf06701fa986c1d6abf1318596e7a8f24b5e727af1b3f2 · acceptance=PENDING_REVIEW

## RPT-14 · Tài nguyên

- run=R1 · actor=agent · basis=estimated · calls=1 · cost=10 · id=Ef8287a3e3a354e558481a185d4d6d031 · module=RUN-04 · op=usage · scope=SAMPLE · tokens=600
- basis=estimated · summary=TOTAL · tokens=600 · calls=1 · cost=10

## RPT-15 · Sai lệch và thiếu sót

- id=BR-01 · rule=Mỗi kết luận có nguồn đối chiếu · status=VIOLATED · observed=OUTR1 VIOLATED · proof=R1BR-01

## RPT-16 · Nghiệm thu

- status=PENDING_REVIEW · open=0


---

# Báo cáo @DEMO · r3

SAMPLE · feature · REP-2

| Thực thi | Tuân thủ | Nghiệm thu |
|---|---|---|
| COMPLETED | COMPLIANT | CHANGES_REQUESTED |

Mã đối chiếu `4958b2fe26a4a490d55de604688edf952d30017c66ade69f2d9aed92b17f3e39`

Đạt 3/3 · Miễn trừ 0 · Baseline BL · đã xác minh

## Việc cần xem xét
- FB1 · Bổ sung nguồn và kiểm chứng lại

## Thay đổi so với bản trước
- Kết quả đổi · BR-01 VIOLATED → SATISFIED
- Đổi bằng chứng · AC-01, FR-01
- Lượt thực thi · R1 → R2
- Trạng thái · compliance_status NON_COMPLIANT → COMPLIANT
- Phản hồi và quyết định · REWORK-2

## Đối chiếu từng rule

| ID | Quy định | Kiểm tra | Quan sát | Bằng chứng | Kết luận |
|---|---|---|---|---|---|
| FR-01 | Có kết luận đối với câu hỏi đã chốt | spec | OUTR2 SATISFIED | R2FR-01 | SATISFIED |
| BR-01 | Mỗi kết luận có nguồn đối chiếu | sources | OUTR2 SATISFIED | R2BR-01 | SATISFIED |
| AC-01 | Nêu rõ giới hạn của kết quả | limitations | OUTR2 SATISFIED | R2AC-01 | SATISFIED |

## RPT-01 · Hoàn thành

- run=R2 · project=DEMO · environment=sandbox · intent=research · objective=Nghiên cứu tính tương thích của định dạng · source=r1 · actor=agent · status=COMPLETED · done=1 · nodes=1
- run=R2 · dispatch=E9d2b5285ca7347a8a57667f92bee9bc2 · node=N1 · outcome=PASS · usage=E84ca5a63f3eb415a83623bfc3a3c646e

## RPT-05 · Nguyên tắc và chính sách

- context=scope · actor=owner · id=C · module=GOV-01 · op=constitution · rationale=Đối soát · rule=Giữ lịch sử sửa tiền · scope=SAMPLE
- context=scope · actor=owner · data_class=internal · domain=Du lịch · id=P · module=GOV-02 · op=profile · scope=SAMPLE · tier=STANDARD
- context=scope · actor=owner · id=POL · module=GOV-03 · op=policy · owner=owner · rule=Chỉ soạn đặc tả · scope=SAMPLE

## RPT-06 · Phạm vi

- run=R2 · node=N1 · skill=sdlc-research · action=read · output=OUTR2

## RPT-07 · Thay đổi và phiên bản

- actor=agent · digest=feac7b3e162906744e23e35e05ae9b2dedcf9429ad51aa492832e45cb84623ef · id=OUTR2 · module=ART-01 · op=artifact · output=research · revision=R2 · scope=SAMPLE · skill=sdlc-research · source=synthetic

## RPT-10 · Kiểm chứng và bằng chứng

- live=True · actor=agent · check=spec · digest=7436178c4c51190ddcc8afa95b51fa763667349a68535ae468fdbde463e477b9 · id=R2FR-01 · module=QUA-04 · op=evidence · result=PASS · scope=SAMPLE · source=simulated/R2FR-01 · target=OUTR2
- live=True · actor=agent · check=sources · digest=bfd582b54ffc5af9578101356081b3c40fc1ccfa011e9925ff4270f072129999 · id=R2BR-01 · module=QUA-04 · op=evidence · result=PASS · scope=SAMPLE · source=simulated/R2BR-01 · target=OUTR2
- live=True · actor=agent · check=limitations · digest=cd6691a517f5f0b5240e27758b7b6ea72eaa76100295cd05f4145702d09cc5c9 · id=R2AC-01 · module=QUA-04 · op=evidence · result=PASS · scope=SAMPLE · source=simulated/R2AC-01 · target=OUTR2
- live=True · actor=agent · id=GR2 · module=QUA-01 · op=gate · scope=SAMPLE · target=OUTR2

## RPT-11 · Chất lượng và bảo mật

- context=scope · actor=agent · control=filtered · id=SEC · module=QUA-03 · op=security · scope=SAMPLE · source=QA-1 · status=PASS
- gate=GR2 · output=OUTR2 · checks=R2FR-01

## RPT-13 · Truy vết

- run=R2 · node=N1 · output=OUTR2 · skill=sdlc-research
- run=R2 · action=create · actor=agent · id=Edf7564fb736a4df482def178a4c0c7a3 · module=OBS-01 · op=audit · outcome=PLANNED · scope=SAMPLE · source=R2
- run=R2 · action=dispatch · actor=agent · id=E3ca17850b61947249cfcb007455fedbf · module=OBS-01 · op=audit · outcome=RUNNING · scope=SAMPLE · source=R2
- run=R2 · action=return · actor=agent · id=Ec808fcc564ec45c6a68aae151672e066 · module=OBS-01 · op=audit · outcome=COMPLETED · scope=SAMPLE · source=R2
- actor=agent · id=LR2 · module=ART-06 · op=link · other=OUTR2 · relation=result · scope=SAMPLE · target=E9d2b5285ca7347a8a57667f92bee9bc2
- rule=FR-01 · baseline=BL · outputs=OUTR2 · evidence=R2FR-01
- rule=BR-01 · baseline=BL · outputs=OUTR2 · evidence=R2BR-01
- rule=AC-01 · baseline=BL · outputs=OUTR2 · evidence=R2AC-01
- run=R2 · snapshot=972ee237fe0f498ef6bc1ab7b07b3a093c933cf234afa3a62eaf887c624a598d · acceptance=PENDING_REVIEW

## RPT-14 · Tài nguyên

- run=R2 · actor=agent · basis=estimated · calls=1 · cost=10 · id=E84ca5a63f3eb415a83623bfc3a3c646e · module=RUN-04 · op=usage · scope=SAMPLE · tokens=600
- basis=estimated · summary=TOTAL · tokens=600 · calls=1 · cost=10

## RPT-16 · Nghiệm thu

- status=CHANGES_REQUESTED · open=1
- action=FIX · actor=owner · at=1797825257304979234 · baseline=BL · digest=33880622dca24cd9565a41a32167ef2e8c9781c455f7b9e23e00d0822614223a · id=FB1 · reason=Bổ sung nguồn và kiểm chứng lại · receipt=simulated-FB1 · reference=NONE · report_id=@DEMO · revision=1 · route=sdlc-defect-resolution · rule=BR-01 · scope=SAMPLE · version=1.0
- actor=owner · action=REWORK · id=REWORK-2 · before=R1 · after=R2 · at=1797825257363594422


---

# Báo cáo @DEMO · r5

SAMPLE · feature · REP-1

| Thực thi | Tuân thủ | Nghiệm thu |
|---|---|---|
| COMPLETED | COMPLIANT | ACCEPTED |

Mã đối chiếu `7e50bfa98b22aa209d089b23f095e013ff94f7353abc4d006fc96509e0f0d2ec`

Đạt 3/3 · Miễn trừ 0 · Baseline BL · đã xác minh

## Việc cần xem xét
Không có sai lệch đã ghi nhận.

## Thay đổi so với bản trước
- Trạng thái · acceptance_status PENDING_REVIEW → ACCEPTED
- Phản hồi và quyết định · ACCEPT1

## RPT-01 · Hoàn thành

- run=R2 · project=DEMO · environment=sandbox · intent=research · objective=Nghiên cứu tính tương thích của định dạng · source=r1 · actor=agent · status=COMPLETED · done=1 · nodes=1
- run=R2 · dispatch=E9d2b5285ca7347a8a57667f92bee9bc2 · node=N1 · outcome=PASS · usage=E84ca5a63f3eb415a83623bfc3a3c646e

## RPT-16 · Nghiệm thu

- status=ACCEPTED · open=0
- action=FIX · actor=owner · at=1797825257304979234 · baseline=BL · digest=33880622dca24cd9565a41a32167ef2e8c9781c455f7b9e23e00d0822614223a · id=FB1 · reason=Bổ sung nguồn và kiểm chứng lại · receipt=simulated-FB1 · reference=NONE · report_id=@DEMO · revision=1 · route=sdlc-defect-resolution · rule=BR-01 · scope=SAMPLE · version=1.0
- action=REWORK · actor=owner · after=R2 · at=1797825257363594422 · before=R1 · id=REWORK-2
Xem REP-3 để đọc đầy đủ.
