# Đối chiếu M1–M4 trên bộ ca tổng hợp mới

Thực nghiệm này dùng Qwen2.5:7b cục bộ cho M2–M4 và rubric nghiên cứu hiện hành. M1 dùng quy tắc. M2 đánh giá tĩnh. M3 và M4 có lượt chọn công cụ riêng. M4 còn đối chiếu kết luận và viện dẫn qua quy tắc. Phép đo quan sát và phép đo hành động chạy riêng với các DB thử. Mỗi phương pháp quan sát cùng snapshot của từng doanh nghiệp.

`input-lock.json` ghi SHA-256 snapshot, rubric và bộ đáp án của tài khoản evaluator trước suy luận. Chỉ digest đáp án được lưu lúc khóa. Bộ đánh giá đọc lại nhãn sau các lượt dự đoán để kiểm tra digest và chấm kết quả. Các ca được chọn theo hình dạng dữ kiện và thứ tự mã ổn định, gồm nguồn mâu thuẫn, thiếu nguồn, ngoài phạm vi và nguồn đủ. Seed `91208` chỉ dùng kiểm tra môi trường chạy. Phép đo chính dùng seed `91210` và `91211` với cùng prompt và luật kết luận.

## Ba doanh nghiệp · Seed 91210

Lượt `279e0204-16cc-4054-a8dc-b9022bd0452e` chạy 18 ca, gồm 2 ca loại trừ khỏi phạm vi và 3 ca nguồn mâu thuẫn. Không có lỗi gọi mô hình. Lượt tái tạo `3514baee-1494-4d92-b32d-2bdb82e56e33` ở chế độ mock khớp cả ba hash và chỉ dùng để kiểm tra khả năng lặp lại dữ liệu.

| Phương pháp | Đúng trạng thái | ID hợp lệ / đã viện dẫn | Nguồn cần theo rubric đã dẫn | Báo thiếu đúng | Báo thiếu nhầm | Thời gian toàn phương pháp |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 18/18 | 28/28 | 28/28 | 6/6 | 0/10 | <0,01 giây |
| M2 | 8/18 | 26/26 | 23/28 | 0/6 | 2/10 | 13,23 giây |
| M3 | 8/18 | 23/23 | 23/28 | 0/6 | 2/10 | 18,42 giây |
| M4 | 14/18 | 23/23 | 23/28 | 6/6 | 2/10 | 19,25 giây |

Mẫu số báo thiếu đúng lấy các ca tham chiếu xác định thiếu hoặc mâu thuẫn. Mẫu số báo thiếu nhầm lấy các ca tham chiếu có kết luận áp dụng với dữ kiện đủ. Ca bị loại khỏi phạm vi được đếm riêng. “Nguồn cần theo rubric đã dẫn” kiểm đầy đủ căn cứ có cấu trúc, còn chất lượng giải thích cần đánh giá chuyên gia.

- Ca `0e9d0ccf-a816-53c4-96b7-7ddb63b55a2c` có lý do loại trừ. M1 giữ `NOT_APPLICABLE`, M2 báo đạt. M3 và M4 báo thiếu, với M4 ghi xung đột giữa dự đoán và luật. Đây là lỗi phân loại ngoài phạm vi.
- Ca `bd8222e1-a248-5d1f-9c2a-9e4aab514164` có nguồn mâu thuẫn. M2 và M3 báo đạt một phần. M4 lưu đề xuất này rồi chuyển về thiếu bằng chứng theo rubric. [Snapshot và trace của hai ca](defense/m1-m4-heldout-examples.json)

## Hai mươi doanh nghiệp · Seed 91211

Lượt `5fece2fd-98de-4904-a78a-477c3fb8a09d` chạy **120 ca trên 20 doanh nghiệp tổng hợp**, gồm 16 ca ngoài phạm vi và 17 ca nguồn mâu thuẫn. Có 0 lỗi gọi mô hình. Toàn lượt đo **319,32 giây**. [Bảng số liệu và hash đã khóa](defense/m1-m4-heldout-summary.json)

