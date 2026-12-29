# Bàn giao sản phẩm · 12/12/2026

Nền đầu phiên `7843ca8`; các thay đổi được tách theo chức năng và kiểm CI đúng
SHA. Đây là nguyên mẫu nghiên cứu có dữ liệu tổng hợp và lab; **11/15 PASS**
checklist, không phải tỷ lệ doanh nghiệp tuân thủ hay chứng nhận ISO. Không chạy
lại benchmark lớn và không ghi thời lượng diễn tập của Toàn.

## 1. Trước và sau

| Hạng mục | Trước | Kết quả mới / giới hạn |
| --- | --- | --- |
| OCR | PDF có chữ; scan/ảnh chưa có đường đọc dùng được | PDF scan, PNG/JPEG VI/EN, xoay, vị trí/confidence; bản đọc cần xác nhận, trang mờ không tự đạt |
| Bảng ngoài mẫu | Alias và schema nhận dạng được; tiêu đề lệch/mơ hồ khó dùng | Nhiều sheet/bảng, tiêu đề lệch, dòng trống/lặp; đề xuất Qwen chỉ tên cột và người dùng xác nhận gắn SHA/actor |
| Dashboard | Thiếu nhóm Không áp dụng và kết quả cần đánh giá lại | Tám nhóm trạng thái, bộ đếm từ đợt API, tìm không dấu/lọc; không cộng kết quả cũ thành kết luận hiện hành |
| Responsive | Bảng627px đẩy rộng trang390px, padding header cố định | Cuộn riêng bảng, đo chiều cao header; Edge390/768/1366 không tràn |
| Mã nhân viên | Link chỉ nhận EMP-999 | ID chữ/số Unicode/_.- có giới hạn; không cho đường dẫn, không đổi quyền backend |
| Khởi động | Có thể mở bundle cũ sau sửa source; build bị khóa asset trên Windows | Manifest hash source, runner từ chối source lệch; giữ bundle cũ cho tab cũ; launcher kiểm DB/model trước khi bật API |

Chi tiết chức năng và vai trò: [nghiệm thu website](../verification/WEBSITE_NGHIEM_THU_1212.md).
Inventory125 khai báo route backend/51 component, không có nghĩa mọi tổ hợp nút/
vai trò đã được bấm. Sáu spec độc lập đã chạy gồm quyền/phạm vi, nguồn, Agent,
doanh nghiệp/nhân viên/tài sản, phỏng vấn/retest, khắc phục, thẩm định và SoA.
Các vai trò thử không thay quyết định của người có thẩm quyền ở đợt chính.

## 2. OCR và dữ liệu mới

| Phép kiểm | Kết quả | Minh chứng |
| --- | --- | --- |
| 9 tệp OCR | PNG/JPEG/PDF scan và xoay đọc được mã thử; ảnh mờ/trống giữ cần rà, PDF hỏng trả lỗi | [OCR cục bộ](../development/OCR_LOCAL_1212.md), `work/ocr-product-vi-1212/proof.json` |
| Edge OCR | Hai nguồn pending/confirmed,1 đánh giá Chưa đủ bằng chứng; PG/nguồn/JSON khớp;4 HTTP200 gồm3 chọn công cụ và1 đánh giá | `work/ocr-edge-1212-r6/final.json`, port50869 |
| NOVA37 chưa mapping | Chưa đủ bằng chứng, chưa nhận diện roster | [Bảng/ánh xạ](../development/TABLE_MAPPING_1212.md) |
| NOVA37 sau xác nhận | 37 đối tượng, Đạt theo dữ kiện thử | Cùng tài liệu; mapping có người xác nhận, không tự suy mã nhân viên |
| NOVA37 có hai dòng mâu thuẫn | Chưa đủ bằng chứng, không âm thầm bỏ dòng | `work/header-review-edge-1212-r3/final.json`; PDF/Excel mở và khớp PG |

Qwen đề xuất mapping là tác vụ phụ, **không gọi đó là vòng ReAct chính**. Lượt
NOVA có10 HTTP200:9 lần chọn công cụ trong ba job và1 đề xuất tên cột. Một đề
xuất sai ở lượt phát triển trước được giữ nguyên; validation chặn, người dùng
vẫn phải tự xác nhận. Ba ca phát triển này không nhập vào mẫu số held-out36.

OCR vẫn có thể sai dấu tiếng Việt dù confidence cao. Confidence không chứng
minh văn bản đúng, nguồn thật hay đủ trang. Trang không rõ giữ cần rà; không
biết thiếu trang thì không tự xác nhận đầy đủ. Không dùng OCR thay thẩm định.

