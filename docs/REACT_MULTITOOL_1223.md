# Tuần 11 — ReAct nhiều nguồn và A.6.3

**Ngày 23/12/2026.** Nền `74afb73`; bộ held-out chạy mã sản phẩm `00b0f37`
(hash mã và runner lưu cùng manifest). Model `qwen2.5:7b`, digest
`845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`,
Q4_K_M, Ollama 0.40.11; temperature 0, context 4096 ở bước chọn tool.
Đáp án thiết kế nằm ngoài prompt; không phải nhãn chuyên gia.

## Phần đã thay đổi

- Phân loại cấu trúc nguồn thành ba tập không giao nhau: kiểm kê người/tài sản,
  chính sách/bộ đề, biên nhận/bài làm/export quan sát. Cùng connector DB, các
  reader trả các tập khác nhau; không phải ba phép đo thiết bị độc lập.
- Server lập chỉ mục số nguồn, không cấp nội dung chưa thu cho Qwen. Sau khi
  đọc, Qwen nhận tóm tắt trường cho phép; giữ trace gốc và giới hạn 3 lần đọc/35 giây.
- Reader lỗi/thiếu có thể được Qwen chọn lại một lần trong cùng ngân sách.
  VERIFY phản hồi phần thiếu từ cả báo cáo hồ sơ chung; không chọn tool thay model.
- React hiện danh sách lựa chọn của từng bước, nguồn thu được và tóm tắt dữ kiện.
- [A.6.3 v3](archive/A63_AWARENESS_V3.md) tách đào tạo, bài làm và điểm nhận thức khai báo;
  thiếu điểm không thành Đạt. Ngưỡng 80 là chính sách nghiên cứu, không phải ISO.

## Kết quả đo

| Bộ | Đọc cố định + VERIFY | ReAct một lượt + VERIFY | ReAct có thể thu lại + VERIFY |
| --- | ---: | ---: | ---: |
| Đầu tiên, 20 ca phát triển | 17/20 | 16/20, một lỗi runner | 16/20, một lỗi runner |
| Phát lại cùng snapshot sau sửa | 20/20 | 20/20 | 20/20 |
| Held-out: 20 snapshot mới | 20/20 | 20/20 | 20/20 |
| Stress v1: 9 biến thể | 8/9 | 8/9 | 8/9 |

Hai mươi ca held-out đều có ba reader có nguồn ở lựa chọn đầu. Hai cấu hình
ReAct tạo 40 lượt model trên 20 ca, không tính thành 40 ca độc lập. Mỗi cấu hình
chạy một lần/ca, chưa có ba lần lặp để đo biến thiên. Dữ liệu mới theo seed/người/
tài sản nhưng cùng họ bộ sinh, chưa phải tập doanh nghiệp ngoài mẫu độc lập.

Lượt đầu có lỗi định tuyến export JSON lồng nhau; ba fault không tác động đúng
reader. Lỗi assertion `T12` nhầm với chuỗi giờ `T12:00` được giữ trong kết quả.
Phát lại cũng rút gọn nhẹ câu mục tiêu, nên không gọi đây là ablation chỉ thay
VERIFY. Không đổi benchmark M1–M4 lịch sử. Workflow tuyến tính/đọc cố định
trùng xử lý ở bộ này nên gộp thành một baseline, không làm yếu baseline.

**Không thấy đọc sau VERIFY trong bộ mới**, kể cả gợi ý dừng sớm. Giữ cặp trace
ReAct lịch sử ở trang bảo vệ thành minh chứng riêng. Không tạo trace giả hoặc
chạy lặp để chọn kết quả đẹp. Các lượt mới chứng minh quyền chọn tool/thứ tự
đọc, chưa chứng minh cơ chế đó tốt hơn đọc cố định trên dữ liệu có cấu trúc này.

Stress S09 v1 khóa nhãn Không đạt nhưng có hai tiêu chí: SDLC Đạt và pipeline
Không đạt. Cả ba phương pháp trả Đạt một phần, đúng quy tắc tổng hợp. Giữ nguyên
8/9 và Macro-F1 v1 = 0,5; số này không phải ước lượng độ đúng hợp lệ vì nhãn có
lỗi. Generator v2 sửa đúng nhãn cho **lượt tương lai**, không sửa/ghi đè v1 hoặc
chạy lại model để thay số cũ. Bản v1 và nhận định Codex được lưu riêng.

Trên held-out, thời gian trung bình cố định ≈0,072 giây, ReAct một lượt ≈9,814
giây, ReAct có thể thu lại ≈10,654 giây. Đây là thu nguồn bộ nhớ → đánh giá →
VERIFY → báo cáo, gồm thời gian model, không gồm upload/export/Docker probe.
Baseline nhanh hơn và khớp ngang nhau; không tuyên bố ReAct ưu việt. Precision,
Recall, Macro-F1 theo từng nhãn và số đếm nằm trong [tổng hợp máy đọc](week11-multitool-summary.json).
Mẫu số 0 là N/A, chi phí tiền chưa đo. Cả ba cấu hình giữ cổng VERIFY an toàn;
không trình bày phép so này thành ablation tắt toàn bộ VERIFY.

