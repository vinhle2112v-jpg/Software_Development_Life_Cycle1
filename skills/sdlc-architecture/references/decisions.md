# Bảng quyết định cho kiến trúc

Mở đúng bảng đang cần. Đây là gợi ý theo dấu hiệu, yêu cầu và số đo của dự án luôn được ưu tiên.

## Một ứng dụng hay nhiều dịch vụ

| Dấu hiệu | Nghiêng về |
|---|---|
| Một đội, nghiệp vụ còn thay đổi nhiều | Một ứng dụng chia module |
| Dữ liệu các phần phải khớp ngay lập tức | Một ứng dụng, một database |
| Nhiều đội cần phát hành độc lập | Tách theo nghiệp vụ mà từng đội phụ trách |
| Một phần có tải hoặc tài nguyên khác hẳn, đã đo được | Tách riêng phần đó |
| Một phần phải cách ly vì bảo mật hoặc quy định | Tách riêng phần đó |

Tách dịch vụ sau dễ hơn gộp lại. Điều kiện để tách được sau này là module không đọc bảng của nhau.

## Đặt ranh giới ở đâu

| Câu hỏi | Nếu có |
|---|---|
| Hai thứ luôn đổi cùng nhau? | Cùng một phần |
| Phải đúng cùng lúc trong một giao dịch? | Cùng một phần |
| Người khác nhau chịu trách nhiệm? | Có thể là hai phần |
| Cùng một từ nhưng hai bộ phận hiểu khác nhau? | Hai phần, có chỗ chuyển đổi rõ ràng |
| Một phần chỉ chuyển tiếp lời gọi? | Bỏ phần đó |

## Cách giao tiếp

| Nhu cầu | Gợi ý | Phải trả lời |
|---|---|---|
| Cần kết quả để đi tiếp | Gọi hàm hoặc gọi đồng bộ | Chờ tối đa bao lâu, hết hạn thì sao |
| Không cần chờ, chấp nhận trễ | Hàng đợi hoặc event | Nhận trùng, sai thứ tự, hàng đợi đầy |
| Ghi dữ liệu và báo cho nơi khác | Ghi việc cần gửi cùng giao dịch, gửi sau | Ai gửi lại khi lỗi, ai dọn |
| Nhiều bước trên nhiều hệ thống | Lưu trạng thái từng bước, có thao tác bù | Bù không được thì ai xử lý |

## Có nên thêm thành phần

| Thành phần | Chỉ thêm khi | Thử trước |
|---|---|---|
| Cache | Đã đo truy vấn chậm, chấp nhận dữ liệu cũ trong một khoảng rõ ràng | Chỉ mục, sửa truy vấn |
| Hàng đợi riêng | Bảng trong database không đáp ứng, đã đo | Bảng việc cần làm |
| Bản sao chỉ đọc | Báo cáo làm chậm người dùng, đã đo | Chạy báo cáo lúc ít tải |
| Công cụ tìm kiếm | Tìm toàn văn của database không đủ | Chỉ mục toàn văn có sẵn |
| Thêm loại database | Kiểu truy cập khác hẳn, đội biết vận hành | Tính năng có sẵn của database hiện tại |

## Mẫu sơ đồ

Dùng Mermaid để sơ đồ nằm cùng mã nguồn. Ghi trên mũi tên dữ liệu gì đi qua, không ghi "gọi".

```mermaid
flowchart LR
  nv[Nhân viên] -->|đơn nghỉ| web
  subgraph app [Ứng dụng]
    web[Web và API] --> leave[leave: ghi đơn nghỉ]
    web --> people[people: ghi nhân viên]
    leave -->|hỏi người quản lý| people
    leave -->|việc cần gửi, cùng giao dịch| outbox[(Bảng việc cần gửi)]
    notify[notify: gửi email] -->|hỏi việc chưa gửi| leave
  end
  notify -->|tên và ngày nghỉ| mail[Dịch vụ email bên ngoài]
```

Với sơ đồ này, `notify` phụ thuộc `leave`, `leave` phụ thuộc `people`, không có chiều ngược lại. Chỉ `leave` chạm vào bảng việc cần gửi, `notify` hỏi qua giao diện công khai. Mũi tên ra dịch vụ email cắt qua ranh giới tin cậy, nên cần xét dữ liệu nào được gửi.

## Chuyển dần từ hệ thống cũ

1. Viết test giữ hành vi hiện tại của phần sắp tách.
2. Đặt một lớp mỏng ở phía trước để đổi hướng từng chức năng.
3. Chuyển một chức năng hay thay đổi nhưng ít rủi ro trước.
4. Chạy song song, so kết quả, giữ khả năng đổi hướng ngược lại.
5. Xóa phần cũ khi không còn lượt gọi. Bước này hay bị bỏ quên, nên cần có người phụ trách.
