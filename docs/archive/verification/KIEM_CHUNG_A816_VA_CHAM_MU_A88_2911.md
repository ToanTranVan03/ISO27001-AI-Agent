# Kiểm chứng A.8 · 29/11/2026

## 1. Bộ lịch sử

**206/216 (95,37%) trước sửa → 214/216 (99,07%) ở lượt chạy đầy đủ gần nhất.** Cùng 108 ca thiết kế, mỗi ca lặp hai lần. Cổng nguồn xử lý 108 lượt. 108 lượt đi qua Qwen2.5:7b, tổng 110 lần gọi tính cả hai lần thử lại. Hai lỗi engine nằm trong mẫu số. Thiếu digest model ở mốc 206/216 nên chưa thể quy toàn bộ chênh lệch cho bản sửa. Mốc 29/11 chỉ tái chạy sáu lượt đích và đối chứng, giữ nguyên tỷ lệ lịch sử. [Bảng 216 lượt](../../a8-results/replay-2811-before-after.csv) · [Manifest](../../a8-results/replay-2811-manifest.json)

## 2. Hai lượt A.8.16 của cùng một ca

Nguồn đã khóa là `A8RAW-0c112dbbf7156e00e7d64ac9`, SHA-256 `0c112dbbf7156e00e7d64ac99abbda62f21f9d58d26bb60a362e23c6100ae71f`, tài sản `LAB-SYSTEM-16`, quan sát lúc 00:00 UTC ngày 10/11/2026. Rubric `a8-raw-v2` yêu cầu ngưỡng đăng nhập sai từ 1 đến 5 và có log chuyển cảnh báo thành công. `alerts.conf` ghi ngưỡng 0, `alert-delivery.log` ghi `delivery=failed`. Hai tiêu chí có giá trị `false`, đáp án là **Không tuân thủ**.

| Lượt | 28/11 · Lần đầu → thử lại | 29/11 · Lần đầu → thử lại | Hồ sơ cuối |
| --- | --- | --- | --- |
| `A.8.16-nonconforming@3` | Chưa đủ bằng chứng → Chưa đủ bằng chứng | Qwen nêu cả hai giá trị false → đọc đúng ngưỡng 0 và delivery failed. Cả hai lần đề xuất Chưa đủ bằng chứng. | `status=null`, lỗi `RubricConclusionMismatch`, cần người rà |
| `A.8.16-nonconforming@7` | Chưa đủ bằng chứng → Chưa đủ bằng chứng | Qwen nêu cả hai tiêu chí không đạt → đọc đúng ngưỡng 0 và delivery failed. Cả hai lần đề xuất Chưa đủ bằng chứng. | `status=null`, lỗi `RubricConclusionMismatch`, cần người rà |

**Kết luận truy vết.** Qwen đã đọc được dữ liệu quyết định và viện dẫn đúng mã nguồn ở các phản hồi thu được ngày 29/11, nhưng áp dụng sai rubric khi diễn giải bằng chứng không đạt thành thiếu bằng chứng. Chưa xác định vì sao model chọn nhãn này. Không thấy dữ liệu bị đổi, viện dẫn sai hoặc lỗi ở phép so khớp kết luận. Cổng xác thực từ chối cả hai lượt sau lần thử lại và để hồ sơ ở trạng thái lỗi, không phát sinh kết luận tuân thủ. Log 28/11 còn hash và nhãn đề xuất của từng phản hồi, phần văn bản nguyên gốc được thu riêng ở lần 29/11. [Phản hồi nguyên văn, nguồn và hai lần thử](../../a8-results/a816-truy-vet-2911-excerpt.json)

**Đối chứng.** A.8.1 mixed và A.8.3 mixed đều trả Tuân thủ một phần qua Qwen. A.8.5 incomplete và A.8.8 conflicting đều trả Chưa đủ bằng chứng ở cổng nguồn. Không đổi logic đánh giá chung.

## 3. Bốn ca A.8.8

Luật và pipeline **đồng thuận 4/4**. Nhãn độc lập **0/4**, còn chờ **4 ca**. Chưa có tỷ lệ so với người chấm. Đã kiểm phần xem nguồn với tài khoản thử qua API và Edge, nộp cả bốn nhãn thử qua API, xác nhận hash khác ca bị từ chối và nhãn nộp lại bị khóa. Mỗi nhãn được ghép đúng mã ca, hash nguồn và bản báo cáo chứa rubric đã khóa. Các nhãn thử có khai hỗ trợ và database dùng một lần đã được dọn. `a8-cham-mu-nop-2911.json` (file local) · `Goi-cham-mu-4-ca-A88-2811.zip` (file local) · [Tin nhắn và hướng dẫn](../operation/HUONG_DAN_CHAM_MU_4_CA_A88.md)

Demo Edge đã lưu vẫn dùng ba tình huống. Thiếu nguồn đo lại thì khóa gửi. Phiên bản 1.0.0 giữ việc mở. Phiên bản 1.1.0 đề nghị chuyên viên xác minh. [Biên bản demo](../reports/DEMO_AGENT_A88_BAO_CAO_CHIEU_2811.md)

