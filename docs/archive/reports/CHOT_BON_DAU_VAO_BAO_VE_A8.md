# Chốt bốn đầu vào nghiệm thu · 29/11/2026

Mốc triển khai `e240647` trên `ToanTuan7`. [Hồ sơ bảo vệ và demo 6 phút](HO_SO_BAO_VE_A8.md)

| Minh chứng trình bày | Kết quả |
| --- | --- |
| **A.8.8 · Agent quyết định sau phép đo** | Thiếu nguồn thì khóa gửi xác minh. Vẫn 1.0.0 thì giữ việc mở. Lên 1.1.0 thì đề nghị chuyên viên xác minh. Ba tình huống lấy từ biên nhận Edge của ứng dụng mẫu trong Linux lab. |
| **A.8.16 · Chặn kết luận trái rubric** | Hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng đề xuất Chưa đủ bằng chứng. Rubric yêu cầu ngưỡng 1–5 và log chuyển thành công. Kết quả tham chiếu là Không tuân thủ cho hai tiêu chí đã thử. Hệ thống chặn và lưu `RubricConclusionMismatch`, kết luận để trống. |
| **216 lượt lịch sử** | Mức khớp đáp án thiết kế **214/216 trên 108 ca**, trước đó **206/216**. 108 lượt qua cổng nguồn, 108 lượt qua Qwen với 110 lần gọi. Mốc cũ thiếu định danh bản model. [Bảng từng lượt](../../a8-results/replay-2811-before-after.csv) |

## 1. Chấm độc lập

