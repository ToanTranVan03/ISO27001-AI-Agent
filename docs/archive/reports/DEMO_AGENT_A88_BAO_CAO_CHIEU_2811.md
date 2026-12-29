# Demo quyết định của Agent A.8.8 sau góp ý chiều 28/11

Đơn vị demo ABC Lab giả lập dịch vụ phần mềm quy mô nhỏ. Phạm vi minh họa là một đích Linux Debian, ứng dụng `iso-demo-inventory`, chính sách lab yêu cầu phiên bản `1.1.0`. Chọn ứng dụng để có thể đo lại phiên bản, trạng thái chạy và hash trên một đích có kiểm soát. Rubric `a88-sample-version-v1` áp dụng cho tiêu chí đại diện của ca thử. Danh mục 56 control vẫn được quản lý.

| Mốc ghi âm | Đối chiếu và trạng thái |
| --- | --- |
| 01:11–01:59 | Cổng A.8 xác minh viện dẫn, giữ thiếu bằng chứng khi facts thiếu và từ chối kết luận trái rubric. Đã chạy đối chiếu hai engine trên cùng snapshot hồi quy. Đối chiếu chuyên gia độc lập còn chờ nhãn hợp lệ. |
| 02:00–03:08 | Bản chép nhắc đến chuyên gia hoặc mô hình mạnh hơn và các chỉ số. Tên một mô hình cụ thể chưa xác nhận. Báo cáo tách đáp án thiết kế khỏi kết quả chuyên gia. |
| 03:16–04:34 | Đồ thị tổng quát vẫn tuần tự PLAN → COLLECT → EVALUATE → VERIFY → REPORT. Với A.8.8, quyết định theo luật lab tạo nháp có căn cứ; công cụ vẫn qua duyệt; nguồn sau quyết định bước tiếp theo. |
| 04:40–05:50 | Tên lĩnh vực trong ghi âm chưa đủ rõ. Bối cảnh dịch vụ phần mềm quy mô nhỏ là giả định dùng để trình diễn, có khai phạm vi và chính sách trước khi chạy. |

## Kịch bản 7–10 phút

1. **Phút 0–1.** Doanh nghiệp và Tổng quan 56 control. Chuyên viên giới thiệu đích thử, chính sách phiên bản và phạm vi tiêu chí.
2. **Phút 1–3.** Trong Tư vấn & khắc phục, thu phiên bản Linux, chọn A.8.8 và nguồn đầu, rồi bấm **Agent đánh giá và tạo nháp từ nguồn Linux**. Chỉ mã nguồn, rubric, quan sát 1.0.0 và đề xuất đúng công cụ. Có thể nối bản thu A.8 nếu nguồn khớp hash và đích.
3. **Phút 3–5.** Chuyên viên rà bản nháp gốc, chỉnh kế hoạch nếu cần, duyệt rồi chạy công cụ. Chỉ người duyệt và biên nhận. Nhân viên gắn nguồn đo sau. Khi đo được 1.1.0, Agent đề nghị chuyển chuyên viên xác minh. Chuyên viên ghi giới hạn của tiêu chí đại diện.
4. **Phút 5–7.** Đối chiếu ca thử no-op riêng. Công cụ báo hoàn tất phần thực thi của fixture, phép đo vẫn là 1.0.0. Agent yêu cầu kiểm tra lại, giữ việc mở và chặn gửi xác minh. Chỉ hai UUID phát hiện riêng.
5. **Phút 7–9.** Quay lại Thực nghiệm A.8 theo mã phát hiện. Mở PDF và JSON rồi mở bảng kiểm chứng. Giải thích các chỉ số là mức khớp trên tập hồi quy. Nếu còn thời gian, chiếu tóm tắt MFA hoặc bàn giao.

Lượt nghiên cứu A.8 và bước nhập bản thu trong kịch bản tự động chạy qua API. Ca tạo nháp, duyệt, chạy công cụ, gắn nguồn và thử gửi xác minh chạy qua Edge. Nhánh đối chứng no-op dùng phép đo ứng dụng thật trong container nhưng cố ý không đổi gói; runner đánh dấu `SYNTHETIC_NOOP_TEST` và chỉ dùng database kiểm thử cô lập.

## Hai lượt Edge đã chạy đạt

