# A.7.2 và A.8.13 · nguồn gốc đến khắc phục và SoA

Nền `9690099` cộng diff được niêm phong theo hash trong
`work/operational-source-loops-1212/final.json`. Cả hai đợt là **lab tổng hợp**,
tách DB đợt chính. Bốn lượt Agent/Qwen thật, 12 phản hồi Ollama HTTP 200; nguồn
CSV/JSON/tệp dữ liệu gốc, không yêu cầu nộp sẵn `facts` hoặc `record_rows`.

| Ca | Trước | Thao tác sau phê duyệt thử | Sau | Giới hạn |
| --- | --- | --- | --- | --- |
| A.7.2 | Hai thẻ: một đúng quyền, một ngoài danh mục; có nhật ký nên tổng hợp Một phần | Vai trò vận hành thử nộp bản kê thu hồi thẻ ngoài phạm vi và nhật ký từ chối mới; policy mới liên kết phiên bản cũ | Hai đối tượng đáp ứng phép đối chiếu; người xác minh thử thẩm định/đóng hành động tiêu chí quyền | CSV mô phỏng; không kết nối hoặc thao tác cửa vật lý |
| A.8.13 | Bytes bản sao khớp seal, bytes khôi phục khác; tổng hợp Một phần | Khôi phục `/trial/backup` sang `/trial/restored`, đọc lại trên cùng container mới cô lập mạng | Bytes khôi phục khớp bản sao; người xác minh thử thẩm định/đóng hành động restore | Một tệp thử UTF-8, không xác nhận hệ thống sao lưu vận hành |

## Mở trên Edge

- [A.7.2 sau xử lý](http://127.0.0.1:51659/#view=scope56&assessment=63c61ee6-1c95-4d59-bdf0-b5501cdbd3f7&control=A.7.2&job=3bb9f162-bb95-47a2-8af2-d79c61e0d40a).
- [A.8.13 sau khôi phục](http://127.0.0.1:51659/#view=scope56&assessment=b0f3c106-787c-4a6f-850c-7e69f7c240c9&control=A.8.13&job=c4b88b8b-957d-4ee9-8050-6c55deb68f55).

Mở báo cáo lượt → từng đối tượng → nguồn và vị trí. Mở Tư vấn & khắc phục để
xem baseline, người duyệt, người thực hiện và lịch sử xác minh. Mở Quản lý nguồn,
tiêu chí và hồ sơ bàn giao → Xuất SoA JSON: dòng tương ứng truy được nguồn,
thẩm định hiện hành và quyết định áp dụng của admin thử. SoA toàn bộ vẫn dự thảo.
Link là dịch vụ loopback giữ trên máy nghiệm thu, không phải dịch vụ công khai.

Trong `work/operational-source-loops-1212/` có PDF/Excel đánh giá từng đối tượng,
PDF/Excel khắc phục và JSON SoA của hai ca. Đã tải trên Edge, reload, kiểm 7 trường
truy vết ở A.7.2 và 5 trường ở A.8.13: mã phát hiện, người duyệt/làm/xác minh và
nguồn mới. Cùng bản ghi PostgreSQL được mở lại, không ghép từ hai hồ sơ khác nhau.

## Căn cứ A.8.13

Container thử `6aea9edc1de4`, bản sao `2b9eb8f1-c44b-41e1-a350-d0631add63e6`.
Hash **nội dung** bản sao:
`0e50e610aef7744d6a9bf2231547ed9b8766f74971e6c22b426d7c0d4d7bad67`.
Trước xử lý, nội dung khôi phục có hash
`5997e334b488618a4f31f0ee7a887c932f3bf02e82ed4a44764cc35c3b6097cf`;
sau khôi phục hash bằng bản sao. Hai phép đo cùng container, backup ID và object.
Hash tài liệu JSON dùng nhận diện biên nhận, không thay hash bytes dữ liệu.
Container thử đã được dọn; nguồn và biên nhận trước/sau giữ nguyên tại
`work/iso_acceptance_cca9d7cbf26a/A.8.13/`.

Reader/mapper kiểm tên liên kết tệp và hash, tài sản/đối tượng/bản sao, thời gian;
thiếu tệp khôi phục không được lấy tệp backup có hash trùng để coi là đã đo lại.
Khôi phục mới dùng thời điểm mới, không xóa lần sai trước. Nguồn không ánh xạ,
sai đích/đợt, thời điểm tương lai hoặc mâu thuẫn giữ Chưa đủ bằng chứng.

## Vai trò và nhãn mô phỏng

Qwen chọn công cụ; mapper đọc tọa độ/hash, luật nghiên cứu đánh giá;
VERIFY kiểm tổng số, định danh và viện dẫn. Vai trò thử riêng nộp, duyệt,
thực hiện và xác minh, không giả danh người xác minh chính thức.
Mọi nguồn của campaign `synthetic_development` giữ cờ mô phỏng ở DB, kể cả CSV.
Chỉ campaign thử được backend xác nhận mới gắn được upload mô phỏng vào hành
động thử; preset `lab://` vẫn bị chặn, không mở lối gắn preset vào hồ sơ thật.

Đã chạy hồi quy A.6.3 sau thay đổi nhãn nguồn: bảy ca và lượt bổ sung đạt,
24 HTTP 200; biên nhận `work/training-source-synthetic-regression-1212/final.json`.
Giữ AC06/chuyên gia, A.8.8/zlib1g và SoA đợt chính theo bản ghi cũ.

## Chạy lại

Docker cần có image lab đã được phép dùng `iso-a8-live-lab:v2`; Ollama có
`qwen2.5:7b`, cài môi trường theo README và build frontend trước.

```powershell
$env:ISO_OPERATIONAL_SOURCE_TRIAL='1'
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
Remove-Item Env:ISO_TRAINING_SOURCE_TRIAL -ErrorAction SilentlyContinue
Remove-Item Env:ISO_REAL_CONTROL_BATCH -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/operational-new --output work/operational-new/final.json
```

Driver Docker chỉ dùng lệnh cố định, tạo đích mới `network none`, rootfs chỉ đọc
và `/trial` tmpfs. Lệnh khôi phục trong test được gọi sau sự kiện duyệt/giao việc;
đây là bộ điều khiển nghiệm thu, không phải công cụ shell do model sinh.
Mã còn hỗ trợ hồ sơ cũ không có schema mới bằng nhánh đánh giá cũ.

Kiểm bản bàn giao: **1.077 Python đạt**, tám PostgreSQL skip ở lệnh mặc định;
Ruff/mypy và frontend lint/build đạt. Lượt Edge dùng PostgreSQL thật của DB thử,
đối chiếu nguồn từ evaluations; không coi tám bài skip là tám bài đã chạy mới.
Quyết định loại trừ được lưu đúng quyền vẫn ưu tiên trước mapper nguồn mới.
