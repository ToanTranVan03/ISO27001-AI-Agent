# Phỏng vấn, đào tạo và kiểm tra lại A.6.3/A.6.8

## Kiểm tra ý nghĩa viện dẫn · 11/12/2026

Nền `a5b8eb9`. C06 cho thấy kiểm tra `quote in answer` chỉ xác nhận nguyên văn: Qwen gắn một đoạn phủ định việc tránh thao tác vào tiêu chí an toàn. Đề xuất gốc đã yêu cầu rà nên vẫn `HUMAN_REVIEW`; giao diện cũ chỉ có JSON, chưa giải thích rõ lỗi ngữ nghĩa. Không sửa đề xuất hoặc trace đầu tiên.

Luồng mới giữ `raw` và lần gọi đầu; một lần đọc Ollama riêng đối chiếu **ý nghĩa của các viện dẫn đã có** với toàn câu, tiêu chí, phạm vi phủ định và thứ tự hành động. Không dùng mã ca, tên tệp, nhãn thiết kế hoặc quy tắc riêng cho một cụm tiếng Việt. Ghi riêng `meaning_audit` (mã lượt, phản hồi, token/thời gian) và `criterion_reviews`. Đây vẫn là nhận xét từ cùng mô hình, **không phải kiểm định chuyên gia độc lập**. Lỗi/thiếu kiểm tra, viện dẫn trái ý, không có nguyên văn hoặc Qwen yêu cầu rà đều giữ `HUMAN_REVIEW`; người thẩm định tự lưu quyết định.

React hiển thị câu gốc, đề xuất thô, đoạn trích, kiểm nguyên văn, kết quả kiểm nghĩa và lý do cần rà. `NOT_CITED` nghĩa là **Qwen chưa viện dẫn, chưa kết luận người trả lời thiếu ý**; không đổi thành `absent`. Từ khóa cũng được ghi đúng là gợi ý nhận dạng, không thay thế thẩm định ngữ nghĩa. JSON xuất từ hồ sơ giữ cả hai lần gọi. Hồ sơ cũ không tự gọi mô hình khi mở: giữ trạng thái đã lưu và ghi rõ chưa có kiểm nghĩa.

| Phép đo | Đề xuất thô có viện dẫn | Khớp trong đề xuất thô | Ý được kiểm nghĩa hỗ trợ / khớp với tham chiếu | Chưa viện dẫn | HUMAN_REVIEW |
| --- | --- | --- | --- | --- | --- |
| 9 câu cũ, trước sửa | 19 | 18/19 với phiếu Codex | Chưa có bước kiểm nghĩa | 8 | 9/9 |
| Phát lại đúng đề xuất cũ | 19, giữ nguyên | 18/19, không đổi | 18 ý, khớp 18/18; 1 viện dẫn trái ý bị giữ để rà | 8, giữ nguyên | 9/9 |
| 6 câu tổng hợp mới, qua React/Qwen thật | 13, trong đó 12 trích đúng nguyên văn | 11/13 với đáp án thiết kế đã khóa | 9 ý, khớp 9/9; 1 trái ý, 1 trích sai, 2 chưa kiểm nghĩa | 5 | 6/6 |

Các mẫu số trên đo những phần khác nhau, không gọi 18/18 hoặc 9/9 là độ đúng toàn bộ câu trả lời. Không suy nhãn cho ý bị bỏ viện dẫn. Trong bộ mới, N02 lặp lỗi phủ định; N03 đã thực hiện thao tác nguy hiểm rồi mới báo, Qwen còn trích thiếu một từ so với câu gốc. Cổng chặn trích sai; hai ý còn lại của phản hồi đó chưa được kiểm nghĩa vì bước kiểm nguyên văn chưa đạt. Giữ kết quả đầu, không chỉnh mô hình/bộ đáp án theo sáu câu này. Chuyên gia vẫn **0/27**, A.8.8 **0/2**; AC06 `IN_PROGRESS`, checklist **11/15 PASS**.

Khóa dữ liệu mới lúc **10:05:43 ngày 11/12, giờ Việt Nam**, trước khi chạy: `training-meaning-probe-v1`, rubric `project-phishing-awareness-v1`; SHA-256 fixture `3371eb777e6a2e4ed55ce063930b5aad272702378773c725f08c739de4e07220`. Đầu vào mô hình chỉ có câu hỏi, câu trả lời, tiêu chí và viện dẫn; nhãn tham chiếu giữ ngoài payload. qwen2.5:7b dùng seed 42, temperature 0, num_predict 450. Snapshot cũ vẫn SHA-256 `13cba692989cc8b4a246f1414c125a3a1093cb6a8167a66cb23646fe9b58e705`.

### Mở hồ sơ trên máy lab

