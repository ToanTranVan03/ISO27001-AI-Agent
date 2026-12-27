# Nghiệm thu bàn giao luồng nhận phiếu · 11/12/2026

Tác giả: **Codex**. Nền kiểm tra `78f0b36b8c5cc9452527d5e9180b2aa1634aee23` cùng diff runner của lượt này. Nhận định kỹ thuật, không phải xác nhận chuyên gia hay quyết định thẩm định.

## Điểm đứt đã tái hiện và sửa

Bản `git archive HEAD` không có `work/intake-e2e-1211/run_trials.py`, phiếu thử hoặc snapshot trong `work/`. Vì vậy lệnh chạy lại từng được bàn giao chỉ dùng được trên máy điều phối. Bổ sung [runner trong Git](../../scripts/check_intake.py), tái sử dụng `receive_ac06.receive/comparison`, `prepare_a88_criterion_handoff.checked_return/write_comparison_output` và hàm gợi ý từ khóa hiện hành. Không sửa cổng tiếp nhận gói A.8.8 đã khóa. Bộ thử mới có mã gói AC06 `AC06-PORTABLE-TRIAL-v1`, mã lượt A.8.8 riêng và gắn nhãn **MOCK_TEST_ONLY** trên màn hình.

## Lệnh từ gốc bản clone

Cài Python theo [README](../../README.md#cài-từ-bản-clone-mới), gồm `pip install -r requirements.txt` và `pip install --no-deps -e .`. Không cần `.env`, DB, Docker, Ollama hoặc biên nhận cũ để thử hai luồng nhận phiếu này.

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/check_intake.py --output work/intake-portable
```

Mở `work/intake-portable/index.html`. Chọn **AC06 · mở dòng C06**, bung **Mở bằng chứng C06 · safe_response** để xem câu gốc, nhãn phiếu, từ khóa, đề xuất thô giả lập và lý do trái ý. C06/report vẫn `NOT_CITED`, không chuyển thành `absent`. Chọn **A.8.8 · mở dòng bất đồng**, bung trường viện dẫn rồi bấm `trial-packages.json` để xem tài sản và phạm vi container. Tải lại hai trang và mở nguồn lần nữa. JSON, nguồn, CSV thử và ledger được sinh cùng đầu ra. Lệnh từ chối ghi đè thư mục đã có; dùng tên mới cho lượt tiếp theo.

## Kết quả đã chạy

Đã tạo thư mục sạch bằng `git archive`, chỉ áp dụng phần sửa của lượt này. Tạo `.venv` mới từ Python 3.13, cài đúng requirements và package nội bộ của **bản sao**; `pip check` không có dependency lỗi. Không chép `.env`, DB hoặc bằng chứng từ `work/` cũ. `npm ci` trong frontend của bản sao để kiểm bằng Playwright/Edge.

| Phép kiểm | Kết quả quan sát |
| --- | --- |
| AC06 nhận CSV thử | 27/27; nhập lại thêm 0; chuyên gia 0; mức đồng ý chuyên gia trống. |
| A.8.8 nhận CSV thử | 2/2; cố ý đồng ý 1/2; chuyên gia 0; mức đồng ý chuyên gia trống. |
| Edge trên đầu ra bản sạch | Hai trang mở được, tải lại được; mở nguồn A.8.8 ở cả hai lần; 4 kiểm tra trang, 2 reload, 0 lỗi JavaScript. |
| Nhóm Python chịu ảnh hưởng | 35/35 đạt: `tests/test_portable_intake.py`, `test_ac06_handoff.py`, `test_ac06_intake.py`, `test_a88_criterion_handoff.py`. |

Bộ đầy đủ trên thư mục gốc với cùng diff: **770 Python đạt, 8 PostgreSQL bỏ qua** ở lệnh mặc định (18,73 giây). Nhóm 35 bài cũng đạt khi chạy lại từ đúng thư mục bản sao bằng `.venv` mới của bản sao. Ruff kiểm lỗi cú pháp/biến toàn repo đạt. Kết quả PostgreSQL trong CI được theo dõi theo SHA commit sau khi push; không gộp 8 bài bỏ qua vào số bài đã chạy cục bộ.

Biên bản trên máy: `work/portable-intake-1211/clean/work/intake-trial/manifest.json`, `edge-check.json`, `edge-ac06.png`, `edge-a88.png`. Các tệp sinh ra không đưa vào Git. Mã mock và nhãn thử là dữ liệu dựng để kiểm luồng nhận phiếu; **không phải lượt Qwen mới hoặc độ đúng của mô hình**. Mốc Qwen thật và hai phiếu kỹ thuật Codex giữ riêng trong hồ sơ AC06/A.8.8. Không thay số nhãn chuyên gia hoặc checklist: **11/15 PASS**, AC06/AC13 một phần, AC03/AC11 bị chặn.
