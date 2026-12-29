# Nghiệm thu ReAct chỉ đọc A.8.8 trên Linux lab

Mốc đối chiếu `ae5041e`. Ba ca fixture cũ ở mốc trước sửa đạt 2/3 hành động và viện dẫn, sau chuẩn hóa đạt 3/3. Bốn fixture mới ở mốc đó đạt 4/4. Các mẫu số này giữ riêng với lần chạy phép đo mới. [Hồ sơ v2](../experiments/TRUY_VET_REACT_A88_V2.md)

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

[Nhật ký phép đo Linux mới](../../../work/a88-react-v3-live-2911.json) · [Nhật ký Qwen trên bảy fixture](../../../work/a88-react-v3-fixtures-2911.json) · [Biên nhận Edge 1.1.0 đã lưu](../../../work/a88-thieu-nguon-va-xac-minh-final.json)

### Phép đo mới 1.1.0 qua CLI · đã kiểm chứng

Đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d` đã có phê duyệt thực từ chuyên viên. Khi kiểm tra lần đầu, hồ sơ vẫn ở `NOT_STARTED` và chưa có biên nhận, nên đã chạy công cụ cập nhật đã duyệt một lần qua API lab. Biên nhận `VERIFIED_MET` lưu **1.0.0 → 1.1.0** trên cùng đích `781f9732-aab8-46ec-9399-d2f51d201d9e:linux_lab`, cùng ứng dụng `iso-demo-inventory`, lúc 10:24:05 ngày 29/11/2026 (+07). Hash trước khớp nguồn đầu đã khóa. Hash sau là `c2939c9e434fa154afdd3c7a492dd70bf6b5c539eb3c07f13b67e192b46a3ad2`.

CLI đọc biên nhận này và gọi Qwen2.5:7b hai lần. Qwen viện dẫn đúng **`LIVE-A88-fa662b3148dbe656`**, đề xuất **`REQUEST_REVIEW`** và cổng chấp nhận. Lời giải thích tiếng Việt nêu phiên bản 1.1.0, nguồn, đích và rubric yêu cầu đúng 1.1.0. Trạng thái này đề nghị chuyên viên xác minh tiêu chí phiên bản ứng dụng mẫu. [Biên nhận trước–sau](../../../work/a88-approved-receipt-2911.json) · [Nhật ký CLI đọc nguồn sau](../../../work/a88-approved-after-2911.json)

### Bàn giao xác minh nghiệp vụ

[Hai yêu cầu bổ sung và đường dẫn nộp lại](../development/A88_REWORK_YEU_CAU_NGUON.md)

**Kết quả cập nhật lúc 18:30:08 ngày 29/11/2026 (UTC+7).** Lê Đoàn Văn Tú (vai trò `verifier`, ID `c9ccb219-e097-49e7-b746-0ad63a8c0e36`) ghi **Cải thiện một phần** (`partial`). Tú khác người thực hiện Trần Văn Toàn và viện dẫn `WEB-2c408716b50408e37e611a04b666634a`. Biên bản xác nhận mẫu `iso-demo-inventory` từ **1.0.0 lên 1.1.0 trên cùng đích Linux**. Lịch sử chuyển `AWAITING_VERIFICATION → REWORK`. Người thực hiện phối hợp với IT/ATTT bổ sung báo cáo quét lỗ hổng định kỳ và hồ sơ bản vá hệ điều hành; chuyên viên kiểm lại sau khi có nguồn. Kết quả xác minh này áp dụng cho phiên bản ứng dụng mẫu; chưa có thẩm định toàn control.

[PDF sau xác minh](../../../work/a88-bao-cao-sau-xac-minh-2911.pdf) · [Excel sau xác minh](../../../work/a88-bao-cao-sau-xac-minh-2911.xlsx). Hai bản xuất ghi mã phát hiện, đích Linux, phiên bản trước–sau, nguồn, ID người xác minh và nội dung xác minh.

#### Mốc gửi và cấp quyền trước khi xác minh

Hồ sơ chuyển từ `IN_PROGRESS` sang `AWAITING_VERIFICATION` lúc **18:08:59 ngày 29/11/2026 (UTC+7)**. [Báo cáo lịch sử lúc chờ xác minh](../../../work/a88-bao-cao-cho-chuyen-vien.json)

1. **Quản trị cấp quyền cho người khác Trần Văn Toàn:** vào **Doanh nghiệp → Khách hàng tư vấn · doanh nghiệp và các đợt riêng → Cấp thành viên đúng đợt** của **ABC Linux Lab - ReAct A88 acceptance 2911**. Chọn đợt mã `781f9732-aab8-46ec-9399-d2f51d201d9e`, điền tên tài khoản và tên hiển thị, chọn vai trò **Xác minh**, bấm **Cấp quyền thành viên**. Tài khoản đã có giữ mật khẩu hiện tại.
2. **Người xác minh:** mở [đúng phát hiện A.8.8 ở cổng lab](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e). Trong **Tư vấn & khắc phục**, bấm **Mở tiêu chí và bằng chứng để thẩm định**, đọc nguồn WEB đã gắn và biên nhận cùng đích. Quay lại đầu việc và ghi kết quả theo bằng chứng. Nếu kết quả chỉ xác nhận ứng dụng mẫu đã lên 1.1.0, dùng **Cải thiện một phần** và ghi rõ phạm vi còn chờ. Nút **Xác minh đạt** của phát hiện này yêu cầu thẩm định hiện hành cho toàn control. Xuất báo cáo mới sau khi có kết luận thật.

#### Kiểm tra và chuẩn bị trước khi duyệt

Rà chỉ đọc đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976` ở mốc `5c50746`. Có một phát hiện A.8.8, không có đầu việc trong phát hiện và có 0 nguồn A.8.8 thuộc loại `SERVER_SOFTWARE_LAB` trong đợt. Ảnh `iso-a8-live-lab:v2` có sẵn. Chưa có lượt cập nhật mới đủ căn cứ phê duyệt hoặc biên nhận sau cập nhật để chạy CLI. Phép đo 1.0.0 trực tiếp ở trên, bảy ca fixture và biên nhận 1.1.0 trên Edge vẫn được báo riêng.

