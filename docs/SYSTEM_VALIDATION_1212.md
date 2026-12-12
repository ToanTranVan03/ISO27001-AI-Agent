# Kiểm định hệ thống · 12/12/2026

Nền fbabdec sau bản nguồn29f1c73. Đợt kiểm định đang IN_PROGRESS; không gọi các
phép kiểm dưới đây là nghiệm thu mọi nút hoặc độ chính xác toàn bộ ISO.

## Nhóm1: dữ liệu nguồn khác mẫu ABC

Đã khóa30 tình huống trên ba doanh nghiệp tổng hợp17/29/43 người: đầy đủ,
vi phạm có chứng từ, thiếu, trùng, mâu thuẫn, hết hạn, sai người/kỳ, tổng hợp
khác chi tiết và khắc phục chưa đạt. Đổi ID, phòng ban, kỳ, tên/thứ tự cột,
thứ tự dòng và ngày năm/tháng/ngày có timezone; giữ nguồn XLSX/CSV/JSON gốc.

Trước sửa:30/30 bài kiểm đối tượng không đạt vì header mới không nhận dạng
và ngày có dấu gạch chéo không parse. Không gọi đây là0% khớp nhãn: kết luận
unknown khi không đọc được danh sách có thể tình cờ trùng nhãn thiếu bằng chứng.
Đã thêm alias rõ nghĩa và hỗ trợ ngày year-first không mơ hồ; vẫn từ chối ngày
day/month mơ hồ hoặc thiếu timezone. Giữ kết quả lỗi ở `work/new-company-before.txt`.

Sau sửa:32 bài gồm30 bộ nguồn và hai ca ngày không được tự đoán đạt. Qwen thật
qua Edge/API/LangGraph/PG hoàn tất30 job tại
`work/new-company-real-1212-r2/final.json`, đọc đúng17/29/43 đối tượng, khớp30/30
nhãn thiết kế. Có88 HTTP200; HTTP200 không được dùng làm thước đo đúng.
Tệp và gói trả lời nằm ở `work/iso_acceptance_cad92ca28de1/`.

Đây là **bộ phát triển đã dùng để tìm/sửa parser**, không phải held-out hoặc
chuyên gia. Đo sự khớp của luật hồ sơ đào tạo v1, không xác nhận toàn A.6.3,
ngữ nghĩa AC06 hoặc người thật đã học. Bộ mới độc lập phải giữ riêng.

Đã chuẩn bị thêm layout COSMOS cho hai mã đại diện A.7.4/A.8.19: ID mới, kỳ/
hệ thống mới, header viết cách/chữ hoa, ngày year-first và trang bìa DOCX làm
dịch vị trí; sáu ca unit qua graph đạt. Không có thao tác VM hoặc thiết bị thật.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_new_company_sources.py tests/test_new_domain_sources.py
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_NEW_COMPANY_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/new-company-run --output work/new-company-run/final.json
```

Chỉ bật một cờ nhóm thử trong PowerShell. Lượt đầu runner lỗi che biến thư mục
bằng buffer trước khi có nguồn/job; đã sửa, giữ log `work/new-company-real-1212/`.
Mã gọi mới ghi hash fixture/spec vào manifest; lượt phát triển đầu chưa có hai
hash bổ sung này, không retroactively gán manifest hoặc SHA commit mới.

## Nhóm 2: dấu vết model và hồi quy vai trò

Đã kiểm lại56 lượt chọn trong bản đồ nguồn: đều có báo cáo khớp hash và log
Qwen đúng model trong khoảng started_at–finished_at,55 trace thường/một degraded.
Degraded không mặc nhiên là fallback: A.8.22 có ValidationError ở lần chọn thứ3,
retry lần2 chọn được công cụ; bộ luật hồ sơ luôn chạy, không phải fallback LLM.
Kết quả lịch sử55/56 và18/21 giữ nguyên, kiểm mới A.6.8 đã có3/3 đi qua mapper.

Website: lượt hồi quy sáu nhóm đầu đạt năm. Hai giả định cũ trong bài batch đã được
sửa sau khi mở bản ghi gốc: A.6.2 có quyết định Không áp dụng của vai trò thử nên
không được bắt buộc đi qua EVALUATE; phép thử sửa hash phải tác động bản gốc được
viện dẫn của A.6.1, không phải nguồn không dùng của A.6.2. Không sửa logic nghiệp vụ
hoặc đáp án để qua test. Lượt chạy lại base + orchestration đạt **2/2**, tại
`work/system-batch-recheck-1212-r4/final.json`: giữ batch STOPPED, chạy tiếp bằng
batch mới, 18 kết quả ứng viên từ luật, phiếu chấm thử chưa nộp, nguồn bị đổi hash
giữ lịch sử và chặn chạy mới bằng409. DB thử đã dọn; bảng đợt chính không đổi.
Năm nhóm còn lại đã kiểm luồng nguồn/thẩm định/SoA, khách hàng và tenant, nhân viên,
khắc phục và quản trị tại `work/system-role-acceptance-1212/final.json`. Đây là
phạm vi các ca đã chạy, **chưa phải kiểm mọi nút, bộ lọc hay mọi tổ hợp vai trò**.

[Bảng đủ56 lượt đã đối chiếu](qwen-coverage-audit-1212.json) có job, nguồn, công cụ,
thời gian, lỗi chọn công cụ, số lần gọi model và hash báo cáo. Lệnh kiểm lại:

```powershell
.\.venv\Scripts\python.exe scripts/audit_qwen_control_coverage.py --output work/qwen-coverage-audit.json
.\.venv\Scripts\python.exe scripts/source_validation_metrics.py <proof.json> --output work/metrics.json
.\.venv\Scripts\python.exe scripts/check_disposable.py postgres --output work/postgres-moi
```

Đã chạy mới PostgreSQL **8/8**, không skip, tại
`work/system-validation-postgres-1212/run.log`. Năm test cho audit/metrics đạt:
không suy model từ HTTP200 sai model, không suy model từ trace thiếu biên nhận,
mẫu số rỗng giữ N/A và báo Đạt sai được đếm riêng. Precision/Recall/F1 chỉ dùng
nhãn thiết kế trong proof, không thay nhãn chuyên gia. Lượt A.7.14 bad cũng đã
xác định là invalid_payload rồi retry chọn lại thành công, vẫn degraded;
không có căn cứ gọi đó là chọn công cụ fallback tự động.

AC03/AC06/AC11/AC13 chưa có đầu vào chuyên gia/ISO/VM mới;
giữ11/15 PASS, chuyên gia0/27 và0/2, hoãn bấm giờ Toàn.
