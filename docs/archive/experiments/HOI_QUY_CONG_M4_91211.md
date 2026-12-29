# Hồi quy cổng M4 trên bộ 91211

Trên 20 doanh nghiệp tổng hợp, lượt M4 `eb218b17-bb47-4aff-a6ad-f7345cfc9dcf` tái tạo đúng ba SHA-256 của snapshot, rubric và nhãn tham chiếu của lượt `5fece2fd-98de-4904-a78a-477c3fb8a09d`. Qwen2.5:7b chạy cục bộ với seed 42, nhiệt độ 0 và cùng prompt phiên bản 2. Các kết quả gốc M1 **120/120**, M2 **72/120**, M3 **72/120**, M4 **100/120** vẫn là mốc của lượt trước. [Phân tích 20 ca gốc](PHAN_TICH_SAI_LECH_M4_91211.md) · [Bảng trước–sau và trace 20 ca](../../defense/m4-91211-regression.json)

| Phép đo M4 | Lượt gốc | Lượt hồi quy |
| --- | --- | --- |
| Khớp nhãn tham chiếu sau cổng | 100/120 | **120/120** |
| Đề xuất Qwen khớp trước cổng | 72/120 | 75/120 |
| Ca ngoài phạm vi được giữ đúng trạng thái | 0/16 | 16/16 |
| Ca nguồn thiếu trường giữ đúng trạng thái | 16/16 | 16/16 |
| Ca nguồn mâu thuẫn giữ đúng trạng thái | 17/17 | 17/17 |
| Báo thiếu đúng trên ca thiếu hoặc mâu thuẫn | 33/33 | 33/33 |
| Báo thiếu nhầm trên ca đủ nguồn và áp dụng | 4/71 | **0/71** |
| Số lượt đọc / lỗi gọi mô hình | 104 / 0 | 104 / 0 |
| Thời gian nội bộ của M4 | 115,06 giây | 120,05 giây |

Cổng giữ `NOT_APPLICABLE` khi bộ dữ liệu đã khóa có lý do loại trừ. Với ca thuộc phạm vi mà Qwen báo thiếu, cổng chỉ kết luận `NON_COMPLIANT` khi phép đọc cho đủ dữ kiện bất lợi, rubric xác định không tuân thủ và Qwen viện dẫn đủ những nguồn hợp lệ của ca. Thiếu nguồn, nguồn mâu thuẫn, viện dẫn sai hoặc thiếu phản hồi mô hình tiếp tục dẫn tới rà soát qua trạng thái `INSUFFICIENT_EVIDENCE` nếu rubric chưa đủ căn cứ để áp dụng hai quy tắc trên.

Trong bốn ca đủ dữ kiện từng bị báo thiếu, Qwen tự trả lời đúng ca `62050762`. Cổng quyết định ba ca còn lại, gồm hai ca H08 có hai cờ `false` và ca D03 có cờ cam kết `false` cùng thời gian khóa màn hình `-1`. Đề xuất hoặc viện dẫn thô của Qwen thay đổi ở 9/120 ca giữa hai lượt. Mức khớp trạng thái tăng trong lần hồi quy, còn số ca có đủ các viện dẫn rubric giảm từ 85/99 xuống 84/99. Các số trên thuộc phép đo quan sát trên dữ liệu tổng hợp. Chấm độc lập A.8.8 theo phiếu chuyên gia được theo dõi riêng.

Chạy từ gốc repo với Docker, môi trường Python theo README và Ollama có `qwen2.5:7b`.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_benchmark.py tests/test_catalog_rules.py tests/test_simulator.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 20 --seed 91211 --cases-per-company 6 --methods M4 --output work/m4-91211-regression-rerun
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py postgres --output work/m4-gate-postgres-rerun
```

Kết quả kiểm thử cục bộ gồm **11 bài tập trung**, **705 bài Python đạt** và 8 bài PostgreSQL được pytest mặc định bỏ qua vì cần DSN riêng. Lượt riêng trên DB Docker thử đạt **8/8** (9,90 giây). Ruff và mypy đạt. Mở `input-lock.json`, `predictions.jsonl`, `tools.jsonl` và `manifest.json` trong thư mục đầu ra để kiểm từng lượt chạy.