**0/4 ca có nhãn hợp lệ, 4 ca chờ.** Chỉ số đối chiếu độc lập để trống. Luật và pipeline hiện tại đồng thuận **4/4**. Dùng lại biên nhận Edge/API đã lưu về xem nguồn, từ chối sai hash và khóa nhãn. Gửi riêng [ZIP chấm mù](../../../work/Goi-cham-mu-4-ca-A88-2811.zip) kèm tin nhắn bên dưới. Khi có phiếu, giữ tệp gốc, xác nhận người chấm và mức hỗ trợ, kiểm mã ca và hash nguồn/rubric, rồi đối chiếu với hai kết quả máy theo [quy trình nhận phiếu](HO_SO_BAO_VE_A8.md#khi-nhận-phiếu-chấm). Lưu bảng từng ca riêng, có viện dẫn và căn cứ bất đồng. Nếu chỉnh hệ thống sau khi xem phiếu, lưu mốc riêng và dùng ca mới để đo khả năng tổng quát hóa.

> Em gửi thầy/anh chị gói chấm độc lập 4 ca A.8.8. Nhờ thầy/anh chị mở trang HTML, đọc nguồn và rubric từng ca, rồi điền kết luận, tên nguồn viện dẫn và lý do vào CSV. Mong thầy/anh chị gửi lại cả bốn ca trước khi xem kết quả máy. Em cảm ơn ạ.

Rà lại ở mốc `72b73e4`: ZIP đọc được, phiếu đúng bốn mã ABC-C01–ABC-C04, hai tiêu chí mỗi ca, hash gói, hash nguồn và hash rubric khớp manifest. Chỉ thấy phiếu mẫu và bản Codex đã đánh dấu đối chiếu AI. Cả bốn ca chờ người có chuyên môn. Điều phối viên cần giữ bản nộp gốc và xác nhận người chấm, mức hỗ trợ và việc xem kết quả máy trước khi tính đối chiếu. [Phiếu điều phối chờ nhãn](../../../work/doi-chieu-a88-cho-phieu.csv) · [Đối chiếu Codex đã lưu](../verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md#đối-chiếu-ai-tham-khảo-trên-4-ca-a88)

## 2. Mô hình đối chiếu

Bản chép đoạn khoảng 02:00–03:08 nhắc đến đối chiếu với người có chuyên môn hoặc model lớn hơn, phần tên model chưa đủ rõ. Cần giảng viên/nhóm chốt model và chấp nhận sử dụng bốn nguồn lab cho model đó. Runner chỉ kết nối Ollama loopback, dùng model đã cài trên máy, kiểm hash bộ nguồn và hai kết quả gốc, ghi digest model, cấu hình, kết luận, viện dẫn, lần thử và lỗi vào tệp riêng. So sánh theo cùng pipeline và cổng kiểm tra. Báo số ca thực sự tới model để giải thích các ca do cổng xử lý. Đã kiểm thử đường chạy bằng model giả lập, **chưa có kết quả model đối chứng thật**.

```powershell
.venv\Scripts\python.exe run_a8_candidate_comparator.py work/a8-doi-chieu-guard-2811 work/a88-model-doi-chieu-moi.json --model "TEN-MODEL-DA-DUYET:TAG"
```

Rà lại bản chép khoảng 02:01–02:30. Đoạn này có nhắc 3B và 7B khi nói về so sánh, nhưng chưa xác định được tên/tag của model đối chứng cần chạy. Nhóm hoặc giảng viên cần xác nhận **tên/tag, quyền chạy cục bộ và quyền xử lý bốn nguồn lab**. Khi nhận, kiểm model đã có trong Ollama, đối chiếu digest và lưu JSON mới. So riêng kết quả với Qwen và luật. Cột nhãn chuyên gia chỉ bổ sung sau khi xác nhận phiếu.

## 3. Bản vá hệ điều hành hoặc thiết bị

**Đang chờ môi trường và đích được xác nhận.** Cần hỏi thầy tên thiết bị, hệ điều hành và thao tác cần minh họa; người vận hành lab xác nhận mã VM/tài sản, bản vá hoặc gói, quyền thử và kế hoạch phục hồi. Chụp kiểm kê trước trên cùng VM, ghi duyệt và biên nhận chạy, rồi kiểm kê lại độc lập sau thao tác. Điều kiện nghiệm thu gồm định danh khớp ở cả ba tệp, bản vá vắng mặt trước và hiện diện sau, nguồn và hash hợp lệ, có kiểm tra tình trạng sau vá và căn cứ khởi động lại. Chuyên viên thẩm định cả ba nguồn. [Kịch bản, định dạng manifest và lệnh kiểm trước khi nhập](../development/NOP_BANG_CHUNG_BAN_VA_A88.md).

## 4. Nguồn và SoA của đợt chính

Đã đọc lại đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976` từ PostgreSQL ở chế độ chỉ đọc và áp các quyết định/thẩm định đã lưu trên cùng đợt. Rà thư mục hồ sơ có 56 manifest và 0 tệp nguồn mới ngoài tệp hướng dẫn. **37/56** thiếu nguồn ngoài preset. Trong **19/56** có nguồn ngoài preset, **18** có nguồn thu lab qua bước kiểm chất lượng nội dung, **1** có tệp nộp cần thay. Ma trận tách tài liệu nộp, bản thu lab, hồ sơ mô phỏng dùng chung và các preset khác. Các số này phản ánh tình trạng nguồn.

A.6.2 đang có `bc.docx` lỗi `too_little_extracted_text`. Nhân sự/ATTT cần nộp bản đọc được hoặc OCR đã rà, thể hiện điều khoản ATTT, phạm vi áp dụng, ngày hiệu lực và căn cứ xác nhận phù hợp. Bộ kiểm dùng tối thiểu 20 ký tự chữ/số cùng kiểm nội dung lặp; người thẩm định cần đọc nghĩa và phạm vi trên bản gốc. Mỗi dòng ma trận có loại nguồn cần thu và bộ phận đề nghị cung cấp.

SoA xuất riêng giữ trạng thái **dự thảo**. Cả **56 dòng chờ quyết định áp dụng**, **0 thẩm định hiện hành**, rubric chưa duyệt và SoA chưa duyệt. [Ma trận 56 control](../../a8-results/matrix56-defense-2911.csv) · [SoA dự thảo từ ảnh chụp mới](../../a8-results/soa56-defense-draft-2911.json).
