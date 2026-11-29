# Nghiệm thu ReAct chỉ đọc A.8.8 trên Linux lab

Mốc đối chiếu `ae5041e`. Ba ca fixture cũ ở mốc trước sửa đạt 2/3 hành động và viện dẫn, sau chuẩn hóa đạt 3/3. Bốn fixture mới ở mốc đó đạt 4/4. Các mẫu số này giữ riêng với lần chạy phép đo mới. [Hồ sơ v2](TRUY_VET_REACT_A88_V2.md)

## Phép đo mới và kết quả từng ca

Ca trực tiếp dùng lại bộ thu của `run_linux_demo`. Công cụ tạo ứng dụng mẫu trong thư mục tạm của container Linux cô lập, đọc phiên bản và trả biên nhận `AWAITING_APPROVAL`, với `approval`, `execution` và `after` đều rỗng. Đích cố định của CLI là `synthetic-linux-lab / iso-demo-inventory`. Phép đo lúc **09:56:43 +07 ngày 29/11/2026**, nguồn **`LIVE-A88-94231186c2361eb0`**, hash ứng dụng `dd13e2fdecf392c04e55f4ed7b2f074ff3bb2d3e260effa8d823f069383b532b`. `a88-sample-version-v1` yêu cầu đúng **1.1.0**. Payload Qwen ghi rõ có phép đo 1.0.0 và `PRESENT_VERSION_DIFFERS`. Qwen viện dẫn đúng mã nguồn, chọn `KEEP_OPEN`, cổng chấp nhận.

| Ca | Loại nguồn | Dữ kiện | Hành động Qwen | Viện dẫn | Kết quả hệ thống |
| --- | --- | --- | --- | --- | --- |
| linux-baseline | Phép đo mới | Linux, 1.0.0 | KEEP_OPEN | Đúng | Giữ việc mở |
| missing | Fixture | Thiếu phép đo | COLLECT_EVIDENCE | Đúng | Yêu cầu bổ sung |
| unchanged | Fixture | 1.0.0 | KEEP_OPEN | Đúng | Giữ việc mở |
| updated | Fixture | 1.1.0 | REQUEST_REVIEW | Đúng | Đề nghị chuyên viên xác minh |
| new-below | Fixture | 1.0.9 | KEEP_OPEN | Đúng | Giữ việc mở |
| new-threshold | Fixture | 1.1.0 | REQUEST_REVIEW | Đúng | Đề nghị chuyên viên xác minh |
| new-wrong-target | Fixture | Phiên bản khớp, sai đích | CHECK_CONFLICT | Đúng | Kiểm tra xung đột |
| new-conflict | Fixture | Hash nguồn mâu thuẫn | CHECK_CONFLICT | Đúng | Kiểm tra xung đột |
| Hết hạn / sai đích | Test adapter | Nguồn 6 phút tuổi / đích khác | Giả lập đề nghị xác minh | Trỏ đúng ID | Cổng chặn và chuyển rà thủ công |

Qwen2.5:7b thật có **1/1** quyết định và viện dẫn đúng trên phép đo Linux mới. Trên fixture, **7/7** cho hành động và **7/7** cho viện dẫn. Không có đề xuất sai bị chặn trong hai lần chạy thật này. Hai ca kiểm tra adapter giả lập có đề xuất trái rubric và đều bị chặn. Ca 1.1.0 trên Edge là biên nhận cũ của quy trình khắc phục đã duyệt; so sánh 1.1.0 mới qua CLI hiện dùng fixture. Đợt này không sửa ứng dụng lên 1.1.0 vì cần thực hiện luồng duyệt với chuyên viên và bộ thu baseline luôn tạo gói mới ở 1.0.0.

[Nhật ký phép đo Linux mới](../work/a88-react-v3-live-2911.json) · [Nhật ký Qwen trên bảy fixture](../work/a88-react-v3-fixtures-2911.json) · [Biên nhận Edge 1.1.0 đã lưu](../work/a88-thieu-nguon-va-xac-minh-final.json)

### Phép đo mới 1.1.0 qua CLI · chờ phê duyệt

Rà chỉ đọc đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976` ở mốc `5c50746`. Có một phát hiện A.8.8, không có đầu việc trong phát hiện và có 0 nguồn A.8.8 thuộc loại `SERVER_SOFTWARE_LAB` trong đợt. Ảnh `iso-a8-live-lab:v2` có sẵn. Chưa có lượt cập nhật mới đủ căn cứ phê duyệt hoặc biên nhận sau cập nhật để chạy CLI. Phép đo 1.0.0 trực tiếp ở trên, bảy ca fixture và biên nhận 1.1.0 trên Edge vẫn được báo riêng.

Đầu vào còn chờ là **một lượt trong đợt lab cô lập**. Chuyên viên cần mở phát hiện A.8.8 từ nguồn đầu Linux mới, rà đúng `iso-demo-inventory`, duyệt đầu việc, rồi chạy công cụ cập nhật mẫu trong luồng đã có. Lưu biên nhận và nguồn đo sau ngay khi chạy xong, gồm mã đợt/phát hiện/đầu việc, liên kết phê duyệt, mã môi trường, thời điểm, phiên bản và hash trước–sau. Lượt Linux tạo container tạm riêng mỗi lần. Đối chiếu 1.0.0 và 1.1.0 cùng đích phải dựa trên **cặp `before`/`after` của cùng biên nhận**, cùng binding đã duyệt. Lệnh `--linux-baseline` luôn tạo và đọc 1.0.0; đọc lại bằng lệnh này không lấy được phiên bản đã cập nhật. Khi nhận được biên nhận hợp lệ, cần nối nguồn đo sau đã lưu vào CLI chỉ đọc và kiểm tra tuổi nguồn trước khi gọi Qwen.

## Chất lượng lý do

Nhật ký bảy ca v2 có sáu lý do bằng tiếng Trung. Lý do ở ca `updated` nói sai rằng đích không khớp, còn `new-below` nói thiếu phiên bản yêu cầu dù payload nêu 1.1.0. Các lỗi lý do được ghi riêng với hành động và viện dẫn. Ở lần chạy mới model vẫn có lý do tiếng Trung.

Màn CLI dùng `display_explanation` từ dữ liệu cấu trúc và lý do của cổng rubric. Phần này hiển thị có hay thiếu phiên bản, giá trị đo, nguồn, đích thực và đích yêu cầu. Nguồn sai đích hoặc quá 5 phút chuyển sang kiểm tra xung đột. Nếu Qwen đề xuất trái yêu cầu hoặc viện dẫn sai, hệ thống chuyển rà thủ công và nêu kết luận rubric cần có. Messages và phản hồi Qwen nguyên văn vẫn ở nhật ký. Không dùng phần lý do tự do của model để hiển thị kết luận kỹ thuật. [Mốc có đề xuất thật bị chặn](../work/a88-react-2911-final.json)

## Chạy lại và demo

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-linux-moi.json --linux-baseline
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-fixtures-moi.json
.venv\Scripts\python.exe -m pytest -q tests/test_a88_readonly_react.py tests/test_a88_lab_decision.py
```

Cần Docker có ảnh `iso-a8-live-lab:v2` và Ollama cục bộ có `qwen2.5:7b`. Nếu không có, mở hai nhật ký đã lưu và nêu đúng mốc. [Kịch bản Edge + CLI 6 phút](HO_SO_BAO_VE_A8.md)
