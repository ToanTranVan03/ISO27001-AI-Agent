# Chốt kiểm chứng Agent A.8 để báo cáo giảng viên

## Ba kết quả cần trình bày riêng

1. **Bộ lịch sử.** Sau sửa khớp **214/216 lượt (99,07%)**, so với **206/216 (95,37%)** ở báo cáo cũ. Nguồn nhãn là đáp án thiết kế của 108 ca, hai lần lặp mỗi ca. Đã chạy đủ 216 lượt. Cổng nguồn xử lý 108 lượt trước khi gọi model. Qwen2.5:7b xử lý 108 lượt với 110 lần gọi, gồm hai lần thử lại. Có 2 lỗi engine và 0 kết luận lệch trong số kết luận đã được hệ thống chấp nhận. Mẫu số 216 tính cả hai lỗi. [Mốc cũ](../../a8-results/KET_QUA_RAW_V2.md) · [Manifest mới](../../a8-results/replay-2811-manifest.json) · [Bảng 216 lượt trước–sau](../../a8-results/replay-2811-before-after.csv) · [Log từng lượt](../../../work/a8-216-sau-sua-2811/runs.jsonl).
2. **Bộ ứng viên mới.** Luật và pipeline Qwen **đồng thuận 4/4** trên bốn ca A.8.8 tổng hợp. Hai lượt có đủ facts cần Qwen, hai lượt thiếu hoặc mâu thuẫn do cổng nguồn giữ ở trạng thái chưa đủ bằng chứng. Mức đồng thuận giữa hai pipeline được báo riêng.
3. **Đối chiếu chuyên gia.** **0/4 ca có nhãn đủ điều kiện, 4/4 ca đang chờ chấm.** Chỉ số độ đúng độc lập để trống. Chưa chạy mô hình đối chiếu mạnh hơn.

## Chấm mù và nghiệm thu

### Sai lệch trước–sau

- **10 lượt cũ đã khớp khi chạy lại.** A.8.1 và A.8.3 nhóm mixed hết cả bốn lỗi `ValueError` ở lượt `@2` và `@6`. A.8.5, A.8.13 và A.8.20 nhóm incomplete, mỗi ca hai lượt `@4` và `@8`, được cổng nguồn kết luận chưa đủ bằng chứng.
- **Hai lỗi mới trên một ca.** A.8.16 nonconforming `@3` và `@7` có bằng chứng cho kết luận không tuân thủ. Qwen đề xuất chưa đủ bằng chứng ở cả lần đầu và lần thử lại. Cổng kiểm tra trả `RubricConclusionMismatch`. Còn 204 lượt đúng ở cả hai mốc và 0 lượt sai ở cả hai mốc.
- **Kiểm tra đạt một phần.** Cả 36 lượt mixed có facts đủ để đánh giá đều đi qua Qwen và trả tuân thủ một phần, gồm A.8.1 và A.8.3. Mốc mới dùng đúng nguồn và rubric `a8-raw-v2` đã lưu, theo mã đánh giá tại `d77e87d` và digest Ollama trong manifest. Lần cũ thiếu digest nhị phân của model nên chưa thể quy toàn bộ chênh lệch cho bản sửa. [Số liệu theo control và log lỗi](../../../work/a8-216-sau-sua-2811/summary.json).

### Gói bàn giao và demo

- [Gói ZIP gửi người chấm](../../../work/Goi-cham-mu-4-ca-A88-2811.zip) gồm bốn nguồn, hash gói cùng rubric từng ca, trang HTML mở bằng trình duyệt, CSV điền nhãn và hướng dẫn. [Hướng dẫn và tin nhắn mẫu](../operation/HUONG_DAN_CHAM_MU_4_CA_A88.md).
- Tài khoản người chấm thử đăng nhập vào database PostgreSQL cô lập. Bốn lượt chứa đúng bản thu của bộ ứng viên được chuẩn bị riêng cho test. API trả đúng nguồn nhưng che báo cáo máy, facts và đáp án. Một ca mở trên Edge xác nhận màn đánh giá mù. Lượt thử không nộp nhãn và database đã dọn. [Biên nhận kiểm thử](../../../work/a8-4-ca-cham-mu-edge-2811.json).
- Demo A.8.8 dùng ba tình huống đã có biên nhận Edge. Chưa gắn nguồn thì khóa gửi. Đo lại 1.0.0 thì giữ đầu việc mở. Đo lại 1.1.0 thì chuyển chuyên viên xác minh tiêu chí đại diện. [Biên bản demo](../reports/DEMO_AGENT_A88_BAO_CAO_CHIEU_2811.md) · [Hồi quy nút và bằng chứng](DOI_CHIEU_AGENT_A8_SAU_BAO_CAO_2811.md).
- Kiểm thử đợt này đạt 505 bài Python, 16 bài JavaScript, lint và bài tích hợp riêng trên Edge với FastAPI/PostgreSQL thật.

## Chạy lại

```powershell
$env:OLLAMA_MODEL='qwen2.5:7b'
.venv\Scripts\python.exe run_a8_full_replay.py work/a8-216-sau-sua-moi
.venv\Scripts\python.exe prepare_a8_blind_handoff.py export work/a8-doi-chieu-guard-2811/candidate-blind.json work/a8-giao-cham-moi
$env:ISO_A8_HANDOFF_DIR=(Resolve-Path work/a8-doi-chieu-guard-2811).Path
.venv\Scripts\python.exe run_isolated_acceptance.py --execute --blind-handoff-only --output work/a8-cham-mu-moi.json
```

Replay ghi một dòng JSONL cho mỗi lượt và cập nhật bảng trước–sau sau mỗi sáu lượt. Dùng lại thư mục khi tiếp tục cùng commit, phiên bản mã xử lý, digest mô hình và hash nguồn. Lỗi được tính vào mẫu số toàn bộ lượt thực chạy. Trạng thái `evidence-availability-check` được đếm riêng với lượt có gọi Qwen.