Đã thu nguồn Linux 1.0.0 và tạo nháp qua API ở một đợt lab riêng. [Mở đúng phát hiện trên giao diện lab](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e) · [Biên nhận tạo nháp](../../../work/a88-draft-awaiting-approval-2911.json)

Trong **Tư vấn & khắc phục**, tìm phát hiện `5b87815a-fe78-40bd-9a95-cbdc395f302e`, đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d`. Chuyên viên chọn người thực hiện, hạn và ghi chú, rồi bấm **Duyệt và giao thực hiện**. Sau khi duyệt, bấm **Chạy cập nhật ứng dụng mẫu**, rồi **Tải biên nhận cập nhật JSON** và **Lưu biên nhận cập nhật vào nguồn A.8.8**. Hai phép đo phải nằm trong cùng cặp `before`/`after` của biên nhận, cùng binding đã duyệt. Lệnh `--linux-baseline` tạo container mới ở 1.0.0 mỗi lần.

Sau khi có biên nhận, chạy trong vòng 5 phút kể từ phép đo sau để cổng kiểm tra độ mới. CLI lấy biên nhận đã lưu qua API cục bộ, kiểm lịch sử phê duyệt và đích trước khi gọi Qwen. Kiểm tra ngay trên đầu việc hiện tại đã xác nhận CLI từ chối vì chưa có phê duyệt/biên nhận. 22 test liên quan đạt, gồm ca mẫu nhận đúng biên nhận và ca từ chối thiếu phê duyệt.

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-approved-after-2911.json --approved-after work/a88-draft-awaiting-approval-2911.json
```

## Chất lượng lý do

Nhật ký bảy ca v2 có sáu lý do bằng tiếng Trung. Lý do ở ca `updated` nói sai rằng đích không khớp, còn `new-below` nói thiếu phiên bản yêu cầu dù payload nêu 1.1.0. Các lỗi lý do được ghi riêng với hành động và viện dẫn. Ở lần chạy mới model vẫn có lý do tiếng Trung.

Màn CLI dùng `display_explanation` từ dữ liệu cấu trúc và lý do của cổng rubric. Phần này hiển thị có hay thiếu phiên bản, giá trị đo, nguồn, đích thực và đích yêu cầu. Nguồn sai đích hoặc quá 5 phút chuyển sang kiểm tra xung đột. Nếu Qwen đề xuất trái yêu cầu hoặc viện dẫn sai, hệ thống chuyển rà thủ công và nêu kết luận rubric cần có. Messages và phản hồi Qwen nguyên văn vẫn ở nhật ký. Không dùng phần lý do tự do của model để hiển thị kết luận kỹ thuật. [Mốc có đề xuất thật bị chặn](../../../work/a88-react-2911-final.json)

## Chạy lại và demo

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-linux-moi.json --linux-baseline
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-fixtures-moi.json
.venv\Scripts\python.exe -m pytest -q tests/test_a88_readonly_react.py tests/test_a88_lab_decision.py
```

Cần Docker có ảnh `iso-a8-live-lab:v2` và Ollama cục bộ có `qwen2.5:7b`. Nếu không có, mở hai nhật ký đã lưu và nêu đúng mốc. [Kịch bản Edge + CLI 6 phút](../reports/HO_SO_BAO_VE_A8.md)
