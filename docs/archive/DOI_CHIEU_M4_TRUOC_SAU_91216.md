# Đối chiếu trước–sau cổng M4 trên 36 ca mới

Seed `91216` tạo 36 ca thuộc 6 doanh nghiệp tổng hợp. Bộ này được giữ riêng khỏi bộ `91211` dùng phân tích và sửa lỗi. Lượt chuẩn bị `2ace40a4-2882-41d2-a02b-752a69991d70` khóa trước snapshot, rubric và digest nhãn tham chiếu rồi kiểm đầu vào bằng M1. Lượt chuẩn bị không gọi mô hình. Cả hai lượt M4 tái tạo đúng cả ba SHA-256 và dùng tài khoản chấm riêng. Đáp án được đọc để chấm sau khi M4 đã dự đoán. [Ba hash, bảng phân tầng và trace các ca lệch](../defense/m4-91216-paired.json)

Lượt trước `64e96e3c-b95c-4e43-9fb3-9ed13c473d6e` dùng `src/compliance_ai` tại `14c1d81`. Lượt sau `dc706709-33f3-46ed-ac59-0a859113aa7a` dùng cổng đã sửa. Cả hai dùng cùng Qwen2.5:7b, cùng digest, Ollama 0.40.11, prompt phiên bản 2, seed 42, nhiệt độ 0 và giới hạn 450 token mỗi lần trả lời. Hai lượt chạy nối tiếp, chọn công cụ và đọc nguồn giống nhau ở 36/36 ca. Kết luận hoặc danh sách viện dẫn do Qwen đề xuất giống nhau ở 36/36 ca. Mỗi lượt có 30 phép đọc và 0 lỗi gọi mô hình.

| Phép đo | Trước sửa | Sau sửa |
| --- | --- | --- |
| Kết luận M4 khớp đáp án | 27/36 | **35/36** |
| Đề xuất Qwen khớp đáp án | 19/36 | 19/36 |
| Ngoài phạm vi, giữ đúng `NOT_APPLICABLE` | 0/6 | **6/6** |
| Nguồn mâu thuẫn, báo thiếu đúng | 4/4 | 4/4 |
| Thiếu trường bắt buộc, báo thiếu đúng | 5/5 | 5/5 |
| Ca đủ dữ kiện bất lợi, kết luận đúng | 2/5 | 4/5 |
| Ca đủ dữ kiện đạt, kết luận đúng | 16/16 | 16/16 |
| Báo thiếu đúng trên ca thiếu hoặc mâu thuẫn | 9/9 | 9/9 |
| Báo thiếu nhầm trên ca đủ dữ kiện và áp dụng | 3/21 | **1/21** |
| ID hợp lệ / số ID viện dẫn | 51/51 | 51/51 |
| Ca viện dẫn đủ căn cứ / ca có căn cứ theo rubric | 26/29 | 26/29 |
| Thời gian nội bộ của M4 | 34,95 giây | 35,25 giây |

Cổng khôi phục sáu kết luận loại trừ và hai kết luận không tuân thủ có đủ nguồn viện dẫn. Ca H03 `68b6f4c2-e0e4-53d9-86e3-34d38d8a2c14` còn lệch. Công cụ đọc `training_completion_age_days=-1` và `training_score=-1` từ hai nguồn thực có trong snapshot. Rubric của bộ sinh đánh cả hai điều kiện không đạt. Qwen vẫn báo thiếu và không viện dẫn nguồn nào, nên cổng giữ trạng thái cần rà thay vì chấp nhận một kết luận không có viện dẫn. Trace xác nhận đủ dữ kiện đã đến bước phân loại. Lý do nội bộ Qwen bỏ viện dẫn chưa xác minh được. [Trace H03](../defense/m4-91216-paired.json#L411)

Các số đo này áp dụng cho benchmark quan sát trên dữ liệu tổng hợp và đáp án theo rubric nghiên cứu. Kết quả về thực thi hành động, hiệu lực kiểm soát thực tế và nhãn độc lập của chuyên gia A.8.8 được theo dõi trong các hồ sơ riêng.

## Chạy lại từ gốc repo

Bật Docker, dùng môi trường Python theo README và chuẩn bị model `qwen2.5:7b`. Chọn thư mục đầu ra mới. Bản `14c1d81` được giải nén để so sánh cổng cũ mà vẫn chạy cùng runner.

```powershell
$root = 'work/m4-91216-rerun'
New-Item -ItemType Directory -Path $root | Out-Null
git archive --format=zip -o "$root/before-src.zip" 14c1d81 src/compliance_ai
Expand-Archive "$root/before-src.zip" "$root/before-src"
$env:PYTHONPATH = (Resolve-Path src).Path
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py benchmark --companies 6 --seed 91216 --methods M1 --output "$root/locked"
$env:PYTHONPATH = (Resolve-Path "$root/before-src/src").Path
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 6 --seed 91216 --methods M4 --output "$root/before"
$env:PYTHONPATH = (Resolve-Path src).Path
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 6 --seed 91216 --methods M4 --output "$root/after"
```

Kiểm `input-lock.json` trong ba thư mục lượt. Đối chiếu `predictions.jsonl`, `tools.jsonl` và `metrics.json` của hai lượt M4 để tính lại bảng.
