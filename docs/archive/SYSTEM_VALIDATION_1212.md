# Kiểm định hệ thống · 12/12/2026

Nền fbabdec sau bản nguồn29f1c73. Các nhóm dưới đây đã chạy và bàn giao theo phạm
vi ghi rõ; không gọi các phép kiểm là nghiệm thu mọi nút hoặc độ chính xác toàn bộ ISO.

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

Lượt cuối chạy lại chung cả sáu nhóm **6/6 đạt**, không còn assertion lỗi, tại
`work/system-role-final-1212/final.json` và `browser.log` (3,2 phút bộ kiểm, không
phải thời lượng Toàn diễn tập). Có11 tài khoản thử; DB thử đã dọn, đợt chính không
đổi, khắc phục mở lại được sau khởi động API. Batch gọi Ollama;18 ứng viên vẫn là
luật, không gán nhãn model. Cả hai kết quả đầu lỗi và lần sửa đều được giữ.

[Bảng đủ56 lượt đã đối chiếu](../qwen-coverage-audit-1212.json) có job, nguồn, công cụ,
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

## Nhóm 3: doanh nghiệp mới sau khi cố định parser

Giữ riêng bộ phát triển17/29/43 người và bộ mới23/41/57 người. Bộ mới thay ID,
đơn vị, bộ phận, vị trí dòng, header, ngày và số người; vẫn dùng schema hồ sơ đã
công bố và cùng10 loại tình huống. Đây là kiểm tra giá trị/layout mới, **không
phải tập nghiệp vụ hoặc nhãn chuyên gia độc lập hoàn toàn**. Đáp án nằm trong tệp
khóa trước job đầu, không nộp cùng nguồn cho Agent. COSMOS A.7.4/A.8.19 đổi mã
tài sản, kỳ, hệ thống, tiêu đề cột và vị trí DOCX; mỗi mã có đủ/vi phạm/thiếu nguồn.

[Kết quả36 ca và từng mã lượt](../new-company-validation-1212.json) giữ SHA đầu vào mã,
hash báo cáo, nguồn, URL, kết luận, thời gian và số gọi model. A.6 chạy tại nền
24ec51b; A.7/A.8 tại fa45d3b, cùng hash mã đánh giá. Không gán các lượt này về SHA
bàn giao tài liệu sau cùng.

| Nhóm | Mã thực đo | Khớp nhãn/ca | Gọi model/chọn công cụ | Tổng giây trong job | Degraded |
| --- | --- | --- | --- | --- | --- |
| A.6 | A.6.3 | 30/30 | 90/90 | 116,079875 | 0/30 |
| A.7 | A.7.4 | 3/3 | 9/9 | 11,006404 | 0/3 |
| A.8 | A.8.19 | 3/3 | 9/9 | 11,745660 | 0/3 |
| Tổng | 3 control | 36/36 | 108/108 | 138,831939 | 0/36 |

Các lượt mới dùng đủ ba công cụ trước VERIFY, không có lần quay lại sau VERIFY;
không tự gọi đây là minh chứng mới cho nhánh quay lại. Trace lịch sử hai lượt cùng
SHA trong trang bảo vệ vẫn là căn cứ riêng cho nhánh đó. Không có tool fallback
tự động ở36 ca. HTTP200 xác nhận provider trả lời, không xác nhận nhãn đúng.

Nhãn thiết kế có5 Đạt,8 Đạt một phần và23 Chưa đủ bằng chứng. Precision/Recall/F1
của ba nhóm có mẫu đều1,0; Không đạt và Không áp dụng có mẫu số0 nên N/A. Phát hiện
thiếu đúng23/23; Đạt sai0/5 đầu ra Đạt, FPR Đạt0/31 trường hợp tham chiếu khác Đạt.
Không đạt sai bằng0; FPR lớp Không đạt0/36 nhưng Recall/Precision/F1 của lớp này
không xác định, không ghi100%. Mỗi nhóm và confusion counts ở JSON.
Đây là kết quả luật ghép hồ sơ sau khi Qwen chọn đọc, **không phải Qwen tự suy luận
đúng100% mọi điều khoản ISO**.

Một lượt thử bị mở trùng khi nối lại phiên, tại DB thử `iso_acceptance_e1b4244792a2`;
đã dừng cây tiến trình thứ hai, giữ tệp riêng, không đưa vào36 ca. Lượt đầu được
giữ nguyên. Thời gian trên là quan sát thực tế, có đoạn chịu tải đồng thời; không
dùng để so sánh tốc độ model hoặc chuyên gia. Không chạy lại để chọn kết quả đẹp.

