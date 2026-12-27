# Hồ sơ vật lý A.7 · 12/12/2026

Đã bổ sung 13 adapter A.7 ngoài A.7.2, dùng XLSX tài sản, CSV biên bản,
DOCX chính sách và JSON chỉ mục hash. A.7.2 có [luồng quyền/nhật ký và khắc phục riêng](OPERATIONAL_SOURCE_LOOPS_1212.md).
Không yêu cầu nhập `facts`/`record_rows`. Mỗi đối tượng giữ vị trí ô/dòng/đoạn,
nguồn gốc, hash, lý do và đề xuất xử lý. Thiếu biên bản không bị đổi thành vi phạm.

| Control | Thuộc tính được đối chiếu theo hồ sơ |
| --- | --- |
| A.7.1 | Vùng/ranh giới/lối vào trong bảng DOCX; khóa cửa và lỗ hổng vành đai |
| A.7.3 | Biên nhận kiểm tra và cửa ngoài giờ, chính sách tương ứng |
| A.7.4 | Camera có ghi; khoảng video thực tế so với thời lượng chính sách |
| A.7.5 | Biên bản thử PCCC; cảm biến và khoảng nhiệt độ/độ ẩm |
| A.7.6 | Nhật ký khách, người hộ tống, quy tắc chụp ảnh |
| A.7.7 | Giấy nhạy cảm không giám sát và thời gian khóa màn hình |
| A.7.8 | Vị trí tài sản và khóa tủ/rack |
| A.7.9 | Người giữ/biên nhận bàn giao và mã hóa đĩa |
| A.7.10 | Serial/chủ phương tiện và phiên bản chính sách USB |
| A.7.11 | Hồ sơ bảo trì UPS và thử hệ thống làm mát |
| A.7.12 | Đường cáp bảo vệ và biên bản kiểm tra |
| A.7.13 | Hiệu lực hợp đồng và biên nhận bảo trì đúng thời điểm |
| A.7.14 | Biên nhận xóa, phép đo dữ liệu còn lại và biên nhận tiêu hủy |

## Kết quả thực chạy

Nền `c60f138` cộng manifest diff trong `work/physical-source-real-1212/final.json`.
39 job trên 13 control × ba bộ mới (đủ, sai lệch, thiếu), ba tài sản/bộ:
39/39 đi qua mapper và khớp nhãn thiết kế. Đây là đáp án thử nghiên cứu, không
phải nhãn chuyên gia hoặc độ đúng toàn văn ISO. Có 118 phản hồi Ollama HTTP200;
38 lượt `REACT_TRACE`, một lượt A.7.14 sai lệch là `REACT_DEGRADED_MODEL_ERROR`.
Giữ nguyên lỗi model và kết quả lần đầu. Qwen chọn công cụ; reader trích nguồn;
adapter/luật đối chiếu trường; VERIFY kiểm tổng số và viện dẫn.

React tải tệp thật, mở từng đối tượng, reload và tải PDF/Excel mỗi lượt.
Hậu kiểm PostgreSQL xác nhận nguồn viện dẫn của 39 lượt. Đợt chính không đổi.
[Tóm tắt mã lượt](../physical-source-summary-1212.json).

- [A.7.4 đủ hồ sơ](http://127.0.0.1:50689/#view=scope56&assessment=5a802749-7c13-4bc4-bf50-4760f09c16aa&control=A.7.4&job=18962598-debb-467a-9162-e0fa7b204392).
- [A.7.14 sai lệch, có lỗi model](http://127.0.0.1:50689/#view=scope56&assessment=4c2ae3c7-29da-43bb-b409-89b93ffa3f5d&control=A.7.14&job=36ccefa7-81c8-484f-a06e-31b3b3976145).

Đây là hồ sơ kiểm tra **mô phỏng**, chưa xác nhận cửa/camera/PCCC hay tiêu hủy
ngoài hiện trường. Không thi hành thao tác vật lý, không nâng AC11 hoặc SoA đợt chính.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_physical_sources.py
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_PHYSICAL_SOURCE_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/physical-new --output work/physical-new/final.json
```

Mở lại DB thử còn lưu, không gọi model hoặc tạo lại dữ liệu:
`python run_isolated_acceptance.py --resume-record-matrix work/physical-source-real-1212/final.json`.