| Nhánh | Mã phát hiện | Nguồn trước và sau | Kết quả |
| --- | --- | --- | --- |
| Khớp ngưỡng | `3f891376-639b-41f8-97d2-cacae2cee76b` | `WEB-b48a652c8d09ebcdcd95c391998ab194` → `WEB-4bdfc05ce0cb23c91087493146e930fb` | `1.0.0 → 1.1.0`. Agent chuyển xác minh, chuyên viên ghi cải thiện một phần. [PDF](../../../work/a88-agent-demo-2811/xac-minh.pdf) · [JSON](../../../work/a88-agent-demo-2811/xac-minh.json) · [biên nhận](../../../work/a88-agent-xac-minh-final.json) |
| Đo lại vẫn dưới ngưỡng | `2273b706-39cf-4638-97a2-71ba2d3acc86` | `WEB-27ac2495119bfc6cf937ef1897b9fbe2` → `WEB-9aa85cae0a678f3cbc361ec9e394d209` | `1.0.0 → 1.0.0`. Biên nhận fixture báo thực thi thành công, Agent giữ việc mở và nút gửi nhận HTTP 409. [PDF](../../../work/a88-agent-demo-2811/giu-mo.pdf) · [JSON](../../../work/a88-agent-demo-2811/giu-mo.json) · [biên nhận](../../../work/a88-agent-giu-mo-final.json) |

Hai lượt dùng PostgreSQL riêng, kiểm giữ dữ liệu sau restart rồi dọn database thử. UUID trong bảng truy được trong báo cáo của lần chạy. Mẫu không có nguồn hoặc trùng đối tượng nhưng lệch hash được kiểm ở bộ test quyết định; nhánh đính kèm nguồn đầu thay cho phép đo sau bị chặn qua API trong hai lượt.

```powershell
npm --prefix frontend-react run build
$env:ISO_TEST_LINUX_LAB='1'
.venv\Scripts\python.exe run_isolated_acceptance.py --execute --remediation --remediation-only --output work/a88-agent-moi.json
$env:ISO_TEST_A88_NOOP='1'
.venv\Scripts\python.exe run_isolated_acceptance.py --execute --remediation --remediation-only --output work/a88-agent-giu-mo-moi.json
Remove-Item Env:ISO_TEST_A88_NOOP
```

500 test Python đạt, lint và build đạt. Không có migration. Phần thay đổi nằm ở hàm quyết định A.8.8, API và trạng thái khắc phục, giao diện khắc phục, trình xuất báo cáo, runner lab và kiểm thử. Benchmark có script riêng.

## Bộ kiểm chứng

```powershell
.venv\Scripts\python.exe run_a8_decision_check.py freeze work/a88-kiem-chung-moi
$env:OLLAMA_MODEL='qwen2.5:7b'
.venv\Scripts\python.exe run_a8_decision_check.py evaluate work/a88-kiem-chung-moi
```

Bộ đã chạy gồm bốn ca A.8.8 đã biết: đáp ứng, chưa đáp ứng, thiếu và mâu thuẫn. Snapshot và đáp án thiết kế được khóa hash riêng trước khi chạy. Cả luật và Qwen2.5:7b khớp **4/4 lần đầu và 4/4 kết quả cuối**, không có lỗi engine hoặc đạt nhầm. Báo cáo xuất từng ca và trường lỗi/nhánh sửa. Các lượt lỗi có nhãn tính vào mẫu số. [Gói nguồn](../../../work/kiem-chung-a88-chieu-2811/sources.json), [kết quả luật](../../../work/kiem-chung-a88-chieu-2811/rules-result.json), [kết quả Qwen](../../../work/kiem-chung-a88-chieu-2811/llm-result.json).

Đối với mốc raw v2 cũ, Qwen khớp **206/216 lượt trên 108 ca duy nhất**. Hai lần lặp không phải ca độc lập. Bốn lỗi engine ở A.8.1 và A.8.3 (profile mixed); sáu lượt thiếu nguồn ở A.8.5, A.8.13 và A.8.20 bị kết luận một phần. Không suy diễn nguyên nhân kỹ thuật cụ thể từ trường `ValueError` lịch sử. [Dữ liệu gốc](../../a8-results/raw-v2-combined.json).

Khi có nguồn mới được công nhận, chốt gói trước khi chạy và giao theo luồng chấm mù trong Thực nghiệm A.8. Người chấm đọc đúng rubric và bộ nguồn, ghi nhãn và căn cứ trước khi xem kết quả Agent. So sánh theo hash của lượt, tách nhãn có trợ giúp và ghi số mẫu đủ điều kiện. Chỉ số đối chiếu chuyên gia đang để trống. Chưa chạy mô hình đối chiếu mạnh hơn.