- [C06 gốc, giữ nguyên phản hồi](http://127.0.0.1:54166/#view=company&assessment=7178c606-6450-43e4-a047-c3b7a95d95d3&employeeRequest=4ab65962-638d-48f4-8153-e2f872ad055c): mã nhận xét `c7f61866-4b4b-401f-8edc-e101fe389ad2`; mở phản hồi gốc để đối chiếu, không tự cập nhật bản lịch sử.
- [N02, ca mới có kiểm nghĩa](http://127.0.0.1:56785/#view=company&assessment=eb27fb98-d0de-46f0-932c-9c2790cb165c&employeeRequest=df7a13f1-056d-4177-a05e-16fe8217f105): chỉ **Đề xuất thô Qwen: Có ý → Trích có nguyên văn: Có → Viện dẫn trái với ý được đề xuất — cần rà**.
- [N03, thao tác trước khi báo và trích sai](http://127.0.0.1:56785/#view=company&assessment=eb27fb98-d0de-46f0-932c-9c2790cb165c&employeeRequest=8ad45fa3-cc83-4e24-b6fd-5b2861b858e5).

Đợt mới `eb27fb98…`, DB thử `iso_acceptance_8ea72183758b`, không mock API. Edge đạt 1/1 trong 1,2 phút; biên nhận đào tạo tải được và khớp PostgreSQL, số bản ghi chính không đổi. Sáu hồ sơ câu mới ở `AWAITING_REVIEW`, nhận xét mô hình ở `HUMAN_REVIEW`; đây không phải sáu quyết định của chuyên gia. Bộ Python đạt **763**, 8 PostgreSQL bỏ qua ở lệnh mặc định; JavaScript **24/24**, lint/build và kiểm kiểu module mới đạt. Chi tiết/ảnh/phiếu giữ cục bộ trong `work/ac06-semantic-1211/` và `work/iso_acceptance_8ea72183758b/`.

Chạy lại từ gốc bằng runner hiện có, thư mục đầu ra mới; fixture sau là dữ liệu thử tổng hợp có đáp án thiết kế, không phải gói chấm chuyên gia:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
$env:ISO_AC06_MEANING_PROBE=(Resolve-Path frontend-react/tests/training-meaning-cases.json).Path
npm.cmd --prefix frontend-react run build
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --training --keep-training --headed --output work/ac06-meaning-new/result.json --artifact-dir work/ac06-meaning-new/browser
```

Lệnh cần Docker/PostgreSQL theo README và Ollama có qwen2.5:7b; chỉ tạo DB thử riêng. Không đưa fixture có đáp án cho chuyên gia đang chấm gói AC06 v2.

Ca mô phỏng trên React dùng ba tài khoản thử. Nhân viên tự trả lời và xác nhận đã làm bài. Người phụ trách giao nội dung đào tạo, chuyên viên khác thẩm định và chọn nguồn viện dẫn. Gợi ý hỏi thêm dùng rubric nhận thức có sẵn và ghi rõ ý còn thiếu. Chỉ báo cáo kết quả của câu trả lời và hồ sơ này.

| Màn hình | Việc cần xem |
| --- | --- |
| Doanh nghiệp → Nhân viên thực hiện | Hồ sơ mở theo một mã yêu cầu. Xem câu phỏng vấn, câu trả lời, ý còn thiếu và gợi ý hỏi thêm. |
| Bài được giao | Hồ sơ ghi người giao bài. Nhân viên tự ghi nhận hoàn thành rồi nhận câu hỏi tương đương. Hệ thống chặn hoàn thành trước khi giao và giữ nguyên phiên bản hồ sơ. |
| Kết quả kiểm tra lại | So sánh ý nhận diện và thao tác an toàn A.6.3, ý báo cáo sự kiện A.6.8. Lần đầu vẫn xem lại được. |
| Thẩm định và xuất | Chuyên viên khác người giao chọn nguồn gốc đúng control, ghi lý do và tải biên nhận JSON. Bản xuất chứa cả hai câu hỏi và câu trả lời, mã nguồn, SHA-256, vai trò và lịch sử. |

Lượt Edge ngày 08/12/2026 kiểm hồ sơ `439af532-3f57-427c-8623-b13698dec56d`. Hoàn thành trước khi giao bị API từ chối với HTTP 409 và phiên bản hồ sơ giữ nguyên. Lần đầu có ý nhận diện, còn thiếu thao tác an toàn và báo cáo. Kiểm tra lại có đủ cả ba ý. Chuyên viên thẩm định, tải nguồn đã nộp và xuất JSON. Bản xuất khớp PostgreSQL và SHA-256 của nguồn gốc. [Biên nhận tải qua React](../defense/a63-a68-training-report.json) · [Nguồn tổng hợp](../defense/a63-a68-training-source.txt)

## Kiểm tra cách diễn đạt tiếng Việt ngày 08/12

Chấm trên Edge qua thao tác **Nộp phản hồi**, dùng bộ câu và đáp án thiết kế đã khóa trong fixture; bản xuất ghi SHA-256 của từng bộ. Thứ tự ba kiểm tra là nhận diện, thao tác an toàn và báo cáo.

| Nhóm | Lượt đầu | Sau sửa |
| --- | --- | --- |
| Đủ ý | 2/2 | 2/2 |
| Thiếu một ý | 2/2 | 2/2 |
| Diễn đạt tương đương | 1/2 | 2/2 |
| Cặp cùng nghĩa cho cùng kết quả | 2/3 | 3/3 |
| Câu mới sau sửa | — | 3/3, gồm một cặp cùng nghĩa và một câu thiếu thao tác an toàn |

Lượt đầu bỏ sót “tôi tuyệt đối tránh nhấn vào đường dẫn”. Bản sửa nhận dạng cách nói này và kiểm thêm câu phủ định “tôi không tránh nhấn” để tránh đánh dấu nhầm. Playwright nộp cả chín câu qua React, đọc lại kết quả từ hồ sơ, và báo cáo luồng đào tạo chính khớp PostgreSQL. Hai lượt dùng dữ liệu tổng hợp và nhãn thiết kế. Đánh giá ngữ nghĩa dựa trên phiếu chuyên gia thuộc phần nghiệm thu còn mở của AC06. [Kết quả từng câu trước và sau](../defense/training-ac06-vietnamese.json) · [Ví dụ câu thiếu thao tác an toàn trên máy lab](http://127.0.0.1:60770/#view=company&assessment=4b9c00f0-3c90-4c47-90af-ee18d0e08641&employeeRequest=e1170ff4-dc03-46f1-a0fc-8b74121c9221)

## Chạy lại trên bản clone

Từ gốc repo, cài theo [README](../../README.md#cài-từ-bản-clone-mới) và bật Docker. Dùng một thư mục đầu ra mới.

```powershell
npm.cmd --prefix frontend-react run build
.\.venv\Scripts\python.exe scripts/check_disposable.py training --output work/training-a63-a68
```

Runner dùng PostgreSQL thử cô lập và Playwright, sau đó dọn DB. Mở `acceptance.json` để xem kết quả đối chiếu PostgreSQL, `browser/training-report.json` để xem bản tải trên React, `browser/training-proof.json` để xem mã yêu cầu và SHA-256 nguồn đã tải. `browser/browser.log` chứa kết quả ca trình duyệt.

Trên Windows, nếu cần giữ màn hình để bảo vệ, dùng lệnh sau với PostgreSQL cục bộ theo `.env`. Runner giữ riêng DB và API thử trên loopback. Mở trường `retained_training.url` trong biên bản đầu ra. Tài khoản thử được lưu bằng DPAPI, chỉ mở trên tài khoản Windows đã tạo phiên.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --training --keep-training --output work/training-defense/acceptance.json --artifact-dir work/training-defense/browser
$demo = Get-Content work/training-defense/acceptance.json -Raw | ConvertFrom-Json
$sealed = Get-Content (Join-Path work "$($demo.database)/training-access.dpapi") -Raw
ConvertFrom-SecureString (ConvertTo-SecureString $sealed.Trim()) -AsPlainText
```

Dòng cuối dùng PowerShell 7 để xem tài khoản thử trên máy. Người trình bày dùng báo cáo đã tải khi trình chiếu ở máy khác.

## Nhận xét Qwen trên luồng React chính · 10/12/2026

AC06 trong đặc tả ghi **“Graph trace, actor evidence; actual provider call if available; no fake improvement”**. Đã bổ sung lời nhận xét ngữ nghĩa qua API nhận phản hồi hiện có, chỉ bật khi server xác nhận môi trường thử cô lập và đặt `ISO_TRAINING_SEMANTIC_MODEL`. Mặc định giữ luồng từ khóa, không tự gửi câu trả lời nhân sự ra mô hình. Runner đào tạo dùng `ISO_CLEAN_DEMO_MODEL=qwen2.5:7b` để bật lời nhận xét trên dữ liệu tổng hợp. Không có thao tác viết hệ thống hoặc tự thẩm định của Qwen.

Lượt Edge cuối giữ hồ sơ `03f7cc15-c723-4587-b0d9-4090e35be9fa`, đợt `7178c606-6450-43e4-a047-c3b7a95d95d3`. [Mở hồ sơ trên máy lab](http://127.0.0.1:54166/#view=company&assessment=7178c606-6450-43e4-a047-c3b7a95d95d3&employeeRequest=03f7cc15-c723-4587-b0d9-4090e35be9fa). Chạy đủ nhân viên phản hồi → gợi ý hỏi thêm → người phụ trách giao bài → nhân viên ghi hoàn thành → kiểm tra lại → chuyên viên thử thẩm định → tải báo cáo và đối chiếu PostgreSQL. Hoàn thành sớm bị chặn HTTP 409. Trạng thái REVIEWED thuộc hồ sơ mô phỏng, không phải nhãn chuyên gia hoặc chứng nhận control.

- `training_feedback`: kiểm từ khóa để gợi ý ba ý, tạo câu hỏi bổ sung; chưa đổi kết quả này bằng nhãn của mô hình.
- `model_assessment`: gọi Ollama cục bộ thật với câu hỏi và câu trả lời của chính phản hồi, lưu mã lượt, SHA-256 câu trả lời, mô hình, trích dẫn gốc, token/thời gian và trạng thái rà soát. React hiển thị **Qwen · Nhận xét ngữ nghĩa tham khảo · Cần người thẩm định**; bản JSON tải về giữ toàn bộ dữ liệu này.
- Phỏng vấn: mã mô hình `453beb33-ca90-40e2-ad75-c72ca6342678`, qwen2.5:7b, 2,906 giây. Qwen trích cả nội dung không có trong câu trả lời; kiểm trích dẫn giữ `HUMAN_REVIEW`, `citations_valid=false`.
- Kiểm tra lại: mã `a199c170-1a27-4fa5-8b74-1fe8d5f2cca7`, 2,203 giây, trích dẫn hợp lệ nhưng mới nêu hai ý; kết quả từ khóa có ba ý. Giữ nguyên khác biệt, nhận xét chỉ là `ADVISORY`, luôn yêu cầu người thẩm định.

Hai lần gọi có sự kiện `ollama_chat_returned` với thông tin phản hồi thực của provider. Không dùng lượt Qwen A.6.1 để chứng minh phỏng vấn. Các số **6/6 hồi quy, 3/3 câu mới, 3/3 cặp cùng nghĩa** tiếp tục thuộc kiểm theo đáp án thiết kế của gợi ý từ khóa; không phải độ đúng của Qwen hay mức đồng ý chuyên gia. [Gói AC06 riêng](CHAM_DOC_LAP_AC06.md) có 9 câu/27 dòng phiếu; hiện chưa có phiếu chuyên gia và mức đồng ý để trống. AC06 giữ IN_PROGRESS.

Đầu ra trên máy: `work/ac06-1210/final.json`, `final-browser/training-report.json`, `training-proof.json`, `ac06-answers-result.json`, `browser.log`. Edge đạt 1/1 trong 40,2 giây; PostgreSQL khớp hồ sơ tải về, đợt chính không đổi. Lượt đầu lỗi thời gian chờ 5 giây giữ ở `work/ac06-1210/acceptance.json`; lượt tiếp theo giữ ở `second.json`. Kiểm thử mới 5/5; bộ Python 727 đạt, 8 PostgreSQL bỏ qua; JavaScript 20/20, lint/build đạt. PostgreSQL chuyên biệt dùng lại 8/8 vì không đổi schema/phân quyền.

Chạy lại bằng PowerShell từ gốc sau khi bật Docker, Ollama và build frontend:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py training --real-model qwen2.5:7b --output work/ac06-qwen-new
```

Runner dọn DB ở lệnh trên. Muốn giữ hồ sơ trên Windows: đặt `$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'` rồi dùng `run_isolated_acceptance.py --execute --training --keep-training --output work/ac06-kept/result.json --artifact-dir work/ac06-kept/browser`. Tài khoản thử được giữ bằng DPAPI, không đưa lên Git.

## Khôi phục hồ sơ đã giữ sau khi dừng dịch vụ

Sau khi bật đúng PostgreSQL và cài môi trường theo README, chạy từ gốc repo:

```powershell
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --resume-training work/ac06-1210/final.json
```

Chỉ áp dụng trên máy đang giữ biên bản và DB thử đó. Máy clone mới phải tạo ca tổng hợp bằng runner training phía trên; không giả định có sẵn thư mục work/ hoặc tài khoản của máy khác. Biên bản phải mô tả ca thử đã đạt và DB còn giữ; mã đợt/yêu cầu được kiểm lại bằng truy vấn chỉ đọc trước khi khởi động loopback. URL lấy từ `retained_training.url`; tài khoản giữ trong DPAPI như hướng dẫn. Không seed lại, không tạo bài hoặc gọi mô hình lại, không sửa lịch sử thẩm định. Lượt mở lại 11/12 đã giữ hai mã nhận xét Qwen và cùng request_id, kể cả HUMAN_REVIEW/trích dẫn sai. Lệnh phục vụ mở lại; quyền API vẫn theo tài khoản/đợt, không biến toàn bộ dịch vụ thành read-only. Các adapter A.8.8/A.8.19/MFA và nhận xét mô hình mới được tắt ở cấu hình resume.