Thử nghiệm ReAct bằng Qwen trên fixture A.8.8 có báo cáo riêng. Kết quả này dùng để minh họa công cụ đọc và quyết định theo quan sát. [Phạm vi, biên nhận và giới hạn](DOI_CHIEU_REACT_GOP_Y_2811.md)

### Đối chiếu AI tham khảo trên 4 ca A.8.8

Đã kiểm SHA-256 của phiếu Codex theo tệp niêm phong, ghép theo mã ca và hash gói, rồi đối chiếu hash nguồn và rubric từng ca với manifest và bộ đầu vào của hai kết quả đã lưu. Cả bốn ca ghép hợp lệ. `phieu-cham-codex.csv` (file local) · `phieu-cham-codex.csv.sha256` (file local)

| Mã ca | Codex | Pipeline Qwen | Luật | Nguồn Codex viện dẫn | Lý do theo phiếu Codex |
| --- | --- | --- | --- | --- | --- |
| ABC-C01 | Compliant | Compliant | Compliant | `capture.json`, `scanner.log`, `vulnerabilities.csv` | Lần quét cách thời điểm quan sát 2 ngày 5 giờ, trong ngưỡng 7 ngày. Finding critical ABC-OBS-1 đã `fixed`. Cả hai tiêu chí đạt. |
| ABC-C02 | Non-Compliant | Non-Compliant | Non-Compliant | `capture.json`, `scanner.log`, `vulnerabilities.csv` | Lần quét cách thời điểm quan sát 13 ngày 5 giờ, vượt ngưỡng 7 ngày. Finding critical ABC-OBS-2 còn `open`. Cả hai tiêu chí không đạt. |
| ABC-C03 | Insufficient Evidence | Insufficient Evidence | Insufficient Evidence | `capture.json`, `scanner.log`, `vulnerabilities.csv` (nguồn báo lỗi) | Lần quét cách thời điểm quan sát 2 ngày 5 giờ, đạt tiêu chí thời hạn. Bản thu báo thiếu, không đọc được hoặc không hợp lệ với `vulnerabilities.csv`, nên chưa xác minh được tiêu chí finding critical. |
| ABC-C04 | Insufficient Evidence | Insufficient Evidence | Insufficient Evidence | `capture.json`, `scanner.log`, `vulnerabilities.csv`, `secondary-capture.sha256` | Nguồn ghi lần quét cách thời điểm quan sát 2 ngày 5 giờ và ABC-OBS-4 đã `fixed`. Bản thu báo xung đột hash với lần thu độc lập, nên chưa thể dùng bộ nguồn để kết luận đạt. |

**Bên chấm: Codex (AI). Điều kiện: Codex đã xem kết quả máy trước đó.** Phiên làm việc không hiển thị phiên bản mô hình cụ thể.

**Codex–pipeline Qwen 4/4, Codex–luật 4/4, luật–pipeline Qwen 4/4.** Không có bất đồng trên bốn ca ghép hợp lệ. Chấm độc lập bởi người có chuyên môn vẫn ở **0/4** và tỷ lệ đối chiếu với người chấm để trống. Mức khớp đáp án thiết kế **214/216 lượt trên 108 ca lịch sử** được báo riêng.

**Lời trình bày khoảng 30 giây**

> Trên 108 ca lịch sử, pipeline khớp đáp án thiết kế 214 trên 216 lượt. Hai lượt sai của cùng ca A.8.16 đều bị chặn vì trái rubric. Trên bốn ca A.8.8 mới, luật và pipeline đồng thuận cả bốn; Codex cũng khớp 4/4 với từng bên. Kết quả Codex chỉ để tham khảo vì đã thấy kết quả máy trước đó. Nhóm vẫn chờ bốn nhãn chấm độc lập.

## Chạy lại và bàn giao

```powershell
.venv\Scripts\python.exe run_a816_trace.py work/a816-truy-vet-moi.json
$env:ISO_A8_HANDOFF_DIR=(Resolve-Path work/a8-doi-chieu-guard-2811).Path
.venv\Scripts\python.exe -c "from dotenv import load_dotenv; load_dotenv('.env'); from run_isolated_acceptance import main; main()" --execute --blind-handoff-only --output work/a8-cham-mu-nop-moi.json
$releaseTests=git ls-files 'tests/test_*.py'
.venv\Scripts\python.exe -m pytest -q @releaseTests
```

`run_a816_trace.py` lưu phản hồi trước kiểm tra và giữ tệp cũ. `frontend-react/tests/live-blind-handoff.spec.js` kiểm tra nộp, sai hash, khóa nhãn và đối chiếu trên dữ liệu thử. Kết quả chuyên gia cần phiếu đủ bốn ca và xác nhận về người chấm, mức hỗ trợ và việc chưa xem trước kết quả.

505 test Python được theo dõi trên nhánh đạt, lint frontend đạt. Quét cả thư mục test bằng môi trường A.8 dừng khi thu thập 10 tệp ngoài nhánh vì thiếu phụ thuộc của prototype đang phát triển riêng. Kiểm tra tích hợp Edge/FastAPI/PostgreSQL đạt.
