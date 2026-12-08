# Phỏng vấn, đào tạo và kiểm tra lại A.6.3/A.6.8

Ca mô phỏng trên React dùng ba tài khoản thử. Nhân viên tự trả lời và xác nhận đã làm bài. Người phụ trách giao nội dung đào tạo, chuyên viên khác thẩm định và chọn nguồn viện dẫn. Gợi ý hỏi thêm dùng rubric nhận thức có sẵn và ghi rõ ý còn thiếu. Chỉ báo cáo kết quả của câu trả lời và hồ sơ này.

| Màn hình | Việc cần xem |
| --- | --- |
| Doanh nghiệp → Nhân viên thực hiện | Hồ sơ mở theo một mã yêu cầu. Xem câu phỏng vấn, câu trả lời, ý còn thiếu và gợi ý hỏi thêm. |
| Bài được giao | Hồ sơ ghi người giao bài. Nhân viên tự ghi nhận hoàn thành rồi nhận câu hỏi tương đương. Hệ thống chặn hoàn thành trước khi giao và giữ nguyên phiên bản hồ sơ. |
| Kết quả kiểm tra lại | So sánh ý nhận diện và thao tác an toàn A.6.3, ý báo cáo sự kiện A.6.8. Lần đầu vẫn xem lại được. |
| Thẩm định và xuất | Chuyên viên khác người giao chọn nguồn gốc đúng control, ghi lý do và tải biên nhận JSON. Bản xuất chứa cả hai câu hỏi và câu trả lời, mã nguồn, SHA-256, vai trò và lịch sử. |

Lượt Edge ngày 08/12/2026 kiểm hồ sơ `439af532-3f57-427c-8623-b13698dec56d`. Hoàn thành trước khi giao bị API từ chối với HTTP 409 và phiên bản hồ sơ giữ nguyên. Lần đầu có ý nhận diện, còn thiếu thao tác an toàn và báo cáo. Kiểm tra lại có đủ cả ba ý. Chuyên viên thẩm định, tải nguồn đã nộp và xuất JSON. Bản xuất khớp PostgreSQL và SHA-256 của nguồn gốc. [Biên nhận tải qua React](defense/a63-a68-training-report.json) · [Nguồn tổng hợp](defense/a63-a68-training-source.txt)

## Kiểm tra cách diễn đạt tiếng Việt ngày 08/12

Chấm trên Edge qua thao tác **Nộp phản hồi**, dùng bộ câu và đáp án thiết kế đã khóa trong fixture; bản xuất ghi SHA-256 của từng bộ. Thứ tự ba kiểm tra là nhận diện, thao tác an toàn và báo cáo.

| Nhóm | Lượt đầu | Sau sửa |
| --- | --- | --- |
| Đủ ý | 2/2 | 2/2 |
| Thiếu một ý | 2/2 | 2/2 |
| Diễn đạt tương đương | 1/2 | 2/2 |
| Cặp cùng nghĩa cho cùng kết quả | 2/3 | 3/3 |
| Câu mới sau sửa | — | 3/3, gồm một cặp cùng nghĩa và một câu thiếu thao tác an toàn |

Lượt đầu bỏ sót “tôi tuyệt đối tránh nhấn vào đường dẫn”. Bản sửa nhận dạng cách nói này và kiểm thêm câu phủ định “tôi không tránh nhấn” để tránh đánh dấu nhầm. Playwright nộp cả chín câu qua React, đọc lại kết quả từ hồ sơ, và báo cáo luồng đào tạo chính khớp PostgreSQL. Hai lượt dùng dữ liệu tổng hợp và nhãn thiết kế. Đánh giá ngữ nghĩa dựa trên phiếu chuyên gia thuộc phần nghiệm thu còn mở của AC06. [Kết quả từng câu trước và sau](defense/training-ac06-vietnamese.json) · [Ví dụ câu thiếu thao tác an toàn trên máy lab](http://127.0.0.1:60770/#view=company&assessment=4b9c00f0-3c90-4c47-90af-ee18d0e08641&employeeRequest=e1170ff4-dc03-46f1-a0fc-8b74121c9221)

## Chạy lại trên bản clone

Từ gốc repo, cài theo [README](../README.md#cài-từ-bản-clone-mới) và bật Docker. Dùng một thư mục đầu ra mới.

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