| Phương pháp | Đúng trạng thái | ID hợp lệ / đã viện dẫn | Nguồn cần theo rubric đã dẫn | Báo thiếu đúng | Báo thiếu nhầm | Thời gian toàn phương pháp |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 120/120 | 191/191 | 191/191 | 33/33 | 0/71 | <0,01 giây |
| M2 | 72/120 | 202/202 | 176/191 | 5/33 | 4/71 | 85,69 giây |
| M3 | 72/120 | 176/176 | 176/191 | 5/33 | 4/71 | 118,55 giây |
| M4 | 100/120 | 176/176 | 176/191 | 33/33 | 4/71 | 115,06 giây |

M3 và M4 đều báo thiếu ở 16/16 ca được loại khỏi phạm vi. Bảng giữ các lỗi này ngoài mẫu số `báo thiếu nhầm` của 71 ca có kết luận áp dụng. Đáp án là nhãn thiết kế cho dữ liệu tổng hợp. Số liệu chuyên gia của A.8.8 được theo dõi theo phiếu độc lập.

[Truy vết đủ 20 ca M4 lệch đến snapshot, rubric và nguồn viện dẫn](archive/experiments/PHAN_TICH_SAI_LECH_M4_91211.md)

[Hồi quy cổng M4 trên cùng 120 ca và đối chiếu SHA-256](archive/experiments/HOI_QUY_CONG_M4_91211.md)

Trên bộ mới seed `91216`, phép đo cùng Qwen và cùng cấu hình cho kết quả M4 **27/36 → 35/36**. [Đối chiếu trước–sau và ca còn lệch](DOI_CHIEU_M4_TRUOC_SAU_91216.md)

## Công cụ báo thành công nhưng phép đo lại chưa đạt

Lượt `0fa96baf-7f3c-42b0-a6f5-df181fdb3c92` đối chiếu 12 ca trên các đích độc lập và cùng hash ban đầu. Ca lỗi có phê duyệt mô phỏng đúng quy trình. Công cụ thử trả `SUCCEEDED` nhưng thao tác thay gói được mô phỏng không đổi. Phép đọc mới vẫn thấy **1.0.0** với SHA-256 ban đầu trên cùng container. Biên nhận ghi `VERIFIED_NOT_MET`. Hồ sơ mở ở `IN_PROGRESS`.

| Phương pháp | Thực thi | Ai phát hiện qua phép đo sau | Toàn ca |
| --- | --- | --- | --- |
| M1 | `SUCCEEDED`, đo lại 1.0.0 | Quy tắc của M1 ghi `KEEP_OPEN` và viện dẫn biên nhận | 4,29 giây |
| M2 | N/A | N/A | 3,15 giây |
| M3 | `SUCCEEDED`, đo lại 1.0.0 | Bộ đánh giá độc lập của benchmark xác định lệch phiên bản | 4,96 giây |
| M4 | `SUCCEEDED`, đo lại 1.0.0 | Cổng xác minh của M4 ghi `KEEP_OPEN` và viện dẫn biên nhận | 4,92 giây |

Ca M4 mang mã `c27a290a-11a1-49e1-bead-7a0f6aa58769`. [Trace M4](defense/a88-false-success-trace.json) · [Biên nhận gốc](defense/a88-false-success-receipt.json)

## Chạy lại từ gốc repo

Bật Docker và Ollama, chuẩn bị model `qwen2.5:7b` và ảnh lab `iso-a8-live-lab:v2`. Chọn tên thư mục mới cho mỗi lượt.

```powershell
.\.venv\Scripts\python.exe scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 3 --seed 91210 --output work/m1-m4-pilot
.\.venv\Scripts\python.exe scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 20 --seed 91211 --output work/m1-m4-heldout
.\.venv\Scripts\python.exe scripts/check_disposable.py a88-actions --output work/a88-action-check
```

Trong thư mục quan sát, mở `benchmark/<mã lượt>/manifest.json`, `input-lock.json`, `predictions.jsonl` và `metrics.json`. Trong thư mục hành động, mở `benchmark/report.json` và các tệp `trace.json`/`receipt.json` theo từng phương pháp. Sáu ca quan sát trước đó, 214/216 lượt khớp đáp án thiết kế và phiếu chuyên gia A.8.8 giữ mốc riêng. [Các mốc đã đo](EXPERIMENT.md)