## 3. Kiểm định Agent: giữ đúng mẫu số

| Bộ đã nghiệm thu, dùng lại | Kết quả | Diễn giải |
| --- | --- | --- |
| 56 báo cáo được chọn | 56/56 có biên nhận Qwen;55 bình thường,1 giữ degraded/retry đã hồi phục | [Audit từng mã/lượt](../../qwen-coverage-audit-1212.json); model chọn công cụ, bộ luật đọc trường và VERIFY kết luận; không suy HTTP200 là đúng |
| Doanh nghiệp mới36 ca | 36/36 khớp đáp án thiết kế:5 Đạt,8 Một phần,23 Chưa đủ bằng chứng | [Ma trận và chỉ số](../../new-company-validation-1212.json); không phải độ đúng toàn bộ56 control |
| A.6 trên bộ mới | 30/30 ở A.6.3;90 gọi/chọn công cụ;116,079875 giây tổng quan sát | Không phải30 control; không phải so tốc độ có đối chứng |
| A.7 trên bộ mới | 3/3 ở A.7.4;9 gọi/chọn;11,006404 giây | Cùng schema đã nhận dạng |
| A.8 trên bộ mới | 3/3 ở A.8.19;9 gọi/chọn;11,74566 giây | Cùng schema đã nhận dạng |
| Chất lượng nhãn36ca | Precision/Recall/F1=1 cho ba lớp có mẫu; Đạt sai0/31 ca không-Đạt | Hai lớp Không đạt/Không áp dụng không có mẫu dương: P/R/F1=N/A; không gán0 hoặc100% |
| ReAct36ca | Thu bổ sung sau VERIFY0; degraded0; tự động chọn công cụ fallback0 | Không dùng bộ này chứng minh có vòng sau VERIFY; dùng cặp trace đã khóa cùng SHA |
| M4 lịch sử | Hồi quy100/120→120/120; bộ mới27/36→35/36 | Giữ riêng với36 ca hồ sơ mới ở trên; không cộng mẫu số |
| A.8.19 hiệu lực danh mục | Hồi quy8/8; bộ mới Qwen7/10, VERIFY mới10/10 | [T01/T02](../../defense/a819-catalog-archive.html); đáp án lab |
| AC06 | Codex27/27, model chấm mù riêng; C06 trích đúng chữ nhưng sai nghĩa | [C06](../../defense/ac06-c06-archive.html); ý không viện dẫn không tự thành absent |
| Đối chứng quyền ghi | GNU Find2/2 cùng tài sản/thuộc tính | [Báo cáo thực nghiệm](../../EXPERIMENT.md); không phải chuyên gia chấm hai tiêu chí A.8.8 |

Ba chu trình khắc phục A.6.3/A.7.2/A.8.13 đã tới nguồn mới, đánh giá lại và
xác minh thử; không lấy actor mô phỏng thành người ký thật.18 control có probe
Docker đại diện, còn các control khác dùng adapter hồ sơ phù hợp. A.8.8 ứng dụng
1.0.0→1.1.0 vẫn REWORK theo bản ghi, không được đóng bằng một gói zlib1g.

## 4. Cài sạch và khôi phục

Đã xuất source Git nền `f7e919f` cộng diff công khai của lượt này vào thư mục
mới, tạo `.venv` mới Python3.13.14, `pip install -r requirements.txt`, editable
package nội bộ, `npm ci` Node24.12.0 và build. Không sao chép `.env`, DB, bundle,
biên nhận hoặc `work/` cũ. Candidate/sha và log cài lưu riêng tại
`work/product-clean-1212/`; không đưa mật khẩu/dữ liệu thử lên Git.

Edge dùng DB Docker mới và Qwen thật, chạy A.6.1 job
`6a32acb7-3bfd-4a99-9883-75d08cb4c660`, nguồn
`WEB-27ace42038ef6925836b77c422471966`; JSON tải xuống khớp mã lượt,3 lần chọn
công cụ,17,713779 giây từ started_at/finished_at, kết luận Không đạt trên biên
bản HR tổng hợp. Đây không phải phép đo chính xác mới hoặc diễn tập của Toàn.
Không gọi11 sự kiện trình bày react_steps là11 lần gọi model.

Phép retry từ cùng bản sạch: dừng API giữa lượt, giữ lượt cũ, thêm nguồn mới,
hai yêu cầu chạy lại cùng trả một job; chỉ một evaluation lưu, control mở khóa
và Edge mở lại lịch sử. Chế độ MOCK_TEST_ONLY chỉ cho phép thử khôi phục; không
dùng nó thay kết quả Qwen thật. DB dùng một lần đã dọn sau cả hai phép thử.

