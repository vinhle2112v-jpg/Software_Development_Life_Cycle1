---
name: sdlc-task-definition
description: Viết Task Contract 1.0 cho từng đơn vị công việc trước khi giao agent.
---

# Viết task để giao việc

Kết quả cần có là người hoặc agent nhận task làm được ngay, biết được sửa gì, không được sửa gì và khi nào phải dừng, mà không cần đoán. Task mơ hồ khiến agent tự mở rộng phạm vi hoặc báo xong khi chưa kiểm tra.

## Chọn đúng skill

| Tình huống | Dùng |
|---|---|
| Đã chia việc, cần viết hợp đồng cho từng task | Skill này |
| Chưa biết chia thành những phần nào | [sdlc-work-breakdown](../sdlc-work-breakdown/SKILL.md) |
| Cần dự trù thời gian hoặc token | [sdlc-estimation](../sdlc-estimation/SKILL.md) |
| Task đã chốt nhưng phạm vi vừa thay đổi | [sdlc-replanning](../sdlc-replanning/SKILL.md) |

Bỏ qua khi thiết kế chưa duyệt. Trả việc về Phase 3 thay vì để task tự quyết thiết kế.

## Quy tắc bắt buộc

- **TSK-01** Mỗi task có một mục tiêu và ít nhất một đầu ra kiểm tra được.
- **TSK-02** Ghi `read` và `write` bằng đường dẫn tương đối cụ thể, vùng ghi nhỏ nhất có thể. Không dùng ký tự đại diện, đường dẫn tuyệt đối hoặc `..`.
- **TSK-03** Mỗi task trỏ về yêu cầu, quy tắc hoặc AC qua `refs` và tài liệu thiết kế qua `artifacts`. Việc kỹ thuật cũng phải có căn cứ.
- **TSK-04** Mỗi task có phép kiểm nêu kết quả mong đợi và bằng chứng cần nộp.
- **TSK-05** Không đưa quyết định về phạm vi, hành vi hoặc thiết kế vào task. Ghi chúng trong `escalate` để người nhận dừng lại và hỏi.

## Các bước

1. **Kiểm tra đầu vào.** Cần có kết quả chia việc và thiết kế đã duyệt. Nếu thiếu, trả BLOCKED kèm tên phần thiếu.
2. **Viết mục tiêu** bằng một câu nêu kết quả, không phải hoạt động. Nếu cần chữ "và" để nối hai kết quả, thử tách task.
3. **Giới hạn phạm vi.** Ghi `include`, `exclude`, `constraints`. Trong `exclude`, nêu việc gần kề mà người nhận dễ tiện tay làm thêm.
4. **Xác nhận tệp.** Mở mã nguồn để kiểm tra đường dẫn cần đọc và sửa. Đánh dấu tệp sẽ tạo mới trong `outputs`.
5. **Gắn nguồn và phép kiểm.** Mỗi `verification` trỏ tới một ca kiểm thử đã thiết kế. `refs` phải chứa AC của ca đó.
6. **Ghi điều kiện bắt đầu và kết thúc.** `ready` nêu điều phải đúng trước khi làm. `done` nêu điều người review sẽ kiểm tra.
7. **Ghi đường lui.** `checkpoint` nêu khi nào lưu mốc, cách hoàn tác đúng phần của task và cách làm tiếp.
8. **Ghép kết quả** ước lượng, ngữ cảnh, phụ thuộc từ các skill tương ứng vào [mẫu task](templates/task.json). Kiểm tra theo [schema](templates/schema.json).

## Tách hay gộp

| Dấu hiệu | Làm |
|---|---|
| Có hai mục tiêu hoặc cần hai người duyệt khác nhau | Tách |
| Không thể kiểm tra từng phần độc lập | Gộp |
| Dừng giữa chừng sẽ để hệ thống hỏng | Gộp phần phải đổi cùng lúc |
| Hai task cùng sửa một tệp | Gộp, hoặc đặt phụ thuộc để chạy lần lượt |
| Ngữ cảnh vượt ngân sách | Tách theo đầu ra |

Việc nhỏ có thể chỉ cần một task. Task rủi ro cao cần thêm điều kiện dừng, bước hoàn tác và phép kiểm từ chối.

## Ví dụ minh họa

- **Sai:** "Làm phần quyền sửa đơn, viết test đầy đủ." Không rõ tệp nào, quyền nào, test nào và khi nào dừng.
- **Đúng:**
  - Mục tiêu: service từ chối sửa đơn khi người gọi không phải chủ đơn.
  - Được sửa: `src/leave/service.py`, `tests/leave/test_permission.py`.
  - Không làm: đổi mô hình vai trò, sửa giao diện.
  - Kiểm tra: người khác gọi sửa thì bị từ chối, đơn giữ nguyên.
  - Dừng và hỏi: khi phát hiện quản lý cũng cần quyền sửa.

Không dùng tên tệp hoặc quy tắc trong ví dụ cho dự án thật.

## Lỗi thường gặp

- Đoán đường dẫn mà không mở mã nguồn.
- Ghi vùng sửa là cả thư mục `src` cho tiện.
- Ghi `done` là "code chạy được" hoặc "test pass" mà không nêu ca nào.
- Giấu quyết định chưa chốt trong mô tả, khiến người nhận tự chọn.

## Khi nào xong

Trả COMPLETED khi đủ cả bốn điều:

- Người chưa đọc cuộc trao đổi vẫn làm được task từ nội dung đã ghi.
- Mọi đường dẫn đã được đối chiếu với mã nguồn hoặc đánh dấu là tạo mới.
- Mỗi task có nguồn, phép kiểm, điều kiện bắt đầu, kết thúc và dừng.
- Không còn trường của mẫu mang dữ liệu demo.

Nếu chưa đủ, trả NEEDS_INPUT hoặc BLOCKED kèm ID task và trường còn thiếu. Giữ nguyên ID khi sửa task. Kế hoạch chỉ sẵn sàng sau khi sdlc-planning kiểm tra toàn bộ.

## Đọc thêm khi cần

| Khi nào | Mở | Lấy gì |
|---|---|---|
| Cần đưa task vào kế hoạch và chạy kiểm tra | [workflow.md](workflow.md) | Mục 1 và 2, lệnh sources, authority và check |
| Cần tra kiến thức cho phạm vi hoặc phép kiểm | [references.md](references.md) | Đúng một mục theo dấu hiệu |
| Được skill khác gọi | [contract.md](contract.md) và [contract.yaml](contract.yaml) | Dạng yêu cầu, phản hồi và trạng thái |
| Host có chạy [Governance](../../shared/governance-contract/README.md) | `python3 shared/governance-contract/govern.py describe sdlc-task-definition` từ gốc gói | Module phải kiểm tra. Thiếu module bắt buộc thì trả BLOCKED |
| Trước khi bàn giao trong runtime | `sdlc guide rules sdlc-task-definition`, `sdlc guide verify sdlc-task-definition` | Rule cần bằng chứng |
| Cần giới hạn hoặc báo cáo | [Giới hạn](../../skills/sdlc/OPT.md), [báo cáo](../../shared/reporting/README.md), [tích hợp](../../integration/README.md) | Ngân sách, mẫu báo cáo, quyền của host |

Khi chỉ soạn task trong chat, không cần chạy các lệnh trên. Viết task không đồng nghĩa với được phép thực hiện task.
