# Đối chiếu sai lệch Agent A.8 sau báo cáo 28/11

## Ba mốc đo

| Bộ dữ liệu | Kết quả đối chiếu | Phạm vi |
| --- | --- | --- |
| Raw v2 lịch sử | Qwen2.5:7b khớp 206/216 lượt, 108 ca duy nhất | Đáp án thiết kế trên bộ cũ. Hai lần lặp mỗi ca. Bốn lỗi engine nằm trong mẫu số. |
| Hồi quy A.8.8 trước đợt này | Luật và Qwen đều khớp 4/4 | Bốn ca đã biết, đáp án thiết kế. |
| Bộ ứng viên ABC mới | 4 ca, 8 lượt qua hai pipeline, 0 nhãn độc lập, 4 ca chờ chấm | Tệp cấu hình và log tổng hợp được soạn riêng. Hai pipeline đồng thuận 4/4. Độ đúng độc lập chưa có mẫu số. |

## Truy vết từng lượt cũ

Mỗi mã sau dấu `@` là vị trí lượt chạy trong báo cáo lịch sử. Hai lượt trên cùng hàng có cùng mã ca và hiện tượng. Mã nguồn, hash nguồn và báo cáo gốc, rubric, lỗi và lý do máy trả được lưu trong [dữ liệu truy vết](../../../work/a8-doi-chieu-guard-2811/historical-sources.json).

| Lượt | Tham chiếu | Lịch sử | Tái hiện trước sửa | Sau sửa |
| --- | --- | --- | --- | --- |
| A.8.1-mixed@2, @6 | Một phần | ValueError | Qwen trả đúng một phần cả hai lượt. Log lịch sử chỉ có loại lỗi, chưa xác định nguyên nhân. | Qwen trả đúng cả hai. |
| A.8.3-mixed@2, @6 | Một phần | ValueError | Qwen trả đúng một phần cả hai lượt. Chưa tái hiện lỗi engine. | Qwen trả đúng cả hai. |
| A.8.5-incomplete@4, @8 | Thiếu nguồn | Một phần | Thiếu bằng chứng legacy auth. Qwen đề xuất một phần cả lần đầu và lần sửa, cổng đầu ra từ chối. | Cổng nguồn trả thiếu bằng chứng trước khi gọi Qwen. |
| A.8.13-incomplete@4, @8 | Thiếu nguồn | Một phần | Thiếu bằng chứng restore. Qwen đề xuất một phần cả hai lần, cổng đầu ra từ chối. | Cổng nguồn trả thiếu bằng chứng trước khi gọi Qwen. |
| A.8.20-incomplete@4, @8 | Thiếu nguồn | Một phần | Thiếu bản rà firewall. Qwen đã trả thiếu bằng chứng ở cả hai lượt tái hiện. | Cổng nguồn trả thiếu bằng chứng trước khi gọi Qwen. |

Lượt tái hiện dùng đúng bằng chứng và rubric trong dữ liệu lịch sử với phần mềm và model cục bộ hiện hành. Bốn lượt hoàn tất với lỗi `UnsupportedConclusion` đều tính vào mẫu số. Có tám đề xuất “một phần” bị chặn qua hai lần thử của bốn lượt, và không có đề xuất “đạt” bị chặn trong nhóm này. Kết quả trước thay đổi là **6/10**, hoặc **6/6** nếu chỉ tính lượt trả kết luận hợp lệ. Sau thay đổi, pipeline Qwen trả đúng **10/10**, gồm **4 lượt gọi mô hình đúng** và **6 lượt cổng nguồn xử lý**. Luật khớp 10/10. Chỉ số lần đầu và sau sửa trong các file kết quả giữ riêng; cổng nguồn được phân loại bằng `execution_source`. Đây là 10 lượt thuộc 5 ca cũ, chưa chạy lại toàn bộ 216 lượt. [Tái hiện trước sửa](../../../work/a8-doi-chieu-moi-2811/historical-llm.json) · [Sau sửa](../../../work/a8-doi-chieu-guard-2811/historical-llm.json).

## Bộ chấm ứng viên

Giao người chấm tệp [candidate-blind.json](../../../work/a8-doi-chieu-guard-2811/candidate-blind.json). Tệp có mã ca, tiêu chí, các tệp nguồn và hash, cùng ô ghi kết luận, viện dẫn, lý do và độ chắc chắn. Giữ kết quả máy và manifest điều phối riêng, khóa nhãn người chấm kèm hash gói trước khi đối chiếu. Cả bốn ca chưa có nhãn đủ điều kiện. Ca thiếu nguồn và ca mâu thuẫn đều dừng ở thiếu bằng chứng; ca mâu thuẫn ghi tên tập nguồn có hash không khớp. Ca có quan sát cho tiêu chí đạt và không đạt, đủ facts, vẫn có thể kết luận một phần.

Gói bốn ca là tệp độc lập để gửi chấm. Luồng ứng dụng hiện có được kiểm tra riêng với gói live A.8 và tài khoản thử; gói bốn ca chưa được nhập thành lượt trên giao diện. Chưa chạy mô hình mạnh hơn và chưa thiết lập so sánh chuyên gia. [Kết quả luật](../../../work/a8-doi-chieu-guard-2811/candidate-rules.json) · [Kết quả pipeline Qwen](../../../work/a8-doi-chieu-guard-2811/candidate-llm.json).

```powershell
.venv\Scripts\python.exe run_a8_followup.py prepare work/a8-doi-chieu-moi
$env:OLLAMA_MODEL='qwen2.5:7b'
.venv\Scripts\python.exe run_a8_followup.py evaluate work/a8-doi-chieu-moi
```

Giữ tệp seal cũ để chạy lại cùng đầu vào. Chép các gói nguồn và khóa lịch sử đã niêm vào thư mục mới trước khi chạy lại, vì kết quả được xuất theo chế độ tạo tệp mới.

## Hồi quy giao diện

Trong ca A.8.8 đo được 1.1.0, nhân viên hoàn tất checklist trước khi gắn nguồn. Thẻ Agent vẫn yêu cầu nguồn đo, nút gửi xác minh bị khóa và gọi thử API trả 409. Sau khi gắn nguồn đúng, Agent đề nghị chuyển chuyên viên xác minh. Tài khoản người chấm thử mở được gói live với tiêu chí và nguồn, trong khi kết quả máy và facts chuẩn hóa còn ẩn. [Biên nhận Edge](../../../work/a88-thieu-nguon-va-xac-minh-final.json).

Trong ca no-op, hệ thống đã nhận nguồn đo hợp lệ nhưng phiên bản vẫn là 1.0.0. Agent giữ việc mở và API chặn gửi xác minh. [Biên nhận Edge ca đối chứng](../../../work/a88-thieu-nguon-va-giu-mo-final.json).

503 test Python đạt. Thay đổi tập trung ở bộ thu raw, cổng bằng chứng của A.8, script đóng gói và đối chiếu, cùng kiểm thử quyền xem gói chấm và nguồn đo sau.
