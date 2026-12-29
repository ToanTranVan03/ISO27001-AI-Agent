# Runner tuần tự Qwen · 56 profile · 12/12/2026

[Bảng kết quả từng mã, mã lượt và hash báo cáo](../control-batch-summary-1212.json).
Nền `f8e7852` cộng diff runner có manifest SHA trong
`work/control-batch-real-1212/final.json`.

Đã gọi đường API ứng dụng → LangGraph/ReAct → Ollama `qwen2.5:7b`
trên DB tổng hợp riêng. **56/56 job hoàn tất, 0 chưa chạy**; 52 có trace ReAct
thông thường, bốn có dấu vết lỗi model/đầu ra không dùng được
(A.6.3, A.6.6, A.8.5, A.8.30). Có **170 phản hồi HTTP 200**;
HTTP 200 không có nghĩa nội dung trả lời hợp lệ.
Khoảng thời gian từ job đầu bắt đầu đến job cuối kết thúc: **272,99 giây**.

**55/56** khớp nhãn mong đợi của phép smoke hồ sơ cấu trúc. A.6.8 chọn `finish`
ở bước đầu, chưa đọc nguồn; báo cáo giữ Chưa đủ bằng chứng và không viện dẫn.
Không ép đọc, đổi rubric hoặc thay đáp án để đạt 56/56. Bộ này dùng dữ liệu
`facts` được dựng từ hợp đồng luật để kiểm đường chạy, **không phải benchmark
độc lập, ánh xạ tài liệu gốc cho 56 control hoặc độ chính xác ISO**. A.6.3 đọc
XLSX/CSV gốc được nghiệm thu riêng trong biên bản tương ứng.

## Checkpoint, resume và lỗi được sửa

`scripts/run_control_batch.py` khóa manifest theo hash, nối đúng assessment và
tập nguồn; ghi job ngay sau tạo, giữ job đang chạy khi timeout. Retry tối đa ba
lần theo cấu hình, không tự POST lại khi không biết yêu cầu trước đã tới server
hay chưa. Job hoàn tất được mở và kiểm lại hash, không gọi model lại.
Đã chạy resume trên checkpoint 56 job, hash log Ollama giữ nguyên.

Lượt đầu Playwright đã mở ba báo cáo và reload thành công. **Hậu kiểm phụ của
runner bị KeyError** vì giả định mọi báo cáo có một mã viện dẫn; DB thử đó đã
được dọn theo quy trình khi hậu kiểm lỗi. Các 56 JSON, checkpoint và phản hồi
đầu vẫn được giữ nguyên tại `work/iso_acceptance_e2f0c3672ee1/`.
Không gọi biên nhận `final.json` lượt đầu là nghiệm thu toàn bộ PASS.

Đã sửa hậu kiểm để so chính xác **cả danh sách viện dẫn rỗng**, phân biệt nguồn
đầu vào với nguồn thực sự được dùng. Sửa script Edge để báo cáo chưa đọc nguồn
không bắt buộc có bảng đối chiếu. Một lượt hồi quy **ba control mới** trên DB
thử riêng đã đạt Edge/PostgreSQL, có tám HTTP 200; kết quả ở
`work/control-batch-postcheck-1212-r2/final.json`. Không dùng lượt hồi quy này để
thay số 55/56 của lần đầu.

[Mở A.6.8 trong lượt hồi quy](http://127.0.0.1:50796/#view=scope56&assessment=21c1d373-2ea1-4aff-8b1f-7176a5f0cc88&control=A.6.8&job=fdc64a4e-296c-4292-abe2-ed98a53508bc).
Link dùng DB thử trên máy nghiệm thu, không phải website công khai.

## Chạy từ gốc repo

```powershell
$env:ISO_REAL_CONTROL_BATCH='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/batch-new --output work/batch-new/final.json
```

`ISO_RECORD_CONTROLS='A.6.8,A.7.2,A.8.13'` giới hạn lượt hồi quy; không ghi ba
control thành 56. Trước lượt mới phải bỏ `ISO_TRAINING_SOURCE_TRIAL` nếu đã đặt.
Để tiếp tục checkpoint còn job trên server lab đang giữ, dùng token của chính
tài khoản/đợt qua biến môi trường `ISO_BATCH_TOKEN`, không ghi token vào lệnh mẫu:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.run_control_batch --manifest work/THU_MUC_LUOT/batch-manifest.json --checkpoint work/THU_MUC_LUOT/batch-checkpoint.json
```

Mười hai test kiểm resume/retry, nguồn đổi, hash sửa, POST không rõ kết quả,
đích ngoài loopback và viện dẫn rỗng. Dữ liệu chi tiết, token và raw response
ngoài Git; chỉ tổng hợp từng control được công khai. AC, nhãn chuyên gia và SoA
đợt chính không thay đổi.