PDF/Excel được tải, mở đọc nội dung và đối chiếu từng job; reload vẫn mở đúng báo
cáo và nguồn; runner đối chiếu sourceIDs với PostgreSQL. Các biên nhận:
`work/new-company-heldout-1212/final.json`,
`work/cosmos-physical-heldout-1212/final.json`,
`work/cosmos-technical-heldout-1212/final.json`. Ba DB lab giữ riêng; bảng đợt chính
không đổi. Tên `repair_still_failed` trong bộ mới là **trạng thái chứng từ sau
khắc phục còn điểm thấp**, không có nghĩa runner này đã thực hiện hành động đào tạo.

```powershell
# Tạo36-ca tổng hợp từ ba biên nhận đã chạy, không gọi model lại
.\.venv\Scripts\python.exe -m scripts.summarize_source_validation --receipt work/new-company-heldout-1212/final.json --receipt work/cosmos-physical-heldout-1212/final.json --receipt work/cosmos-technical-heldout-1212/final.json --output work/metrics-new-company.json
# Đổi thư mục mới khi chạy lại. Chỉ bật một nhóm nguồn trong PowerShell mới.
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_NEW_COMPANY_TRIAL='1'
$env:ISO_NEW_COMPANY_SIZES='23,41,57'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/orion-moi --output work/orion-moi/final.json
```

Đổi sang COSMOS trong PowerShell mới: đặt `ISO_NEW_DOMAIN_TRIAL=1`,
`ISO_PHYSICAL_SOURCE_TRIAL=1`, `ISO_PHYSICAL_CONTROLS=A.7.4`; hoặc
`ISO_TECHNICAL_SOURCE_TRIAL=1`, `ISO_TECHNICAL_CONTROLS=A.8.19`. Giữ model và lệnh
runner như trên, dùng thư mục đầu ra mới. Cần Docker, PostgreSQL lab, Ollama/model,
Edge và phụ thuộc README; không cần thư mục nguồn riêng của người điều phối.

## Giới hạn nghiệm thu còn giữ

Ba chu trình nguồn A.6.3/A.7.2/A.8.13 giữ biên nhận trước–sau đã chạy và vai trò
thử, không thực hiện lại thao tác Docker để thay lịch sử. A.6.3 đã chỉ ra47/50
người có hồ sơ rồi bổ sung ba bộ chứng từ; điều đó không làm thay bài kiểm tra
của người thật. A.7.2 so nhật ký vùng với quyền, A.8.13 so nội dung bytes bản
sao/khôi phục trên lab. Luồng khắc phục hiện tại kiểm việc nộp bằng chứng, từ chối,
đánh giá lại và người xác minh; không suy tool success thành control Đạt. Chưa
chạy mới mọi tổ hợp thành công/thất bại/một phần cho từng control trong ba mã.

Nguồn chưa nhận dạng, PDF quét thiếu OCR, tài liệu tự do ngoài schema vẫn cần
thẩm định.56 adapter không tương đương56 phép đo endpoint hoặc kiểm vật lý.
AC06 có model đối chiếu và kiểm ngữ nghĩa nhưng chưa có chuyên gia0/27; AC13 có
benchmark/đo hành động/model đối chiếu nhưng nhãn chuyên gia A.8.8 vẫn0/2. Hai điều
kiện này trong checklist nhóm không bị thay bằng điểm khớp nhãn thiết kế. AC03 có
metadata/ma trận, thiếu quyền dùng nội dung chuẩn và rà chuyên gia; AC11 thiếu
đích VM/snapshot/quyền/thao tác được duyệt. Tên thiết bị/model thầy chưa nói rõ
không được ghi là đã xác nhận. Không có phiếu thật mới trong hai hộp nhận đã đọc.

Kiểm style rộng thêm cả kho `tests` phát hiện1.473 lỗi định dạng/import cũ. Không
format hàng loạt ngoài phạm vi. Các lệnh Ruff đúng CI (`check . --select F63,F7,F82`
và `check src migrations ui`) đạt; các script/test mới cũng đạt Ruff đầy đủ.
Mypy đúng CI38 tệp đạt. Không gọi toàn repository đã sạch style.

## Kiểm chốt và trạng thái bàn giao

Python **1.343 đạt/8 PostgreSQL skip mặc định** tại
`work/system-validation-python-final-1212.txt`; DB thử riêng **8/8**, JavaScript
**28/28**, lint/build và Ruff/mypy đúng phạm vi CI đạt.40 bài nguồn mới/tổng hợp
đạt; phép thử summary chặn nhận báo cáo sai assessment và lượt chạy không đạt.
Không sửa ba tệp cá nhân, nhật ký riêng hoặc hai ZIP chấm mù.

Đã push riêng parser `24ec51b` ([CI đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48972283768))
và audit/vai trò `fa45d3b` ([CI đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48973243160)).
SHA/CI nhóm tổng hợp này báo theo workflow thực tế sau commit, không tự gán CI
của nhóm trước. Checklist vẫn11/15; triển khai thêm có kiểm chứng không tự làm
mất các điều kiện chuyên gia, quyền ISO, VM và quyết định của người có thẩm quyền.