## Pha 2.2 · Bộ ca khó ReAct lặp ba lần · 27/12/2026

Bộ v2 gồm sáu tình huống tổng hợp độc lập với bộ sinh cũ; mỗi tình huống có
năm nguồn khả dụng trong ngân sách tối đa ba lần đọc. Chạy `qwen2.5:7b`
(Ollama digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`),
ba lượt trên cùng sáu ca. Mỗi lần lặp có mẫu số 6; ba lượt tạo 18 lần đo nhưng
không phải 18 tình huống độc lập.

| Cấu hình | Lặp 1 · đúng / thời gian TB | Lặp 2 · đúng / thời gian TB | Lặp 3 · đúng / thời gian TB | Gộp 18 lượt · đúng / thời gian TB |
| --- | ---: | ---: | ---: | ---: |
| Đọc cố định + VERIFY | 0/6 (0%) / 20,387 s | 0/6 (0%) / 18,804 s | 0/6 (0%) / 18,873 s | 0/18 (0%) / 19,355 s |
| ReAct một lượt + VERIFY | 2/6 (33,3%) / 46,395 s | 2/6 (33,3%) / 45,439 s | 2/6 (33,3%) / 47,152 s | 6/18 (33,3%) / 46,329 s |
| ReAct thu lại sau VERIFY | 2/6 (33,3%) / 71,211 s | 2/6 (33,3%) / 69,169 s | 2/6 (33,3%) / 73,962 s | 6/18 (33,3%) / 71,447 s |

Trong bộ tổng hợp nhỏ này, hai cấu hình ReAct khớp nhãn thiết kế nhiều hơn
baseline đọc cố định; ReAct thu lại không tăng độ chính xác so với ReAct một lượt
và mất nhiều thời gian hơn. Không suy rộng thành ưu thế trên hồ sơ vận hành hay
doanh nghiệp. `VERIFY` chặn kết luận thiếu nguồn ở **18/18** lượt ReAct thu lại;
cả 18 trace đều có `VERIFY → REACT_RECONSIDER → COLLECT → EVALUATE`.
Trace HC01, lượt lặp 1, và toàn bộ trace được lưu tại
[`verify-demo-trace.json`](a8-validation-artifacts/react-hard/run-003/verify-demo-trace.json);
bảng tổng hợp và dữ liệu thô ở [summary.json](a8-validation-artifacts/react-hard/run-003/summary.json)
và `raw-results.json`. Giao thức, dataset hash, số đo từng hàng và giới hạn
được khóa cùng artifact. Hai lượt thử trước đã đánh dấu loại trừ vì bị ngắt
hoặc sai ánh xạ control; không dùng trong bảng này.

### Phân tích 4 ca không khớp của ReAct

Trong cả 3 lần lặp của hai cấu hình ReAct (`accuracy_stdev = 0`), kết quả từng ca nhất quán tuyệt đối:

- **2 ca khớp (`HC01`, `HC05` — đáp án `Compliant`, `3/3` lần lặp mỗi ca):** Qwen tự chọn đủ 3 nguồn bắt buộc theo mục tiêu (`read_scan_history` cho `HC01`, `read_restore_receipt` cho `HC05`, kèm `read_asset_inventory` và `read_policy_scope`), kết luận `Compliant` và qua `VERIFY` (`evidence_complete`). Ở `FIXED_READERS`, thứ tự cố định không có `read_restore_receipt` nên `HC03`–`HC06` bị `VERIFY` chặn thiếu nguồn, còn `HC01` tuy đủ 3 nguồn nhưng bước `EVALUATE` tự chấm dè dặt `Insufficient Evidence`.
- **`HC03` không khớp (đáp án `Compliant`, `0/3`):** sau khi đọc `read_patch_dossier` ở bước 1, lượt chọn tool thứ 2 của Qwen trả về lựa chọn không hợp lệ (`tool: null`) nên pha đầu dừng sớm ở 1/3 nguồn. Dù `EVALUATE` đề xuất `Compliant`, cổng `VERIFY` chặn hạ về `Insufficient Evidence` do thiếu `read_asset_inventory` và `read_policy_scope` (`missing_required_evidence`).
- **`HC02`, `HC04`, `HC06` không khớp (cả 3 đều có đáp án `Non-Compliant`, `0/3`):** ReAct chọn đúng và thu đủ `3/3` nguồn bắt buộc (`VERIFY` xác nhận `evidence_complete`), không bị hết ngân sách hay chọn nhầm tool. Sai lệch nằm ở bước suy luận `EVALUATE` của `qwen2.5:7b`: trước quy tắc yêu cầu bằng chứng trực tiếp cho `Non-Compliant`, mô hình quá bảo thủ trước các bản ghi tóm tắt ngắn (`missed` kỳ quét ở `HC02`, thiếu phiên bản đích sau kiểm lại ở `HC04`, lệch checksum ở `HC06`) nên tự gán `Insufficient Evidence`. Cổng `VERIFY` chỉ kiểm đủ nguồn và viện dẫn hợp lệ nên không đổi nhãn này sang `Non-Compliant`.
- **Vì sao ReAct thu lại kích hoạt `18/18` lượt (`71,447 s`) nhưng vẫn giữ `2/6` như ReAct một lượt (`46,329 s`):** giao thức `REACT_VERIFY_RECOLLECT` giới hạn pha đầu `initial_reads_before_verify = 2` lần đọc trong khi mỗi ca cần 3 nguồn bắt buộc, nên `VERIFY` lần đầu luôn phát hiện thiếu ít nhất 1 nguồn ở cả `18/18` lượt và gọi thêm 1 vòng chọn tool bổ sung + 1 lượt `EVALUATE` lại (tăng từ 4 lên 5 lần gọi mô hình ở 5/6 ca). Vòng thu lại giúp `HC01` và `HC05` lấy nốt nguồn thứ 3 để đạt `Compliant`, nhưng ở `HC02`/`HC04`/`HC06` tập 3 nguồn sau thu lại trùng với `REACT_ONE_PASS` nên `EVALUATE` lặp lại kết luận `Insufficient Evidence`; riêng `HC03` thiếu 2 nguồn từ pha đầu nhưng nhánh thu lại chỉ cấp 1 lượt đọc bổ sung nên dừng ở `2/3` nguồn và tiếp tục bị `VERIFY` chặn.

## A.6.3 và ma trận

- 10 tình huống/11 lượt Edge với Qwen thật chọn tool, 50 nhân viên mỗi lượt,
  tải/mở JSON/PDF/Excel và reload. Ba báo cáo đầu được kiểm PostgreSQL riêng;
  tám báo cáo còn lại được runner xác nhận viện dẫn DB. Có thiếu → nộp đúng
  CSV theo SHA-256 registry → đánh giá lại, giữ nguyên kết quả trước.
- Lượt đầu bị kẹt ở điều hướng runner sau ba kết quả hợp lệ. Giữ log thất bại,
  sửa full navigation rồi chỉ chạy tiếp tám ca còn lại trên DB thử mới.
- Hash 56/56 báo cáo ABC cũ vẫn khớp. Bộ cũ giữ **112/113**. Bổ sung A.6.3
  mới và bản A.8.28 graph hiện tại kiểm pointer/hash: **113/113 dòng tiêu chí có
  kết quả mẫu trong bộ minh chứng tích lũy**. Không phải một lượt ABC v3 chạy lại
  56 control, không phải tất cả tiêu chí Đạt, không chứng nhận ISO.

Reader/luật đưa nhãn hồ sơ, không phải 56/56 hoặc 113/113 kết luận do Qwen tự
phân loại. Điểm nhận thức do nguồn mô phỏng khai báo không thay chấm ngữ nghĩa
AC06 hoặc thay xác nhận chuyên gia. Checklist vẫn **11/15 PASS**, AC06 **0/27**,
A.8.8 **0/2**; AC03/AC11 còn điều kiện bên ngoài. zlib1g CLOSED không thay đổi.

## Tái lập

Từ gốc repo, sau khi cài theo README, bật Docker/Ollama và build frontend:

```powershell
.\.venv\Scripts\python.exe -m scripts.multitool_trial --output work/thu-nhieu-tool --seed 918472 --repeats 1
.\.venv\Scripts\python.exe -m scripts.multitool_stress_trial --base work/thu-nhieu-tool --output work/thu-stress --reference-version 2
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
$env:ISO_AWARENESS_V3_TRIAL = '1'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --real-model qwen2.5:7b --output work/thu-a63
```

Đầu ra phải mới; lượt dở chỉ tiếp tục khi hash code/manifest giữ nguyên. Runner
chỉ thay port nguồn bằng dữ liệu thử; Qwen và LangGraph thật, fault chèn có nhãn.
DB Edge được tạo riêng và tự dọn; hai container dự án giữ nguyên. Dữ liệu chi
tiết, hai video Full HD kèm SRT/lời thoại và báo cáo HTML/Excel nằm cục bộ tại
`work/week11-delivery-20261223/`, không đưa lên Git. Video lần lượt 1:04,60 và
1:07,68, có 5 giây mở đầu và 8 giây dừng hình ghi nhãn, không dùng để đo tốc độ.

Nguồn tổng hợp công khai chỉ chứa số đo, không chứa hồ sơ nhân sự, token hoặc
phiếu chuyên gia. Báo cáo cục bộ có liên kết tới trace/JSON và ma trận 113 dòng.
