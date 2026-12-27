# A.6.3 · khóa học và bài kiểm tra gốc · 12/12/2026

Nối tiếp [hồ sơ đào tạo v1](A63_RAW_SOURCE_ACCEPTANCE_1212.md), không sửa nhãn,
nguồn hoặc kết luận lịch sử. `training-policy-v2` thêm sổ bộ đề có hash liên kết
DOCX câu hỏi và CSV bài làm. Vẫn đọc danh sách XLSX và chứng từ CSV theo nhân
viên/hệ thống/kỳ. Không nhập `facts` hoặc `record_rows`.

Hai tiêu chí catalog được tách: hoàn thành đào tạo theo chính sách và có bài
kiểm tra nhận thức gốc. Có điểm tổng hợp không thay bộ đề/bài làm. Bỏ trống,
trùng, sai mã câu/nhân viên/kỳ hoặc sai hash giữ Chưa đủ bằng chứng; không suy
người chưa có chứng từ thành người chưa hoàn thành. Đây là **đối chiếu hồ sơ**,
không chấm chất lượng ngữ nghĩa câu trả lời hay thay nhãn chuyên gia AC06.

## Kết quả thực chạy

`work/training-awareness-closure-1212/final.json`: nền `936bfd6` cộng manifest diff,
DB thử mới, Qwen `qwen2.5:7b` qua React/FastAPI/LangGraph/PostgreSQL.

| Bộ nguồn | Kết quả quan sát |
| --- | --- |
| Đủ50 chứng từ, bộ đề DOCX và150 dòng trả lời | Hai tiêu chí Đạt theo nguồn thử |
| Một câu trả lời trống | Đúng một người Chưa đủ bằng chứng; không suy thành nhãn absent/nghĩa sai |
| Thiếu ba chứng từ đào tạo, vẫn có đủ bài làm | 47 hồ sơ hợp lệ, ba người thiếu chứng từ |
| Bổ sung đúng ba chứng từ trên cùng đợt | 50/50 hợp lệ, hai tiêu chí Đạt; vai trò thử xác minh và đóng hành động tiêu chí0 |

Bốn job, 12 phản hồi Ollama HTTP200; ba ca ban đầu và một lần đánh giá lại đều
đi qua mapper. Qwen chọn công cụ, reader giữ vị trí; luật đối chiếu hồ sơ, VERIFY
kiểm viện dẫn/tổng số. Không nhận đây là Qwen tự chấm ngữ nghĩa 150 câu trả lời.

Chu trình có baseline bất biến, phân công/phê duyệt, operator nộp nguồn mới,
verifier riêng lưu thẩm định có viện dẫn rồi CLOSED, admin ghi áp dụng riêng.
SoA xuất ra truy được hai vai trò khác nhau; toàn SoA vẫn DRAFT_NOT_APPROVED.
Đợt chính và thống kê chuyên gia không đổi. [Mã lượt và tóm tắt](../training-awareness-summary-1212.json).

- [Sau bổ sung ·50 người](http://127.0.0.1:52433/#view=scope56&assessment=7254d150-882e-4566-b75d-dab6fcc4523c&control=A.6.3&job=58a2ffe6-c795-4d78-96a0-f74cda9d8fb8).
- [Trước bổ sung ·47 người](http://127.0.0.1:52433/#view=scope56&assessment=7254d150-882e-4566-b75d-dab6fcc4523c&control=A.6.3&job=d9a3be3e-a947-4cf2-bd1e-0637eb20811f).
- [Một câu trả lời trống](http://127.0.0.1:52433/#view=scope56&assessment=ed781d1b-77c1-4fc1-a9e7-beec8831b431&control=A.6.3&job=9a22ef9d-378a-4f80-a80d-72b11fc402df).

Edge mở lại sau refresh, tải đề DOCX đúng hash, tải JSON/PDF/Excel và SoA. Đã
đối chiếu50 mã/nguồn/trường từng tiêu chí trong tài liệu tải, người thẩm định
và người quyết định áp dụng khác nhau. Tệp ở `work/training-awareness-closure-1212/`:
`training-after-report.json/.pdf/.xlsx`, `training-repaired-soa.json` và
`edge-export-check.json`. Bản gốc/dữ liệu thử/thông tin truy cập giữ ngoài Git.

## Lỗi đã sửa và bảo vệ dữ liệu

Lần đầu lưu CSV150 dòng bị từ chối dù văn bản19KB: bộ nhận dạng hồ sơ cũ tính
cả tọa độ reader vào giới hạn100000 ký tự. Giữ log lỗi tại
`work/training-awareness-real-1212/`, không xóa bớt câu để vượt kiểm tra.
Tách giới hạn: nội dung100000, tọa độ400000, envelope512000; gói luật cũ quá
100000 hoặc văn bản thô quá giới hạn vẫn bị chặn. Tệp gốc tối đa15MB không đổi.
Đồng thời tách bảng DOCX theo table ID và giữ cờ mô phỏng khai báo ở JSON mới;
cờfalse không xóa nhãn mô phỏng của đợt thử phía server.

Lượt kiểm ba ca sau sửa ở `work/training-awareness-real-1212-r2/` được giữ riêng.
Biên nhận chính trên là lượt mới chạy lại runner đầy đủ có khắc phục, không
thay số liệu hoặc SHA của các lượt trước. Kiểm hiện tại:1290 Python đạt,
tám PostgreSQL skip mặc định; lần chạy riêng8/8 tại `work/technical-source-postgres-1212/`;
28 JavaScript, lint/build/Ruff/mypy đạt. AC06/AC13 vẫn thiếu phiếu chuyên gia.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_training_sources.py tests/test_training_awareness.py tests/test_source_intake.py tests/test_assessment_export.py
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_TRAINING_AWARENESS_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/awareness-new --output work/awareness-new/final.json
```

Lệnh tự tạo tệp và DB thử, không phụ thuộc fixture riêng ở `work/` cũ.
Mở lại DB còn lưu bằng `--resume-record-matrix work/training-awareness-closure-1212/final.json`;
không gọi model hoặc tạo lại dữ liệu khi chỉ mở lại.
