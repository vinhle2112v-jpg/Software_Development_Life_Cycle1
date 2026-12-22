# Frontend Engineering Pack · 15.7.0

Dùng gói này để chuyển yêu cầu giao diện thành quyết định có thể kiểm thử. 24 nhóm dưới đây là tài nguyên dùng chung của 121 skill. Mỗi mục trong ảnh có mã, nhóm phụ trách, ý nghĩa và cách kiểm tra trong [topics.json](topics.json). [Modern Web Guidance](modern-web-guidance.md) do nhóm soạn cho framework dựa trên các tiêu chuẩn web, không yêu cầu cài skill bên ngoài.

## Bắt đầu

Sau khi giải nén, mở thư mục sdlc-skills. Có thể thay sdlc bằng python3 launch.py. Cài wheel trong môi trường riêng nếu dùng dòng lệnh thường xuyên.

~~~sh
python3 -m pip install --no-index dist/*.whl
sdlc doctor
sdlc frontend catalog
sdlc frontend modern-web-guidance
sdlc frontend guide fe-02
sdlc frontend topics NET
sdlc frontend topic NET-14
python3 examples/frontend/demo.py
sdlc frontend vitals examples/frontend/metrics.json
~~~

Với dự án đã cài v14.6, lưu trạng thái dự án và sao lưu .spec trước khi nâng cấp. Dùng CLI mới, thay PROJECT bằng đường dẫn dự án. Kiểm tra thay đổi trước khi áp dụng. Nếu cần khôi phục, dùng lại wheel cũ cùng bản sao dự án ở đúng phiên bản.

~~~sh
sdlc --root PROJECT update --check
sdlc --root PROJECT update
sdlc --root PROJECT doctor
~~~

## Từ đặc tả đến nghiệm thu

1. Tại dự án, lập [đặc tả](../../shared/feature/README.md). Phân loại web bằng web, frontend, form, seo, pwa hoặc nhóm routing. Với UI, thêm tín hiệu liên quan như interactive, network, client-cache, motion, offline hay analytics khi có yêu cầu. Không suy ra website chỉ từ API máy chủ. Rà lại phạm vi sau khi đổi tín hiệu.
2. Nếu chưa khởi tạo, chạy sdlc engineering init. Trong .spec/engineering.json đặt "frontend_review" thành true để yêu cầu review khi có nhóm phù hợp. Mặc định tắt. backend_review bật độc lập. Sau nâng cấp, chạy lại kế hoạch và duyệt lại quyết định nếu digest thay đổi.
3. Thay LOGIN bằng ID thực. Chỉ mở hướng dẫn của nhóm được chọn, tra mã chủ đề khi có câu hỏi. Đối chiếu yêu cầu, trình duyệt mục tiêu và tiêu chí pass trước khi chốt. Nếu thiếu thông tin làm thay đổi hành vi, hỏi chủ sản phẩm và ghi lại quyết định.

~~~sh
sdlc frontend plan LOGIN
sdlc engineering context LOGIN sdlc-ui-design 2
sdlc frontend template LOGIN > review.json
~~~

4. Điền [review](review.schema.json) cho từng nhóm đã chọn. APPLY cần reason, test và đủ trường parameters dạng chuỗi. Giữ giá trị đã kế thừa từ đặc tả. EXCLUDE cần lý do cụ thể, test bằng EXCLUDED và parameters chỉ có exception trùng lý do. Không loại tất cả. Tham khảo [ví dụ đăng nhập](../../examples/frontend/login-review.json).

~~~sh
sdlc frontend check LOGIN review.json
sdlc engineering template LOGIN > proposal.json
~~~

5. REVIEW_REQUIRED chỉ xác nhận hồ sơ đủ để xem xét. Đưa đối tượng review vào trường frontend của proposal, hoàn thiện các phần khác rồi theo [quy trình quyết định và phê duyệt](../README.md). Gắn feature, feature_digest và engineering_digest vào yêu cầu ghi có kiểm soát ở Phase 4–6. Thay đổi yêu cầu phải qua đánh giá tác động và duyệt lại khi cần.
6. Với mỗi nhóm APPLY, lưu bằng chứng thật đã lọc dữ liệu nhạy cảm. Tạo .spec/frontend-results/LOGIN.json theo [schema](results.schema.json) với feature, decision_digest, revision và results theo ID nhóm. Mỗi kết quả cần test, result, file tương đối trong dự án, sha256 của byte tệp, browser có phiên bản và viewport như 320x760. Đính kèm ma trận kiểm thử đầy đủ trong tệp nếu kiểm tra nhiều cấu hình. Chạy sdlc frontend report LOGIN FILE REVISION với FILE là đường dẫn hồ sơ. Báo cáo riêng có trạng thái phê duyệt UNVERIFIED.
7. Phase 6 đối chiếu kết quả với quyết định đã duyệt, test, revision và SHA-256. Thiếu bằng chứng, FAIL, UNKNOWN hoặc tệp cũ cần xử lý trước phát hành. MATCHED không chứng minh nội dung tệp là đúng. Vẫn cần .spec/observations/LOGIN.json và kết quả Backend nếu áp dụng. Đọc RPT08, RPT10, RPT13 và RPT15 để truy vết sai lệch. Lưu phiên bản cũ của hồ sơ và bằng chứng trước khi sửa, kiểm thử lại và ghi quyết định mới.

## Phạm vi kiểm tra

Demo mô phỏng phê duyệt và bằng chứng trong thư mục tạm rồi đổi một tệp để kiểm tra chặn sai lệch. Chạy python3 examples/frontend/browser_smoke.py khi có Playwright và Chromium để kiểm tra biểu mẫu cục bộ ở ba chiều rộng. Thay bằng kiểm thử dự án trước khi nghiệm thu.

Lệnh vitals tính p75 theo hạng gần nhất cho LCP và INP theo ms cùng CLS không đơn vị. Chỉ gộp mẫu cùng phân khúc, khoảng thời gian và cách thu thập. Mẫu lab chỉ dùng chẩn đoán. Với field, kiểm tra cỡ mẫu, quyền thu thập và ngân sách đã chốt. CLI không tự đo, xác minh nguồn hoặc tự gắn kết quả vào điều kiện phát hành.

## Các mốc tích hợp trong một bản phát hành

| Mốc | Hướng dẫn | Skill chính | Câu hỏi cần chốt |
|---|---|---|---|
| 15.0.0 | [FE-01 · Web Fundamentals](fe-01.md) | sdlc-ui-design | Nội dung nào phải dùng được ngay khi HTML tới trình duyệt? |
| 15.0.0 | [FE-02 · Modern Web Guidance](fe-02.md) | sdlc-ui-design | Trình duyệt mục tiêu và yêu cầu tối thiểu của tác vụ là gì? |
| 15.1.0 | [FE-03 · Rendering](fe-03.md) | sdlc-architecture | Tuyến có cần HTML lập chỉ mục hoặc dữ liệu riêng từng người không? |
| 15.1.0 | [FE-04 · Performance](fe-04.md) | sdlc-performance-optimization | Người dùng thực có thiết bị và mạng nào, dữ liệu đo đủ chưa? |
| 15.2.0 | [FE-05 · State Management](fe-05.md) | sdlc-logic-design | Ai sở hữu dữ liệu và thời điểm phải xóa? |
| 15.2.0 | [FE-06 · Networking](fe-06.md) | sdlc-integration-design | Hành động nào có thể thử lại và làm sao xác định kết quả chưa rõ? |
| 15.2.0 | [FE-07 · Caching & Storage](fe-07.md) | sdlc-data-design | Dữ liệu nào được giữ sau đăng xuất và trong bao lâu? |
| 15.3.0 | [FE-08 · Architecture](fe-08.md) | sdlc-architecture | Nhóm nào sở hữu interface và nhịp phát hành nào cần độc lập? |
| 15.3.0 | [FE-16 · Design Systems](fe-16.md) | sdlc-ui-design | Hệ thống thiết kế nào có thẩm quyền và đang ở phiên bản nào? |
| 15.4.0 | [FE-14 · UI Engineering](fe-14.md) | sdlc-ui-design | Đâu là tác vụ chính ở từng kích thước hiển thị? |
| 15.4.0 | [FE-15 · UX Engineering](fe-15.md) | sdlc-ux-design | Khi bị gián đoạn, người dùng cần tiếp tục từ đâu? |
| 15.4.0 | [FE-17 · Responsive Design](fe-17.md) | sdlc-ui-design | Nội dung vỡ ở đâu với font và bản dịch thực? |
| 15.4.0 | [FE-18 · Forms & Validation](fe-18.md) | sdlc-ux-design | Trường nào bắt buộc và khi nào lỗi được thông báo? |
| 15.4.0 | [FE-21 · Animation & Motion](fe-21.md) | sdlc-ui-design | Chuyển động giải thích thay đổi nào cho người dùng? |
| 15.5.0 | [FE-09 · Security](fe-09.md) | sdlc-security-design | Thông tin nào được phép xuất hiện ở client? |
| 15.5.0 | [FE-10 · Accessibility](fe-10.md) | sdlc-ux-design | Phiên bản WCAG, mức và công nghệ hỗ trợ nào được yêu cầu? |
| 15.5.0 | [FE-11 · Internationalization](fe-11.md) | sdlc-ui-design | Hỗ trợ locale nào và lấy múi giờ theo nguồn nào? |
| 15.6.0 | [FE-19 · Routing & Navigation](fe-19.md) | sdlc-ux-design | Liên kết nào cần mở trực tiếp và trạng thái nào tồn tại khi quay lại? |
| 15.6.0 | [FE-20 · SEO & Metadata](fe-20.md) | sdlc-ui-design | Nội dung nào được công khai và URL chính tắc là gì? |
| 15.6.0 | [FE-22 · Browser Compatibility](fe-22.md) | sdlc-technology-selection | Phiên bản thực tế nào nằm trong chính sách hỗ trợ? |
| 15.6.0 | [FE-23 · Build & Tooling](fe-23.md) | sdlc-pipeline-management | Bản dựng có tái lập được từ nguồn đã chốt không? |
| 15.6.0 | [FE-24 · Progressive Web Apps](fe-24.md) | sdlc-architecture | Tác vụ nào vẫn phải hoạt động khi không kết nối? |
| 15.7.0 | [FE-12 · Observability](fe-12.md) | sdlc-observability | Dữ liệu nào thực sự cần thiết và có căn cứ thu thập? |
| 15.7.0 | [FE-13 · Testing](fe-13.md) | sdlc-test-design | Lỗi nào cần trình duyệt thật để tái hiện? |

## Đối chiếu 9 ảnh theo thứ tự gốc


### Ảnh 1 · Rendering

- RND-01 · CSR vs SSR → fe-03
- RND-02 · Static Generation (SSG) → fe-03
- RND-03 · Incremental Static Regen → fe-03
- RND-04 · Streaming SSR → fe-03
- RND-05 · Hydration → fe-03
- RND-06 · Partial Hydration → fe-03
- RND-07 · Islands Architecture → fe-03
- RND-08 · React Server Components → fe-03
- RND-09 · Edge Rendering → fe-03
- RND-10 · Critical Rendering Path → fe-04
- RND-11 · Reflow and Repaint → fe-04
- RND-12 · Virtual DOM → fe-08
- RND-13 · Reconciliation → fe-08
- RND-14 · Layout Thrashing → fe-04
- RND-15 · Paint and Composite → fe-21
- RND-16 · Lazy Rendering → fe-03
- RND-17 · Pre-rendering → fe-03
- RND-18 · SEO and Rendering → fe-20
- RND-19 · Suspense Boundaries → fe-03
- RND-20 · Choosing a Strategy → fe-03

### Ảnh 2 · Performance

- PRF-01 · Core Web Vitals → fe-04
- PRF-02 · LCP → fe-04
- PRF-03 · INP → fe-04
- PRF-04 · CLS → fe-04
- PRF-05 · TTFB → fe-04
- PRF-06 · Code Splitting → fe-23
- PRF-07 · Tree Shaking → fe-23
- PRF-08 · Lazy Loading → fe-04
- PRF-09 · Image Optimization → fe-04
- PRF-10 · Font Loading → fe-04
- PRF-11 · Bundle Analysis → fe-23
- PRF-12 · Prefetch and Preload → fe-04
- PRF-13 · Compression → fe-04
- PRF-14 · Debounce and Throttle → fe-05
- PRF-15 · Memoization → fe-05
- PRF-16 · Virtualized Lists → fe-04
- PRF-17 · Web Workers → fe-04
- PRF-18 · Performance Budgets → fe-04
- PRF-19 · Lighthouse → fe-13
- PRF-20 · Real User Monitoring → fe-12

### Ảnh 3 · State Management

- STA-01 · Local vs Global State → fe-05
- STA-02 · Context API → fe-05
- STA-03 · Redux Toolkit → fe-05
- STA-04 · Zustand → fe-05
- STA-05 · Server State → fe-05
- STA-06 · TanStack Query → fe-05
- STA-07 · Normalized State → fe-05
- STA-08 · Derived State → fe-05
- STA-09 · Immutability → fe-05
- STA-10 · Optimistic Updates → fe-05
- STA-11 · Cache Invalidation → fe-07
- STA-12 · Form State → fe-18
- STA-13 · URL as State → fe-19
- STA-14 · State Machines → fe-05
- STA-15 · Signals → fe-05
- STA-16 · Avoiding Prop Drilling → fe-08
- STA-17 · Selectors → fe-05
- STA-18 · Persisting State → fe-07
- STA-19 · Sync Across Tabs → fe-05
- STA-20 · Choosing a Store → fe-05

### Ảnh 4 · Networking

- NET-01 · REST vs GraphQL → fe-06
- NET-02 · HTTP Caching → fe-07
- NET-03 · ETags → fe-06
- NET-04 · Pagination → fe-06
- NET-05 · Infinite Scroll → fe-15
- NET-06 · Polling → fe-06
- NET-07 · WebSockets → fe-06
- NET-08 · Server-Sent Events → fe-06
- NET-09 · Retries and Backoff → fe-06
- NET-10 · Request Deduping → fe-06
- NET-11 · Request Cancellation → fe-06
- NET-12 · Batching Requests → fe-06
- NET-13 · BFF Pattern → fe-08
- NET-14 · CORS → fe-09
- NET-15 · Handling Rate Limits → fe-06
- NET-16 · Offline Queue → fe-24
- NET-17 · Error Handling → fe-06
- NET-18 · Timeouts → fe-06
- NET-19 · API Contracts → fe-06
- NET-20 · HTTP/2 and HTTP/3 → fe-06

### Ảnh 5 · Caching

- CHE-01 · Browser Cache → fe-07
- CHE-02 · Service Workers → fe-24
- CHE-03 · Cache API → fe-07
- CHE-04 · IndexedDB → fe-07
- CHE-05 · LocalStorage → fe-07
- CHE-06 · SessionStorage → fe-07
- CHE-07 · Stale While Revalidate → fe-07
- CHE-08 · CDN Caching → fe-07
- CHE-09 · Cache Busting → fe-23
- CHE-10 · PWA Basics → fe-24
- CHE-11 · Offline First → fe-24
- CHE-12 · Background Sync → fe-24
- CHE-13 · Precaching → fe-24
- CHE-14 · App Shell → fe-24
- CHE-15 · Cache Keys → fe-07
- CHE-16 · Versioned Assets → fe-23
- CHE-17 · Storage Quotas → fe-07
- CHE-18 · Data Sync → fe-24
- CHE-19 · Conflict Resolution → fe-24
- CHE-20 · Push Notifications → fe-24

### Ảnh 6 · Architecture

- ARC-01 · Component Design → fe-08
- ARC-02 · Design Systems → fe-16
- ARC-03 · Atomic Design → fe-16
- ARC-04 · Monorepos → fe-08
- ARC-05 · Micro Frontends → fe-08
- ARC-06 · Module Federation → fe-08
- ARC-07 · Folder Structure → fe-08
- ARC-08 · Feature Modules → fe-08
- ARC-09 · Routing → fe-19
- ARC-10 · Plugin Architecture → fe-08
- ARC-11 · Shared Libraries → fe-16
- ARC-12 · Theming → fe-16
- ARC-13 · Feature Flags → fe-08
- ARC-14 · Config Driven UI → fe-14
- ARC-15 · Separation of Concerns → fe-08
- ARC-16 · Clean Architecture → fe-08
- ARC-17 · Code Ownership → fe-08
- ARC-18 · Dependency Boundaries → fe-08
- ARC-19 · Scalability → fe-08
- ARC-20 · Documentation → fe-08

### Ảnh 7 · Security

- SEC-01 · XSS → fe-09
- SEC-02 · CSRF → fe-09
- SEC-03 · Content Security Policy → fe-09
- SEC-04 · CORS → fe-09
- SEC-05 · Clickjacking → fe-09
- SEC-06 · Secure Cookies → fe-09
- SEC-07 · Token Storage → fe-09
- SEC-08 · OAuth with PKCE → fe-09
- SEC-09 · JWT Handling → fe-09
- SEC-10 · Input Sanitization → fe-09
- SEC-11 · Dependency Audits → fe-23
- SEC-12 · Subresource Integrity → fe-09
- SEC-13 · HTTPS Everywhere → fe-09
- SEC-14 · Iframe Sandboxing → fe-09
- SEC-15 · Permissions Policy → fe-09
- SEC-16 · No Secrets in Frontend → fe-09
- SEC-17 · Auth Flows → fe-09
- SEC-18 · Session Timeout → fe-09
- SEC-19 · Security Headers → fe-09
- SEC-20 · Third Party Scripts → fe-09

### Ảnh 8 · Accessibility

- A11Y-01 · Semantic HTML → fe-01
- A11Y-02 · ARIA Roles → fe-10
- A11Y-03 · Keyboard Navigation → fe-10
- A11Y-04 · Focus Management → fe-10
- A11Y-05 · Screen Readers → fe-10
- A11Y-06 · Color Contrast → fe-14
- A11Y-07 · Alt Text → fe-10
- A11Y-08 · Forms and Labels → fe-18
- A11Y-09 · Skip Links → fe-10
- A11Y-10 · Reduced Motion → fe-21
- A11Y-11 · Live Regions → fe-10
- A11Y-12 · Accessible Modals → fe-10
- A11Y-13 · Testing with axe → fe-13
- A11Y-14 · WCAG Levels → fe-10
- A11Y-15 · Internationalization → fe-11
- A11Y-16 · RTL Support → fe-11
- A11Y-17 · Date and Number Formats → fe-11
- A11Y-18 · Pluralization → fe-11
- A11Y-19 · Locale Routing → fe-19
- A11Y-20 · Translation Workflow → fe-11

### Ảnh 9 · Observability

- OBS-01 · Error Tracking → fe-12
- OBS-02 · Sentry → fe-12
- OBS-03 · Frontend Logging → fe-12
- OBS-04 · RUM Analytics → fe-12
- OBS-05 · Session Replay → fe-12
- OBS-06 · Performance Monitoring → fe-12
- OBS-07 · Product Analytics → fe-12
- OBS-08 · A/B Testing → fe-12
- OBS-09 · Unit Tests → fe-13
- OBS-10 · Component Tests → fe-13
- OBS-11 · E2E Tests → fe-13
- OBS-12 · Playwright → fe-13
- OBS-13 · Visual Regression → fe-13
- OBS-14 · Contract Tests → fe-13
- OBS-15 · CI Checks → fe-23
- OBS-16 · Canary Releases → fe-12
- OBS-17 · Rollbacks → fe-23
- OBS-18 · Source Maps → fe-12
- OBS-19 · Alerting → fe-12
- OBS-20 · Dashboards → fe-12