Sau sửa hiển thị kết quả cũ, source sạch được cập nhật đúng hai component UI
và phép thử liên quan, build lại rồi chạy `check_disposable.py demo` với
`ISO_WEBSITE_SURFACE_TRIAL=1`: ba kích thước và56/56 nút control đều đạt.
Biên nhận tại `work/product-clean-1212/source/work/clean-website-final/acceptance.json`.
Lệnh gọi trực tiếp runner mà thiếu DATABASE_URL đã được giữ log; đường bàn giao
dùng wrapper cấp DB thử, không yêu cầu lấy `.env` của máy điều phối.

```powershell
# Sau cài theo README, Docker đang chạy, Ollama có qwen2.5:7b:
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --headed --real-model qwen2.5:7b --output work/demo-moi
.\.venv\Scripts\python.exe scripts/check_disposable.py retry --headed --output work/retry-moi
# Ứng dụng dùng DB được cấu hình riêng trong .env, không phải DB tạm phía trên:
powershell -NoProfile -File scripts/Start-Local.ps1 -CheckOnly
powershell -NoProfile -File scripts/Start-Local.ps1
```

Launcher không tạo hoặc tự sửa `.env`, không tự tải model, không chiếm cổng đang
dùng và không tắt dịch vụ khác. DB phải được cấu hình theo README trước; Ctrl+C
chỉ dừng API đang mở. Thiếu model/DB thì trả BLOCKED. `-CheckOnly` đã trả READY
cho DB và Qwen trên máy hiện tại; API8000 đã nạp lại code, không có job đang chạy.

## 5. Kiểm thử cuối và commit

| Nhóm | Kết quả thực chạy |
| --- | --- |
| Python mặc định | 1363 đạt,8 PostgreSQL skip có lý do; `work/product-final-python-1212.txt` |
| PostgreSQL riêng | 8/8,0skip/0lỗi; `work/product-final-postgres-1212/pytest.xml` |
| JavaScript | 36/36; lint/build đạt; bundle còn cảnh báo kích thước577,8KB trước gzip |
| Ruff/mypy | Correctness toàn repo, style typed prototype, mypy38file đạt; không gọi là đã lint sạch mọi style legacy |
| Edge quyền/nghiệp vụ | 6/6spec,3,5phút; `work/product-roles-1212/final.json` |
| Edge nguồn mới | OCR1 + mapping3; tải JSON/PDF/Excel và PG theo từng phép thử |
| Edge responsive/tìm/lọc | 390/768/1366px đạt; bộ đếm so56 dòng API;56/56 ô control bấm và khớp link, cả bản cài sạch; nút khác chỉ kiểm kê thì ghi riêng |
| Bản lưu bảo vệ | 6/6trang/hash và payload đúng; `work/product-defense-check-1212.json` |

| Commit đã kiểm | Phần việc | CI |
| --- | --- | --- |
| b999a2e | OCR và gate xác nhận bản đọc | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48981367906) |
| f7e919f | Bảng nhiều sheet và đề xuất/duyệt mapping | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48982654023) |
| 7b2b4ba | Dashboard, responsive, ID và kiểm kê website | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48983901553) |
| e5c1c05 | Nhãn kết quả cũ và kiểm56 nút điều hướng | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48984599168) |

Các commit bổ sung và CI đúng SHA được báo lúc bàn giao. Phiếu chi tiết, nhật
ký riêng, DB/log thử và thông tin truy cập giữ ngoài Git.

## 6. AC01–AC15 và phạm vi

| AC | Trạng thái | Căn cứ / phần thiếu |
| --- | --- | --- |
| AC01 | PASS | Cài sạch/Edge/Qwen/JSON và DB mới đã chạy |
| AC02 | PASS | Seed50 nhân viên/generator tái lập, dùng lại test |
| AC03 | BLOCKED | 26/26 định danh metadata được nối; chưa có quyền toàn văn và rà ngữ nghĩa chuyên gia |
| AC04 | PASS | 8/8 PostgreSQL tenant/role/oracle/audit |
| AC05 | PASS | Nguồn/hash/trace/kết luận; OCR/mapping mới không bỏ gate |
| AC06 | IN_PROGRESS | 10 nhóm phỏng vấn/retest, kiểm nghĩa và model đối chứng; chuyên gia0/27 |
| AC07 | PASS | Bàn giao/quyền/actor tách biệt trong mô phỏng |
| AC08 | PASS | Baseline và probe đại diện, không mọi OS/thiết bị |
| AC09 | PASS | Phê duyệt/phân vai/thực hiện được kiểm hồi quy |
| AC10 | PASS | Đọc lại đích độc lập với báo thành công công cụ |
| AC11 | BLOCKED | Preflight12/12 không có vmrun, cấu hình disabled; chưa VM/snapshot/allowlist/quyền/thao tác được duyệt |
| AC12 | PASS mô phỏng | API/React/SoA và khôi phục job từ source sạch |
| AC13 | IN_PROGRESS | Benchmark/held-out/hành động và model2/GNUFind đã có; cổng nhóm còn chuyên gia A.8.8 0/2 và quyền nguồn |
| AC14 | PASS | Điểm/unknown/NA và trạng thái hành động tách riêng |
| AC15 | PASS bàn giao demo | README/source sạch/CI và bản lưu mở được |

