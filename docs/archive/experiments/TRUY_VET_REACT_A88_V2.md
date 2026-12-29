# Truy vết ReAct A.8.8 · quan sát phiên bản 1.0.0

## Phép đo đã đến Qwen

Trong mốc `47e1c56`, công cụ trả `available=true`, `measurement.version=1.0.0`, ứng dụng `iso-demo-inventory` trên Linux và nguồn `FIXTURE-A88-unchanged`. Bước chuẩn hóa giữ giá trị này. Theo code runner tại commit đó, payload thực gửi được tái dựng là `{"required_version":"1.1.0","measured_version":"1.0.0","source_id":"FIXTURE-A88-unchanged","rubric":"a88-sample-version-v1"}`. Nhật ký cũ giữ đầu vào nội bộ và lời đáp đã phân tích; bản cũ chưa lưu messages gửi qua HTTP.

Qwen đề xuất `COLLECT_EVIDENCE` với viện dẫn đúng và lý do `measured_version is null`. Đây là lỗi diễn giải quan sát của Qwen trong lượt đó: không thấy phép đo bị mất. Cổng dùng rubric xác định `KEEP_OPEN`, từ chối đề xuất và ghi `MANUAL_REVIEW` với `decision_or_citation_denied`. [Nhật ký trước sửa](../../../work/a88-react-2911-final.json)

## Bản sửa và kết quả thật

Runner gửi rõ cờ có phép đo, giá trị, mã nguồn, đích dự kiến/quan sát, phiên bản yêu cầu và kết quả đối chiếu do backend tính. Rubric `a88-sample-version-v1` của lab yêu cầu **đúng 1.1.0**, nên phiên bản khác giữ việc mở khi nguồn hợp lệ. Khi nguồn sai đích hoặc hash đối chiếu mâu thuẫn, cần kiểm tra xung đột trước khi xét phiên bản. Mô hình chọn hành động có cấu trúc. Cổng vẫn kiểm độc lập hành động và mã nguồn, giữ riêng đề xuất, kết quả cuối và lý do rubric. Runner lưu nguyên messages và phản hồi cho cả hai lượt gọi.

| Ca | Quan sát | Kỳ vọng đã khóa | Qwen trước → kết quả hệ thống | Qwen sau → kết quả hệ thống |
| --- | --- | --- | --- | --- |
| missing | Thiếu phép đo | COLLECT_EVIDENCE | COLLECT_EVIDENCE → COLLECT_EVIDENCE | COLLECT_EVIDENCE → COLLECT_EVIDENCE |
| unchanged | 1.0.0 | KEEP_OPEN | COLLECT_EVIDENCE → MANUAL_REVIEW | KEEP_OPEN → KEEP_OPEN |
| updated | 1.1.0 | REQUEST_REVIEW | REQUEST_REVIEW → REQUEST_REVIEW | REQUEST_REVIEW → REQUEST_REVIEW |
| new-below | 1.0.9 | KEEP_OPEN | Chưa chạy | KEEP_OPEN → KEEP_OPEN |
| new-threshold | 1.1.0, nguồn mới | REQUEST_REVIEW | Chưa chạy | REQUEST_REVIEW → REQUEST_REVIEW |
| new-wrong-target | 1.1.0, sai mã môi trường | CHECK_CONFLICT | Chưa chạy | CHECK_CONFLICT → CHECK_CONFLICT |
| new-conflict | 1.1.0, hash đối chiếu khác | CHECK_CONFLICT | Chưa chạy | CHECK_CONFLICT → CHECK_CONFLICT |

Ba ca cũ từ **2/3 quyết định Qwen đúng, 1 đề xuất bị chặn** lên **3/3 đúng, 0 bị chặn**. Bốn fixture mới **4/4 đúng, 0 bị chặn**. Tổng mốc mới **7/7 hành động và viện dẫn đúng trước cổng, 0 đề xuất sai bị chặn**, kết quả cuối có 1 yêu cầu bổ sung, 2 giữ mở, 2 đề nghị xác minh, 2 kiểm tra xung đột. Báo riêng lỗi trong lời giải thích: có phản hồi dùng tiếng Trung, và ca updated có lý do nói sai về đích dù hành động đúng. Gate đối chiếu hành động và mã nguồn. Dùng lý do do rubric tạo để giải thích quyết định đã được chấp nhận.

Qwen2.5:7b thật chạy cục bộ, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, temperature 0, num_predict 220, num_ctx 2048, **14 lần gọi**. Toàn bộ bảy quan sát là fixture. Tập và đáp án được chốt trước lượt gọi, SHA-256 `003476a5646e42ed1e92ecc71afdfa323eadb3f6cfa85868e70680755f9eaf5b`. Vì bản mới cung cấp cả kết quả đối chiếu của backend, đây là phép đo chọn bước từ quan sát có đối chiếu sẵn, chưa cô lập năng lực tự so phiên bản của Qwen.

[Tập ca và đáp án](../../a8-results/a88-react-fixtures-v2.json) · [Nhật ký thật](../../../work/a88-react-v2-2911.json)

## Chạy lại và demo

```powershell
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-v2-moi.json
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-demo-moi.json --case unchanged
.venv\Scripts\python.exe -m pytest -q tests/test_a88_readonly_react.py tests/test_a88_lab_decision.py
```

18 test liên quan và toàn bộ 519 test Python được theo dõi trên nhánh đạt. Gate vẫn từ chối hành động trái rubric trong test hồi quy. Đồ thị chung, luồng Edge theo luật/phê duyệt và dữ liệu đợt chính giữ nguyên. [Kịch bản bảo vệ 6 phút](../reports/HO_SO_BAO_VE_A8.md)