Tổng11/15=73,3% **checklist**, hai mục đang làm và hai bị chặn. Chi tiết nguồn
điều kiện tại [ACCEPTANCE](../../ACCEPTANCE.md), AC06_NGUON_NGHIEM_THU_1211.md,
AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md và AC03_NGUON_CONG_KHAI_1211.md. Cổng thêm
chuyên gia của nhóm không được gán thành nguyên văn dòng AC13 gốc của thầy.

| Phạm vi | Đã chứng minh | Chưa được suy ra |
| --- | --- | --- |
| Đặc tả26control/20họ kịch bản | Catalog xác thực26mã/26tiêu chí/20họ/3chính sách nghiên cứu | Nội dung ISO được cấp phép và chuyên gia đã rà toàn bộ |
| Mở rộng56control | A.6:8, A.7:14, A.8:34;113 tiêu chí/adapter hồ sơ, báo cáo theo nguồn và đối tượng |56probe trực tiếp, mọi hồ sơ doanh nghiệp đều đọc đúng hoặc56control vận hành đã đạt |
| 18probeDocker đại diện | Có phép đọc hoặc biên nhận theo phạm vi từng adapter | Thay VM/AD/GPO, kiểm tra vật lý hoặc chữ ký con người |

## 7. Góp ý giảng viên và điểm còn mở

| Câu hỏi/yêu cầu | Minh chứng mở được | Giới hạn còn lại |
| --- | --- | --- |
| Agent tự chọn và đọc tiếp khi nào | [Hai trace cùng SHA](../../defense/a88-react-archive.html) | Lượt đọc sau VERIFY có hướng dẫn dừng sớm; không gọi hành vi mặc định |
| Phát hiện rồi làm gì | [Biên nhận/REWORK](../../defense/start.html) | Cập nhật app cùng Linux không chứng minh vá OSVM hoặc lịch sử quét |
| Biết đúng/sai dựa đâu | [Thực nghiệm](../../EXPERIMENT.md), T01/T02/C06/GNUFind và nhãn thiết kế/model2 | Chưa có chuyên gia thật cho27ý AC06 và2tiêu chí A.8.8 |
| Người xem biết ai làm, nguồn nào | Trace/citation/actor/bản gốc, JSON/PDF/Excel, nguồn OCR và mapping | Actor thử và dữ liệu tổng hợp phải giữ nhãn |
| Demo5phút | [Bắt đầu bảo vệ](../../defense/start.html), video4:54,36 và PDF/Excel | Toàn chưa diễn tập lời nói+thao tác; tiếp tục hoãn |
| Thiết bị/model/VM cụ thể | Preflight và điều kiện đã ghi | Chưa xác nhận tên/version cụ thể thầy muốn; không tự đặt |

Đọc lại API12/12: đợt chính7f7c009b có19/56 nguồn ngoài preset,18/56 đọc được,
37/56 thiếu nguồn,0thẩm định hiện hành,0quyết định áp dụng. Hồ sơ zlib1g riêng
`1a57e315-eeb9-42e9-84ce-4a7dc021420c` vẫn AWAITING_VERIFICATION, chưa có kết
luận mới. AC06 inbox trống; A.8.8 chỉ hai phiếu tham khảo ngày06/12. Không có
đầu vào mới để đổi PASS, không chuyển quyết định lab thành đợt vận hành.

**Kết luận:** có thể bảo vệ nguyên mẫu chạy thật và bàn giao phần mềm cùng phép
thử tái lập trong lab. Chưa đủ căn cứ gọi hoàn tất toàn bộ đề tài hoặc đánh giá
đúng mọi56control. Phần còn ảnh hưởng nghiệm thu là chuyên gia, quyền nguồn ISO,
VM được duyệt và hồ sơ vận hành/quyết định đúng thẩm quyền. Không tự quy các
điều kiện này thành tỷ lệ hoàn thành cảm tính.
