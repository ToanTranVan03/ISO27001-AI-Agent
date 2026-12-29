# Trạng thái triển khai

## Tuần 10 · 18/12/2026 · Kiểm thử tích hợp trên nền b28d01b

- **Chạy theo lô** (KhoaTuan9, 42aad77). Khi nhận lượt đánh giá bằng nguồn nộp, hệ thống lưu mã và hash nguồn. Khi API khởi động lại, các lượt và lô chuyển sang gián đoạn có sự kiện hệ thống. `python -m pytest -q tests/test_batch_work.py` đạt 8/8. `python scripts/check_disposable.py retry --output work/retry-khoa` kiểm riêng luồng chạy lại trên DB thử với mô hình giả. Hai yêu cầu cùng trả về một lượt mới, chỉ lưu một kết quả. Chưa kiểm khởi động lại giữa lô đủ 56 control.
- **PDF và Excel** (ý tưởng từ KhoaTuan9). Báo cáo từng lượt có dữ liệu ma trận hiển thị trường so sánh, mã ngoài tập tham chiếu, đích và thời điểm theo từng nguồn. Sheet “Đối chiếu nguồn” tách phép so khỏi kết luận chung. `python -m pytest -q tests/test_control_matrix.py tests/test_assessment_export.py` đạt 78/78, có mở lại hai định dạng.
- **Ollama** (KhoaTuan10, 6dcf9da). Khi không đặt `OLLAMA_NUM_CTX`, giữ 4096 cho chọn công cụ, 8192 cho lab phát triển và 16384 cho đánh giá, đề xuất. Xem [cấu hình tùy chọn](../.env.example). Giữ giới hạn ReAct 3 lượt đọc/35 giây. Trên PowerShell đặt `$env:ISO_PLAYWRIGHT_CHANNEL='msedge'` và `$env:OLLAMA_NUM_CTX='16384'`, chạy `python scripts/check_disposable.py demo --real-model qwen2.5:7b --output work/demo-khoa` với thư mục mới. Edge tải JSON A.6.1 trên DB tổng hợp, kết luận Không đạt. Chưa đo lợi ích tốc độ.
- **Hồi quy cục bộ**. `python -m pytest -q` đạt 2.002 bài, bỏ qua 8 PostgreSQL. `python scripts/check_disposable.py postgres --output work/postgres-khoa` đạt riêng 8/8. Ruff và mypy đạt theo phạm vi CI. Giữ nguyên trạng thái AC và các bộ chấm đã khóa.

## AC11 · 14/12/2026 · BLOCKED

Trên nền `c41a01e`, đã nối [Hyper-V Direct](technical/AC11_HUONG_DAN_QUAN_LY_LAB.md) theo cấu hình server. `python -m pytest -q tests/test_ac11_direct.py` kiểm giao thức bằng tiến trình giả. `python scripts/check_disposable.py ac11 --output work/ac11-w10` dùng WindowsPort thử qua Edge và DB riêng, 900 → 300 → 900 giây, 12 ca bất thường. Chưa kết nối máy khách, cần kiểm trên VM có quyền và checkpoint. Các ghi nhận cũ bên dưới giữ theo thời điểm.

## Phase 09/15 · phục hồi đường demo và bàn giao sau kiểm định · 13/12/2026 · IN_PROGRESS

Đã khôi phục đường trình bày trong DB thử8002, giữ nguyên API8001/DB vận hành.
Sửa planner không ẩn công cụ hồ sơ chưa đọc; runner không cần row/tệpwork cũ,
giữ nhãn nguồn mô phỏng và biên nhận thất bại. Edge/Qwen lượt9fbc6952… đi tới
duyệt thử,1.0.0→1.1.0, đo lại, REQUEST_REVIEW và verifier thử giữ REWORK.
Kiểm1.976 Python/8 PGskip, PostgreSQL riêng8/8, JavaScript44/44,
lint/build/Ruff/mypy và archive/QA manifest đạt. Lệnh:
`powershell -NoProfile -File scripts/Start-Defense.ps1 -Create` lần đầu;
không `-Create` để mở lại. [Hướng dẫn và phạm vi](BAN_GIAO_BAO_VE_1213.md).
Code53a83bc/1e50296; SHA/hash thực chạy nằm trong biên bản. Giữ11/15 PASS;
AC06/AC13 thiếu nhãn độc lập, AC03 thiếu quyền/rà chuẩn, AC11 thiếu port/VM thật.
Không tính bộ manifest thành QA chức năng mới hoặc demo thành phép vá OS.

## Phase 12/15 · registry AC11 và WindowsTransport trong ứng dụng · 13/12/2026 · IN_PROGRESS

Nền bf805fa. API dùng registry/factory phía server; khóa loại và hash cấu hình
transport vào plan. WINDOWS_PORT_TEST bắt WindowsTransport với port giả trong
DB cô lập, không giả bằng MockTransport hoặc khai nguồn WINRM. Thêm profile_id
và giữ canonical hash của hồ sơ cũ; driver tắt vẫn đọc/xuất lịch sử, khóa thao tác.
React hiện định danh, WhatIf/trace, nguyên nhân khóa và bước xử lý từng lỗi.
Đã kiểm ca900→300→900 và12/12 lỗi qua Edge/PostgreSQL;66/66 AC11+export,
1.971 Python/8 PGskip, PostgreSQL riêng8/8, JavaScript44/44, lint/build/Ruff/mypy
và archive đạt. [Chi tiết và giới hạn](AC11_KIEM_THU_TRUOC_VM_1213.md).
AC11 BLOCKED: concrete WindowsPort thực tế và VM/quyền/phê duyệt chưa nghiệm thu.
Không ghi đè hồ sơ zlib1g, SoA hoặc các kết quả lịch sử ở dưới.

## Phase 15 · giữ đúng nguồn tại thời điểm xác minh AC11 · 13/12/2026 · PASS trong phạm vi mock

Sửa phép chiếu PDF/Excel không lấy nguồn phục hồi về gắn hồi tố lúc xác minh.
Nguồn và lịch sử gốc không đổi; regression mới và Edge xuất lại đạt.
Kiểm cuối1.954 Python đạt/8 PGskip, nhóm AC11/API/port39/39 và cùng kiểm xuất49/49.
AC11 vẫn BLOCKED cho VM thật. [Biên bản](AC11_KIEM_THU_TRUOC_VM_1213.md).

## Phase 12 · adapter Windows và bàn giao trước VM · 13/12/2026 · IN_PROGRESS

WindowsTransport typed mặc định tắt, không có network port được đăng ký; kiểm
WhatIf/hash/identity, re-read chống drift và exact checkpoint bằng6/6 test giả.
Kiểm cuối:1.953 Python đạt/8 PostgreSQLskip, nhóm AC11/API/port38/38,
cùng kiểm xuất48/48. Đây là phần bổ sung sau mốc1.947 của nhóm tích hợp.
[Biên bản tích hợp](AC11_KIEM_THU_TRUOC_VM_1213.md) · [Hướng dẫn quản lý lab](technical/AC11_HUONG_DAN_QUAN_LY_LAB.md).
AC11 BLOCKED: cần concrete port/VM và các bước thực tế đã duyệt.

## Phase 12/15 · AC11 tích hợp mock trong ứng dụng · 13/12/2026 · IN_PROGRESS

Nền contract `a58c6eb`, tích hợp `dd1ef4d`. Đã nối React chính → API
`/api/assessments/{id}/ac11` → LangGraph đọc/luật/đề xuất → kế hoạch bất biến
→ duyệt khác người → intent bền vững → thực thi mock một lần → đọc độc lập
→ verifier thử → phục hồi/đọc lại. Không gọi Qwen ở luồng AC11 này.
Mặc định BLOCKED, chỉ allowlist đợt thử + `MOCK_TEST_ONLY` mới dùng được.
DB thử/Edge:900→300→900 giây, hai yêu cầu đồng thời cùng trả một kết quả và
chỉ một EXECUTE; bốn route chặn chưa đăng nhập, sai đợt403; PDF/Excel/JSON khớp DB.
32 bài AC11/API,43 JavaScript đạt; bộ Python1.947 đạt/8 PGskip mặc định,
PostgreSQL riêng8/8;392 luật/448 ràng buộc/8 độc lập đạt; lint/build/Ruff/mypy đạt.
Đã thêm ca AC11 mock vào CI integration. AC11 vẫn BLOCKED, chưa có actual LAB
port Windows được nghiệm thu hoặc VM/phê duyệt thật. Hai hồ sơ zlib1g giữ nguyên.

## Phase 12 · AC11 contract/transport thử · 13/12/2026 · IN_PROGRESS

Đã bổ sung `compliance_ai.ac11`: schema LAB tách SIMULATION, định danh
doanh nghiệp/đợt/tài sản/VM/checkpoint/SID, baseline và hash kế hoạch/script,
LangGraph đọc–rubric–đề xuất, phê duyệt tách người, đọc mới và phục hồi.
Chỉ có transport `MOCK_TEST_ONLY`, không có network/PowerShell executor.
`python -m pytest -q tests/test_ac11_execution.py`: **23/23 đạt** ở commit
contract đầu; Ruff/mypy module đạt. Đây là phần contract thử, **AC11 vẫn BLOCKED**.
Các bước tích hợp và test bổ sung ghi ở mục mới phía trên.

## Phase 11/15 · chốt riêng hành động zlib1g · 13/12/2026 · PASS trong phạm vi một gói

Đã kiểm chỉ đọc API/PostgreSQL/Edge sau reload: kế nhiệm CLOSED, tài khoản verifier lưu accepted lúc17:45:58 và đóng17:46:44; tách tài khoản thực hiện. Hai nguồn + sáu tham chiếu khớp8/8 hash, PDF/Excel/JSON và scope/thời gian khớp DB. [Kết quả và giới hạn](ZLIB1G_CLOSED_1213.md). Không đồng nhất với chuyên gia0/27,0/2; AC vẫn11/15. [AC11 còn thiếu executor LAB/đo lại/phục hồi và VM/quyền](AC11_LO_TRINH_SAU_ZLIB_1213.md). Các trạng thái zlib1g phía dưới là snapshot lịch sử, không phải trạng thái hiện hành.

## Phase 15 · giải thích điều kiện khóa nút khắc phục · 13/12/2026 · PASS

Nền `e383c4a`. Bổ sung lý do tiếng Việt tại các nút disabled của workspace khắc
phục, kế nhiệm/phạm vi và tham chiếu; giữ nguyên guard và phân quyền backend.
Đọc DOM/state không tái hiện kế nhiệm hiện hành bị stale. Không suy diễn nguyên
nhân nhập liệu của tab cũ không truy cập được. [Kết quả, phạm vi và lệnh chạy lại](archive/development/REMEDIATION_REVISION_1213.md#bổ-sung-1312-giải-thích-nút-bị-khóa).
JavaScript40/40 gồm 128 tổ hợp guard, Edge1/1 trên DB cô lập; Python1915/8 skip
mặc định, PostgreSQL riêng8/8, lint/build/Ruff/mypy đạt. Không nâng checklist,
không duyệt/xác minh hồ sơ thật trong kiểm thử. Dữ liệu chẩn đoán ở `work/`,
không đưa vào Git. Các mục IN_PROGRESS/BLOCKED và snapshot lịch sử bên dưới giữ
nguyên phạm vi; đây là PASS phần phản hồi giao diện, không phải PASS toàn Phase15.

## Hồ sơ khắc phục cũ và phạm vi xác minh · 13/12/2026 · IN_PROGRESS

Phase 11/13/15: đã bổ sung yêu cầu rà soát có lịch sử, kế nhiệm chống gửi trùng,
rubric theo control/bản chụp và hợp đồng xác minh một gói/tài sản tách khỏi kết luận control.
[Hướng dẫn và giới hạn](archive/development/REMEDIATION_REVISION_1213.md). Edge/DB cô lập đã đi qua trả hồ sơ,
lập kế nhiệm, duyệt lại, tái kiểm hash nguồn và xác minh bằng vai trò thử; PDF/Excel mở được.
Hồ sơ zlib1g gốc giữ phiên bản 14, AWAITING_VERIFICATION, không có quyết định mới.
Mã đã push tại `edec94e`; [CI đúng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49072955225)
đạt Ubuntu, Windows và integration, gồm ca hồ sơ cũ mới bổ sung. Bản hoàn thiện định danh
snapshot đạt [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49073668356).
Đã chốt thêm tái chấp nhận nguồn baseline theo hợp đồng đã duyệt và chặn nút đóng
khi bản gốc sai hash; 1.915 Python/8 skip mặc định, PostgreSQL riêng8/8,
JavaScript36/36. Edge cuối kiểm context, nguồn baseline, hash hỏng và nguồn đổi sau xác minh.
Không đổi 11/15 PASS hoặc số nhãn chuyên gia. Không chạy benchmark/model mới.

## Kiểm định nghiệp vụ cuối · 13/12/2026 · IN_PROGRESS

Nền `c4fe394`, nhánh `fix/final-business-validation`.
[Ma trận và kết quả](archive/verification/FINAL_BUSINESS_VALIDATION_1213.md): script độc lập gốc có
3/8 ca đạt và 5/8 lỗi thuộc A.6.5, A.6.1 và phỏng vấn nhiều lượt. Giữ log trước.
A.6.5 đã sửa phân xử biên nhận, 44/44 hồi quy people/receipt đạt; CI `e8ae257`
đạt cả ba job. A.6.1 dùng chung quy tắc ngày bắt đầu/sàng lọc, đối chiếu bốn
định dạng và ngoại lệ có liên kết: 141/141 bài liên quan đạt. Script ngoài
tăng 3/8 → 8/8 sau sửa tổng hợp cùng phiên. 46 bài interview đạt; Edge/Qwen thật
đã kiểm hai câu bổ sung, reload, căn cứ từng lượt và trạng thái chờ thẩm định.
Ma trận luật hồ sơ56 control đạt392/392 và448/448 ca chặn. Source riêng đạt
1.886 Python/8 skip mặc định, PostgreSQL riêng8/8, JavaScript36/36,
lint/build/Ruff/mypy đạt. Hyper-V kiểm checkpoint mock17 bài đạt; Excel trống
và biểu mẫu AC03 đã sẵn, không tính thành chuyên gia/quyền/VM thật. Không đổi dữ liệu vận hành,
phiếu chuyên gia hoặc trạng thái bốn AC còn mở. Đã tích hợp fast-forward vào main tại `9aaf6be` ngày 13/12/2026; giữ nhánh sửa.

## QA trước bảo vệ · qa/pre-defense-final · 12/12/2026

[Biên bản và các ma trận](archive/verification/QA_PRE_DEFENSE_FINAL.md). Nền `4dafa36`, main giữ nguyên.
QA chức năng lab PASS **trong phạm vi đã nêu**, chưa coi mọi nút × vai trò hoặc toàn
đề tài đã nghiệm thu. 53 nhóm QA gồm 49 PASS, 1 PARTIAL và 3 BLOCKED. Checklist AC
vẫn **11/15 PASS**, chuyên gia AC06 **0/27** và A.8.8 **0/2**; không thay bằng phiếu thử/model.

Mới: **1.375 Python đạt**, 8 PostgreSQL bỏ qua ở lượt mặc định; PostgreSQL riêng
**8/8**, JavaScript **36/36**; lint/build/Ruff/mypy đạt. Edge kiểm 56/56 đường hồ sơ,
112 lượt đánh giá; 116/116 thao tác API được bảo vệ trả 401 khi danh tính sai và
9 đường công khai đúng thiết kế. Mất kết nối model, tải lại khi RUNNING, chạy lại
đồng thời, hồ sơ người dùng và nộp lô có biên nhận riêng. DB thử được dọn;
`main_table_counts_unchanged=true`. Không chạy benchmark lớn.

Chỉ bổ sung QA harness/observer/test/tài liệu, không sửa logic ứng dụng hay đáp án.
Giữ log lỗi locator/đồng bộ test; không nhận đó là lỗi sản phẩm.
Đã kiểm kê 125 route, 51 component, 219 khai báo button và 19 form; chưa đo độ phủ mọi nút.
Mỗi lệnh và giới hạn nằm trong biên bản; hash mã theo từng lượt, không hồi tố.
AC03 thiếu quyền nội dung chuẩn/bản rà ánh xạ; AC11 thiếu VM/snapshot/quyền/phê duyệt;
AC06/AC13 thiếu kiểm định độc lập theo cổng nhóm.

**Chốt 13/12:** bổ sung phân tích F50–F53, phạm vi chưa kiểm, hướng dẫn clone và
validator ma trận không phụ thuộc `work/`. [Manifest lượt chốt](qa-pre-defense-final/validation.json)
ghi riêng kết quả mới/dùng lại. Cho phép commit/push đúng nhánh QA; không merge hoặc
push main. [CI nhánh QA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions?query=branch%3Aqa%2Fpre-defense-final)
chạy theo workflow push/PR hiện có, không thay workflow để né kiểm thử.


## Chốt hồi quy và bộ mới của guard · 12/12/2026

[Báo cáo và JSON trước–sau](EXPERIMENT.md) đã đồng bộ HTML/hash. V2 giữ nguyên
43/45; hồi quy cùng hash15ca/3lần đạt45/45, thiếu đúng30/30, đọc90 nguồn,
112model calls, trung vị9,053857s. Không gọi đây là tiết kiệm nguồn hoặc ưu thế
so với tuyến tính. Thay đổi gồm index (v2 thiếu) và guard, không chỉ prompt.
Bộ mới8ca/2lần, cùng index: mã a26bee9 và701a858 đều16/16; model48→27,
trung vị9,182150→4,546240s, vẫn chậm hơn tuyến tính. N103 còn một nguồn chưa
thu; Unknown do độ đầy đủ chứ không giả là đã thấy nội dung sai scope.
Không có provider lỗi ở lượt mới;4ResponseError lịch sử chưa rõ HTTP/body.
46 test liên quan và full1371/8skip mặc định đạt; CI d6c8d0d/701a858 đạt.
Kết luận/trace/Unknown confidence được đồng bộ; không đổi nhãn tham chiếu,
không chấm chuyên gia, không ghi DB vận hành hoặc nhật ký riêng. Chốt chức năng.

## Cải thiện độ tin cậy thu nguồn · nền a26bee9 · 12/12/2026

R07 dừng trước thu, sau đó đọc bucket rỗng; R09 chỉ đọc nguồn bất lợi sau VERIFY.
Harnessv2 thiếu source-index mà API đã cấp. Planner nay xét metadata số nguồn
được cấp quyền, bỏ bucket biết chắc rỗng, yêu cầu Qwen xem lại finish tối đa một
lần trong mỗi quyết định. Không tự chọn công cụ thay Qwen. VERIFY giữ Unknown
khi còn nguồn cùng control được index mà chưa đọc; không đọc nội dung ẩn, không
dựa mã ca. Không ép quét mọi bucket khi metadata không có hoặc nguồn đã đủ.
Retry provider tối đa hai attempt trong deadline; phân loại timeout/connection/
provider, ghi HTTP status khi có;4 lỗi lịch sử chỉ có tên ResponseError nên
không tự suy nguyên nhân. Luật/rubric/đáp ánv2 giữ nguyên;43 test liên quan đạt.
Phép đo hồi quy và bộ mới đang được giữ riêng, chưa nâng bất kỳ AC nào.

## Đóng băng chức năng · đối chứng workflow · 12/12/2026

Nền a8a179c; [báo cáo thống nhất](EXPERIMENT.md) và runner
`python -m scripts.compare_collection_strategies --output work/so-sanh-moi --repeats 3`.
15ca/5control, ba lần đo, cùng pool và evaluator/VERIFY. Tuyến tính45/45,
ReAct43/45; trung vị0,000831s/9,752679s trên adapter bộ nhớ, không phải IO lab.
Hai ca lệch và4ResponseError giữ nguyên, không sửa model để nâng điểm.16 test
graph/runner đạt; nguyên bản phát triển sai thiết kế và kết quả v2 giữ ngoàiGit.
Các mẫu số120M4/36M4/36hồ sơ/56receipt/model2/GNUFind được tách rõ. Không nâng
AC11/15. Kiến trúc và AC11 đã push riêngd3f2d26; CI đúng SHA đạt. Hyper-V hiện
có nhưng thiếu quyền VM, không cài hypervisor hoặc thay host. Không diễn tập,
không ghi nhật ký cá nhân hoặc dữ liệu vận hành vào Git.

## Hoàn thiện sản phẩm · bàn giao sạch · 12/12/2026

[Bản bàn giao và giới hạn](archive/reports/BAN_GIAO_SAN_PHAM_1212.md): source Git cộng diff công
khai, .venv Python3.13.14/npm mới, không .env/DB/biên nhận cũ. Edge Qwen thật
A.6.1 job6a32acb7 đã tải JSON,3lần chọn/17,713779giây/Không đạt trên hồ sơ thử.
Khôi phục API thử từ source sạch giữ lịch sử, hai yêu cầu cùng một job và chỉ
một evaluation. Build có manifest source; launcher Windows đọc DB/model và
không chiếm cổng.1363 Python/8skip mặc định; PostgreSQL riêng8/8; JS36/36,
Ruff/mypy/lint/build đạt,6spec quyền đạt. Không đổi AC11/15, không gửi hồ sơ,
không diễn tập hay ghi thời gian Toàn. Nguồn gốc và từng mẫu số dẫn riêng trong
bản bàn giao; dữ liệu/log riêng giữ ngoài Git.

## Hoàn thiện sản phẩm · giao diện và quyền · 12/12/2026

[Biên bản website](archive/verification/WEBSITE_NGHIEM_THU_1212.md): PASS ba độ rộng390/768/1366,
bộ đếm API56, tám trạng thái và lọc không dấu; sửa tràn ngang bảng độ phủ,
header theo chiều cao thật và giữ mã nhân viên ngoài EMP-999.36/36 JavaScript,
lint/build đạt. Sáu spec nghiệp vụ/quyền mới đạt6/6, DB thử dọn và bảng chính
không đổi; không suy thành mọi tổ hợp nút/role. Inventory125 route/51 component.
Nguồn/model/phiếu chuyên gia vẫn tách riêng; checklist không đổi11/15.

## Hoàn thiện sản phẩm · bảng và ánh xạ · 12/12/2026

PASS trong phạm vi [header review và nguồn NOVA37](archive/development/TABLE_MAPPING_1212.md): nhiều
sheet/tiêu đề lệch/dòng trống/alias Việt–Anh, annotation gắn hash và actor, đề xuất
Qwen chỉ tên cột với schema và xác nhận riêng. Lượt Edge mới ba ca: unknown trước
mapping,37 hồ sơ đạt điều kiện sau mapping và unknown khi có hai dòng mâu thuẫn;
PDF/Excel/PG và reload khớp.10 HTTP200 gồm cả tác vụ phụ đề xuất, không gán cả10
cho ReAct. Full1362 Python/8 skip mặc định,10 test mới và JS mapping31/31 đạt.
Giữ lỗi fixture và đề xuất model sai đầu tiên; không lấy điểm ca phát triển làm
chuyên gia. OCR b999a2e đã push và CI đúng SHA đạt. Các cổng AC vẫn11/15.

## Hoàn thiện sản phẩm · OCR · 12/12/2026

PASS trong phạm vi [OCR cục bộ](archive/development/OCR_LOCAL_1212.md): PNG/JPEG/PDF scan, tọa độ từng
từ/trang, xoay ảnh, confidence, bản gốc/hash, gate cách đọc và xem lại sau reload.
Không xác nhận nguồn thật, đủ trang hoặc tuân thủ. OCR vẫn có thể sai dấu Việt;
trang mờ giữ cần rà. Tesseract5.3.0 trong container riêng không mạng; không cài
thêm vào container lab gốc. Engine thiếu trả lỗi cụ thể, PDF có chữ vẫn hoạt động.
Edge/Qwen thật tại `work/ocr-edge-1212-r6/final.json`:1 job,4 HTTP200, nguồn/PG và
JSON tải khớp, kết luận Chưa đủ bằng chứng; số bảng chính không đổi. Python1352
đạt/8 PostgreSQL skip mặc định;39 bài nguồn/OCR, preflightAPI, lint/build,
Ruff/mypy theo CI đạt. Chưa đổi11/15 AC hoặc nhãn chuyên gia. Các nhóm dữ liệu
ngoài mẫu, UI/Dashboard và bàn giao sạch được kiểm tiếp, không gán PASS trước.

## Kiểm định dữ liệu mới và website · 12/12/2026

IN_PROGRESS toàn đợt. Đã sửa header/ngày nguồn mới,32 bài nguồn mới cùng sáu
ca COSMOS qua graph đạt;30 job Qwen/Edge/PG bộ phát triển khớp30/30 nhưng không
coi là held-out. Bộ website sáu nhóm đạt năm, đang truy batch trước khi chốt.
[Phạm vi, lỗi và lệnh](evidence/SYSTEM_VALIDATION_1212.md). Không thay checklist/chuyên gia.

## Hậu kiểm tiêu chí nhân sự · 12/12/2026

Sửa tên nguồn bị dùng làm tên tiêu chí và trường hợp roster sai kỳ còn hiện
Đạt ở dòng cá nhân. Tên tiêu chí theo catalog, per-subject giữ cả hai trạng thái;
38 bài nguồn đạt, bảy ca sai kỳ giữ unknown. Phát lại21 nguồn cũ không đổi nhãn;
lượt mới A.6.2 trên Edge3/3,9 HTTP200. [Minh chứng](evidence/PEOPLE_RAW_SOURCE_1212.md).
Không sửa trace lịch sử hoặc nhãn chuyên gia. Các kết quả1291 bài ở mục trước
là mốc trước bảy bài hồi quy mới này; full suite mới1298 đạt/tám skip,
Ruff/mypy đạt. PostgreSQL8/8 gần nhất và JavaScript28/28 được ghi riêng.

## Chốt nguồn nghiệp vụ56 · 12/12/2026

PASS cho phạm vi hợp đồng nguồn được hỗ trợ của56 mã/113 tiêu chí nghiên cứu:
reader, ghép nhiều nguồn, từng đối tượng, Qwen chọn công cụ, luật và VERIFY,
PDF/Excel. A.8 có99 bộ/295 HTTP200,99 khớp thiết kế, một degraded; phát lại
nguồn bằng mã hiện tại không đổi nhãn, sáu bộ A.8.19/A.8.21 kiểm mới đạt.
Ba chu trình A.6.3/A.7.2/A.8.13 đã có vai trò thử và SoA; A.6.3 v2 thêm đề/bài làm.
[Bản đồ56 mã và giới hạn](CONTROL_56_DELIVERY_1212.md). Không gọi đây là toàn văn
ISO,56 probe hoặc benchmark chuyên gia. AC03/AC11 vẫn BLOCKED; AC06/AC13
IN_PROGRESS; tổng11/15, chuyên gia0/27 và0/2. SoA đợt chính và zlib1g không đổi.
Kiểm cuối1291 Python/tám skip mặc định, PostgreSQL DB mới8/8, JavaScript28/28,
lint/build/Ruff/mypy và liên kết Edge đạt. Các mốc nguồn bên dưới giữ trạng thái
lúc nghiệm thu; phần nói còn thiếu adapter là lịch sử, đã cập nhật ở mục chốt này.

## A.6.3 · bài kiểm tra gốc và khắc phục · 12/12/2026

PASS cho hai tiêu chí hồ sơ nghiên cứu: danh sách50 người, bộ đề DOCX và bài làm
CSV150 dòng. Ba ca + bổ sung chứng từ qua Qwen/React/PG: bốn job/12 HTTP200;
47→50 hồ sơ hợp lệ, vai trò thử xác minh CLOSED và dòng SoA truy được thẩm định
cùng quyết định áp dụng riêng. Không thay kiểm ngữ nghĩa AC06 hoặc chuyên gia.
Sửa lỗi giới hạn envelope reader và tách bảng DOCX. [Biên nhận, giới hạn, lệnh](evidence/A63_AWARENESS_SOURCE_1212.md).

## Nguồn công nghệ A.8 · 12/12/2026

PASS cho kiểm đơn vị 33 adapter nguồn ngoài A.8.13: 114 bài nguồn + ba bài
export, gồm danh mục hết hạn, thiếu thật, tool success/đo sai và hash sai.
IN_PROGRESS cho lượt nghiệm thu Qwen 99 bộ; chưa dùng kết quả đang chạy để chốt.
[Phạm vi nghiệp vụ, lệnh và manifest](evidence/TECHNICAL_RAW_SOURCE_1212.md).

## Nguồn vật lý A.7 · 12/12/2026

PASS cho đối chiếu hồ sơ thử của 13 control còn lại: 39 job/39 khớp thiết kế,
nguồn XLSX/CSV/DOCX/JSON, PDF/Excel và PostgreSQL đối chiếu được từng tài sản.
Một lượt có lỗi model và dùng fallback, giữ nguyên dấu vết. A.7.2 đã có luồng
khắc phục riêng. [Nguồn, mẫu số và lệnh](evidence/PHYSICAL_RAW_SOURCE_1212.md).
Không nhận đã kiểm tra vật lý ngoài hiện trường hoặc hoàn thành toàn văn ISO.

## Nguồn nhân sự còn lại và chỉ mục chọn công cụ · 12/12/2026

PASS cho adapter nguồn của bảy mã A.6 còn lại trong phạm vi hồ sơ nghiên cứu,
cộng A.6.3 đã có: CSV/DOCX/JSON ghép đúng đối tượng, mốc và hash. Lượt đầu 21 job:
18 đi qua mapper/khớp, ba A.6.8 chưa đọc nguồn (nhãn cuối khớp19/21); giữ kết quả.
Thêm metadata số nguồn theo công cụ, không đưa nội dung/đáp án hoặc ép lựa chọn;
lượt mới A.6.8 khớp3/3 qua mapper, chín HTTP200. Edge tải DOCX đúng hash, reload;
resume đợt thử không reseed/gọi model. [Mẫu số, giới hạn và lệnh](evidence/PEOPLE_RAW_SOURCE_1212.md).
Nguồn nhân sự chưa được xác thực chuyên môn; nhãn chuyên gia/checklist không đổi.

## Nguồn A.7.2/A.8.13 và khắc phục · 12/12/2026

PASS trong phạm vi hai phép thử nguồn: quyền/nhật ký CSV mô phỏng và bytes
khôi phục thật trên container mới cô lập. Bốn job/Qwen thật/12 HTTP 200, hai hành
động tiêu chí CLOSED bởi vai trò xác minh thử, PDF/Excel/SoA tải và truy được
vai trò cùng nguồn mới. Nguồn đợt thử giữ cờ mô phỏng; đợt chính không đổi.
Hồi quy A.6.3 bảy ca + bổ sung đạt trên luồng nhãn mới. [Minh chứng và giới hạn](evidence/OPERATIONAL_SOURCE_LOOPS_1212.md).
Giai đoạn nguồn nghiệp vụ 56 vẫn IN_PROGRESS: ba adapter nguồn riêng mới đã
nghiệm thu (A.6.3/A.7.2/A.8.13), không dùng kết quả smoke 56 để nhận đã hoàn tất
53 adapter nguồn còn lại. Các probe/luồng cũ vẫn được theo dõi riêng.

## Runner Qwen tuần tự có checkpoint · 12/12/2026

PASS cho cơ chế job/resume được kiểm: 56 job kết thúc, 170 HTTP 200, 52 trace
thông thường/bốn degraded; khớp smoke 55/56. Hậu kiểm đầu lỗi giả định có viện dẫn,
đã sửa và kiểm lại ba control qua Edge/PG. Giữ số lần đầu, không đổi AC hoặc nhận
đây là 56 mapper nguồn nghiệp vụ. [Kết quả và giới hạn](evidence/CONTROL_BATCH_QWEN_1212.md).

## A.6.3 · nguồn gốc và bổ sung chứng từ · 12/12/2026

PASS trong phạm vi đối chiếu hồ sơ thử: XLSX 50 nhân viên + CSV + chính sách JSON,
bảy tình huống trên React/Qwen thật khớp 7/7; bổ sung ba chứng từ trên cùng đợt
đưa 47 lên 50 hồ sơ hợp lệ. Tám lượt/24 HTTP 200, PDF/Excel khớp 50 mã, SoA truy
được vai trò thẩm định/quyết định. Toàn control vẫn chưa đủ minh chứng bài kiểm tra;
không nâng AC06 hoặc tính nhãn chuyên gia. [Biên bản và lệnh](evidence/A63_RAW_SOURCE_ACCEPTANCE_1212.md).
Giai đoạn reader/agent/report IN_PROGRESS cho phạm vi 56: mapper nguồn đào tạo
đã chạy; không gọi đây là hoàn tất ánh xạ nghiệp vụ nguồn gốc cho cả 56 control.

## Ma trận 56 · nền đối chiếu hồ sơ

IN_PROGRESS — đã đăng ký 56 profile luật nghiệp vụ trên hồ sơ có cấu trúc, chưa thay probe endpoint. Đồng bộ A.7.5 và nhãn tự động hóa; giữ khai báo cũ và lịch sử DB. Nhóm nền 77 test đạt; xem [hợp đồng và giới hạn](CONTROL_RECORD_RULES_56.md). Chưa đổi AC, chuyên gia, zlib1g hoặc SoA đợt chính.

## AC06 · 10 nhóm tình huống trên React · 12/12/2026

Đã chốt mã `5cdeaf4` và sửa hash `e90e5a1`. Hai lượt Edge/Qwen đạt, nguồn/trace/actor theo từng hồ sơ. [Kết quả, mẫu số và lệnh tái lập](AC06_10_NHOM_TINH_HUONG.md). Python 885 đạt, 8 skip mặc định; PostgreSQL riêng 8/8, JavaScript 28/28, lint/build/Ruff/mypy đạt. Không có phiếu chuyên gia mới, giữ 11/15 PASS. Nhật ký cá nhân không thay đổi.

## Rà điều kiện còn mở · 12/12/2026

Nền `1327733`, kiểm lại artifact có sẵn, không chạy lại benchmark hoặc chấm chuyên gia.
`audit_public_control_references.py` kiểm đúng hai hash snapshot: 26/26 mã, 26 tiêu chí,
20 họ kịch bản và 74 dòng tham chiếu; vẫn không có quyền toàn văn hoặc bản rà chuyên gia.
`audit_benchmark_artifacts.py --output work/ac13-audit-1212.json` đạt; giữ nguyên các mẫu số đã công bố.
Preflight VMware/WinRM vẫn BLOCKED: không có vmrun, snapshot chưa xác minh, thiếu tài khoản;
Hyper-V có dịch vụ vmms nhưng truy vấn Get-VM bị từ chối quyền. Không thực thi thay đổi VM.
Đã sửa câu lỗi thời trong EXPERIMENT về model đối chứng: có model thứ hai, chưa chứng minh cao cấp hơn.
AC03/AC11 vẫn BLOCKED, AC13 vẫn IN_PROGRESS; nhãn chuyên gia không thay đổi.


## Hai phiên chấm mù bằng model thứ hai · 11/12/2026

[Biên bản phương pháp và kết quả](DOI_CHIEU_MODEL_CHAM_MU_1211.md) · [Tổng hợp công khai/hash](defense/second-model-blind-review-1211.json). Nền 53c78f9; dùng tag gpt-6.2-astra qua tài khoản Codex/ChatGPT hiện có, hai phiên ephemeral ngoài repo, không lịch sử/bộ nhớ, tắt công cụ và project docs. Chỉ cấp nội dung hai ZIP khóa; ghi và khóa phản hồi đầu bằng SHA trước khi mở snapshot hệ thống. Hai event stream có turn.completed, không tool call; không sửa/lặp để chọn kết quả. Tag/backend revision được phân biệt, không tự tuyên bố cao cấp hơn Qwen hoặc chuyên gia.

AC06 nhận 27/27 dòng/viện dẫn nguyên văn, khớp từ khóa 27/27 và đề xuất Qwen 18/19; tám ý chưa viện dẫn không suy thành absent. C06 mới chọn absent cho safe_response phủ định, khác đề xuất Qwen. A.8.8 nhận 2/2 dòng, sáu trường/giá trị viện dẫn đúng, hai nhãn đều Chưa đủ bằng chứng; khớp Qwen lần đầu 1/2, Agent sau VERIFY 2/2. CLI audit mới kiểm khóa/phiên và viện dẫn, không nhập kho chuyên gia hoặc ghi DB. Phiếu/prompt/raw response và nhật ký riêng ngoài Git; chuyên gia 0/27 và 0/2, checklist 11/15 giữ nguyên. Hoãn bấm giờ.

Kiểm trên diff này: **854 Python đạt, 8 PostgreSQL skip** mặc định; **61/61** nhóm chấm mù/nhận phiếu/báo cáo đạt, Ruff và mypy 38 tệp đạt. Mười ba test mới là kiểm dữ liệu thử và hợp đồng chấm, không phải 13 phiếu thực. Báo cáo HTML giữ cùng nguồn Markdown/hash; chỉ bản tổng hợp và mã audit được đưa vào Git. Dùng tài khoản model hiện có, không tải model hoặc đổi cấu hình lab.

Edge đã mở từ trang bắt đầu tới tổng hợp mới, bảng chi tiết cục bộ C06/ý phủ định, bất đồng A.8.8 và nguồn JSON đúng phạm vi; reload ngoại tuyến không lỗi. Hash hai phản hồi đầu vẫn khớp biên bản khóa. Bảng chi tiết/prompt và event stream ở work, không liên kết chúng từ bản công khai hoặc đưa vào kho chuyên gia.

## Chốt bản nộp kỹ thuật trên nền 284055d · 11/12/2026

[Bản nộp mở trên Edge](defense/experiment-results.html) · [Trang bắt đầu](defense/start.html). Đọc lại bản chép 28/11 dòng 60–79 (02:09–03:06), Thoại 045 và đặc tả; chưa có yêu cầu đích danh Lynis/OpenSCAP trong nguồn hiện có. Làm rõ công cụ này là ứng viên trong phương án triển khai, dùng lại GNU Find 2/2 đúng phạm vi, không thay nhãn chuyên gia. Sửa phần phiên bản mở đầu báo cáo/trang bắt đầu để mốc cũ a7c3e66/2d94963 không bị hiểu là main hiện tại; giữ nguyên SHA chạy và artifact lịch sử.

**25/25** test báo cáo/toàn vẹn/đối chứng đạt; sáu trang/17 payload cũ đúng hash. Edge kiểm từ trang bắt đầu tới cả hai trace cùng d907ca3, biên nhận cùng đích 1.0.0 → 1.1.0, tải Excel đúng đầu việc và kết luận partial/REWORK, hai nguồn quyền ghi đúng hash và reload ngoại tuyến không lỗi JavaScript. Lượt này chỉ biên tập/kiểm đường mở, không chạy model, collector hoặc áp dụng cập nhật. Dùng lại kết quả mã tại 284055d: 841 Python đạt/8 PostgreSQL skip mặc định và CI ba job đạt. Checklist giữ 11/15: AC06/AC13 một phần (chuyên gia 0/27, 0/2), AC03/AC11 bị chặn; không đổi SoA/zlib1g, nhật ký riêng hoặc bấm giờ.

## Đối chứng quyền ghi Linux · 11/12/2026

[Hai ca cùng tài sản và nguồn gốc](a8-results/linux-write-comparison-1211.html) · [Ánh xạ/lệnh tái lập](DOI_CHIEU_QUYEN_GHI_LINUX_1211.md). SHA nền `89d3816` cộng runner mới được niêm phong theo hash: gọi live probe A.8.19 và Qwen thật qua graph, đối chiếu GNU Find 4.9.0 dưới cùng labworker trên container `08b11382ce92`. Hai trạng thái sẵn có `0755`/`0777` cho kết luận Đạt/Không đạt, khớp **2/2 trường hợp so được**; có hai HTTP 200 và stat trước–sau không đổi. Không cài scanner, đổi mode, ghi DB hoặc cập nhật gói; không gọi đây là lượt ReAct tự chọn công cụ. Phép đo chỉ chứng minh quyền ghi trên thư mục thử, không phải danh mục cấp quyền, toàn A.8.19 hoặc lịch sử quét/vá VM của A.8.8. AC13 giữ IN_PROGRESS, chuyên gia A.8.8 0/2 và checklist11/15; hoãn bấm giờ.

Runner `python -m scripts.compare_linux_write_access <thư mục mới>`; mở lại bản HTML không cần dịch vụ. Tám bài mới kiểm ánh xạ, loại lỗi khỏi mẫu số và ràng buộc hash/nguồn/HTTP của artifact đã lưu; không tính các test offline thành lượt model mới. Bộ nguồn chỉ gồm dữ liệu lab tổng hợp, không có phiếu hoặc nhật ký cá nhân.

Kiểm trên diff: **841 Python đạt, 8 PostgreSQL skip** ở lệnh mặc định; **30/30** nhóm đối chứng và báo cáo đạt, Ruff đạt. Edge đi từ trang bắt đầu → báo cáo → hai ca → tải hai JSON đúng hash → reload khi chặn mạng. Đã kiểm sáu trang bảo vệ/17 payload cũ theo manifest; trang đối chứng mới tự chứa thêm 12 artifact và kiểm hash bằng test riêng. Không nhận số PostgreSQL skip thành PASS cục bộ; CI của commit bàn giao kiểm tích hợp riêng.

## AC13 · tính lại artifact và truy nguồn tiêu chí · 11/12/2026

[Nguồn điều kiện và kết luận hai lớp](AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md) · [Artifact audit công khai](defense/ac13-artifact-audit-1211.json). Đã kiểm từng prediction/reference, ba hash khóa và metrics theo evaluator/rubric hiện có: bộ120 M1/M2/M3/M4 **120/72/72/100 trên120**; bộ36 M4 **27/36 → 35/36**, thiếu thật **9/9** cả hai, thiếu nhầm **3/21 → 1/21**. CLI chỉ đọc, không gọi model/DB; snapshot/JSONL thô ngoài Git. **9/9** test benchmark liên quan và Ruff đạt; kết quả gốc không đổi. Phần kỹ thuật đáp ứng dòng AC13 mục16 nhưng hai nhãn A.8.8/nguồn ISO là cổng nhóm rộng hơn, giữ IN_PROGRESS/0 trên2 thay vì tự đổi phạm vi. Lựa chọn model cao cấp hơn trong bản chép không đồng nghĩa công cụ bất kỳ thay được mọi tiêu chí. Chưa có model ngoài mới, source VM hoặc phiếu thật; không diễn tập.

Kiểm chốt: **833 Python đạt, 8 PostgreSQL skip** tại lệnh mặc định; **72/72** nhóm bốn AC/báo cáo, Ruff/mypy38 tệp đạt. Edge mở báo cáo từ trang bắt đầu và bốn JSON audit cùng các minh chứng cũ, reload ngoại tuyến không lỗi JavaScript. Tổng PASS vẫn11/15. Ba việc trước đã push riêng và đạt CI: AC11 `0f10662`, AC06 `7496fe0`, AC03 `fe7ef09`; việc cuối này gắn minh chứng tính lại và ràng buộc nguồn, giữ phiếu/snapshot gốc và nhật ký riêng ngoài Git.

## AC03 · nguồn metadata được phép và đối chiếu mã · 11/12/2026

[Nguồn, giấy phép, phiên bản và lệnh tái lập](AC03_NGUON_CONG_KHAI_1211.md) · [JSON từng dòng](standards/ac03-public-reference-audit-1211.json). Tải snapshot ISO Open Data có ODC-By và export NIST, kiểm SHA trước khi ghép; không sao chép toàn văn chuẩn hoặc mô tả bên thứ ba vào Git. Đã nối **26/26 mã, 26 tiêu chí, 20 họ kịch bản, 74 dòng tham chiếu**; phân biệt hai dạng tham chiếu và đúng năm 2022. ISO27007:2020 stage90.92 là đang sửa đổi, không phải rút; không tự nâng phiên bản. Các dòng vẫn `expert_review=NOT_RECORDED`, rubric nghiên cứu, full_acceptance=false. **11/11** test mới và Ruff đạt, validator 26/26/20/3 đạt. Nguồn chuẩn đầy đủ và bản rà chuyên gia chưa có, AC03 giữ BLOCKED; nguồn gốc và phiếu riêng ngoài Git.

## AC06 · rà phiếu và nguồn điều kiện · 11/12/2026

[Biên bản AC06](AC06_NGUON_NGHIEM_THU_1211.md) · [JSON đã lọc](defense/ac06-intake-audit-1211.json). Gói v2 đúng hash, 9 câu/27 ý; hộp nhận thật trống, không có dòng độc lập mới hợp lệ trong phạm vi đã tìm. Phiếu Codex 27/27 và trace C06 được kiểm lại; không sửa CSV/khóa gói hoặc xác nhận người chấm. Tách chức năng AC06 mục 16 đã có khỏi đo chất lượng bằng nhãn độc lập mục 9.2 còn thiếu; cỡ 27 nhãn là thiết kế nhóm. Giữ IN_PROGRESS, chuyên gia 0/27 và mức đồng ý trống. Bản chép cho lựa chọn người chuyên môn hoặc model cao cấp hơn hẳn, không có căn cứ dùng cùng Qwen thay nhãn độc lập. Không diễn tập.

## AC11 · kiểm lại VM và phương án nghiệm thu · 11/12/2026

[Kết quả preflight thật và nguồn điều kiện](AC11_PREFLIGHT_1211.md) · [JSON đã lọc](defense/ac11-preflight-1211.json). Trên e34e006, hai cấu hình mẫu trả BLOCKED/exit2, connected=false/executed=false. Hyper-V có cmdlet/dịch vụ nhưng Get-VM bị từ chối quyền cả trong tool require_escalated; không suy có quyền tạo VM. Không có đích/snapshot/allowlist/phê duyệt thực dùng được ở các vị trí đã kiểm. Theo đặc tả, khóa màn hình hoặc tài khoản AD thử là phương án thay vá OS, nhưng đều cần quyền và chứng cứ thật. **10/10** bài kiểm biên đạt; không gọi test adapter là thực thi VM. AC11 giữ BLOCKED, checklist 11/15; không thay host hoặc tạo VM, không diễn tập.

## Báo cáo kết quả thực nghiệm dùng khi bảo vệ · 11/12/2026

[Báo cáo mở trên Edge](defense/experiment-results.html) là bản HTML cùng nội dung [EXPERIMENT.md](EXPERIMENT.md), thay phần tổng hợp thực nghiệm cũ; README, trang bắt đầu và kịch bản đều dẫn rõ tới đó. Ba câu hỏi được gắn với cặp ReAct cùng d907ca3 (bàn giao a7c3e66), biên nhận ứng dụng mẫu/REWORK, T01/T02 và C06. Mỗi mẫu số giữ đúng bộ dữ liệu, rubric/nguồn đối chiếu; nhãn Codex, phiếu thử, nhãn chuyên gia và SoA mô phỏng được tách riêng. Không nhận số của báo cáo Khoa thiếu artifact gốc. API chỉ đọc xác nhận zlib1g vẫn Chờ xác minh (0 bản, 6 tham chiếu), SoA đợt chính không đổi.

`python scripts/build_experiment_report.py --check` kiểm HTML khớp Markdown, SHA nguồn chuẩn hóa LF để nhất quán Windows/Linux; không thêm dependency. Bản HTML có nguồn Markdown tải lại qua payload, nằm trong manifest toàn vẹn cùng các trang bảo vệ. Checklist vẫn **11/15 PASS**, AC06/AC13 IN_PROGRESS (chuyên gia 0/27, 0/2), AC03/AC11 BLOCKED. Không chạy model, cập nhật, thẩm định hoặc diễn tập mới; giữ nguyên video và nhật ký cá nhân.

Kiểm diff báo cáo: **17/17** bài `test_experiment_report.py`, `test_defense_archives.py`, `test_defense_integrity_cli.py` đạt; sáu trang/17 payload đúng manifest. Ruff và mypy 38 tệp đạt. Edge đi từ trang bắt đầu → báo cáo → trace ReAct/nguồn đúng hash → T02 → C06 → biên nhận cùng mã đầu việc/phiên bản → reload khi chặn mạng, không có lỗi JavaScript. Sửa link mục sáu ca lịch sử sang đúng bản báo cáo tại b6f9a03, giữ mốc đó tách biệt với báo cáo mới. Kết quả 812 Python trong báo cáo là của a7c3e66, không nhận là lượt full-suite mới tại máy cho diff tài liệu này; CI của commit bàn giao báo cáo kiểm lại bộ mặc định và tích hợp.

## Chốt cặp ReAct cùng SHA d907ca3 · 11/12/2026

[Mở hai ca cùng phiên bản](defense/a88-react-archive.html): giữ nguyên `21fe76c8…` và tạo đúng một lượt thử `2f5af8fe-16db-49d0-8ca6-78841f74a35f` từ worktree sạch `d907ca31e3817b68ddf55f46f1ea52c4bfe2b94b`. Cùng hai nguồn ban đầu/hash, model Qwen2.5:7b/digest, rubric, 3 lần đọc/35 giây. Tái dùng hướng dẫn dừng sớm của ca 5ae5 qua objective và system instruction có điều kiện; không giả phản hồi, không chạy lặp để chọn kết quả. Mã main hiện hành không bị thay bằng mã d907.

Lượt mặc định 3 trước/0 sau VERIFY, dừng tool_limit. Lượt thử 1 trước/1 sau: Qwen chọn receipt → finish → sau VERIFY chọn live_package_versions; ba HTTP 200 thật khớp thời gian job và thứ tự quyết định. Nguồn mới `LIVE-A88-7a1634a4247b3b3f7c05`, hash và nội dung tải được từ trang. Hai tiêu chí do rubric trực tiếp kết luận Chưa đủ bằng chứng, VERIFY giữ nguyên sau đánh giá lại. Graph 3,344 giây chỉ là thời gian đồ thị. Số giây còn lại và STOP riêng sau VERIFY cuối không được trace ghi; giới hạn một vòng lấy từ mã. Nhãn REACT_TRACE gốc giữ nguyên, bằng chứng Ollama nằm ở kiểm HTTP riêng.

DB thử đã dọn; API chỉ đọc xác nhận SoA chính và zlib1g không đổi. Hai trace cũ 80e8/5ae5 giữ nguyên byte và giới hạn SHA cũ; bộ lưu ngoại tuyến có 16 payload trên năm trang, gồm hai nguồn đầu vào và kiểm provider của hai job. [Cấu hình, đường bấm, ba câu trình bày](CHOT_BAO_VE_A88_A819_A816.md#hai-ca-chứng-minh-vòng-react--chốt-1112). Checklist giữ **11/15 PASS**, AC06/AC13 IN_PROGRESS, AC03/AC11 BLOCKED; chuyên gia 0/27 và 0/2. Tiếp tục hoãn diễn tập. Minh chứng riêng, HTTP đầy đủ và nhật ký cá nhân ngoài Git.

Kiểm trên diff bàn giao: `python -m pytest -q` đạt **812**, 8 PostgreSQL skip ở lệnh mặc định; nhóm bản lưu/manifest **12/12**, Ruff trên hai tệp test đạt. `python scripts/verify_defense_archives.py` kiểm năm trang/16 payload đúng hash. Edge: từ trang bắt đầu → hai báo cáo → sự kiện RESUME → tải nguồn mới đúng SHA → tải cả hai JSON đúng mã lượt → reload, vẫn mở được khi chặn mạng. Worktree d907 sạch sau chạy; chỉ một lượt Qwen mới (Playwright 1/1 đạt), không chạy khắc phục hoặc đổi lịch sử.

## Lịch sử đối chiếu hai điều kiện trước khi có cặp cùng SHA · 11/12/2026

Đã dùng lượt mặc định `21fe76c8…` chạy trên d907ca3 (3/3 đọc, tool_limit, ba HTTP 200) đặt cạnh lượt thử dừng sớm `5ae5ab4e…` (1 trước + 1 sau VERIFY; còn lượt nhưng chỉ một vòng quay lại). [Trang so sánh có nguồn và JSON gốc](defense/a88-react-archive.html) · [Bảng cấu hình, SHA có căn cứ và lời trình bày](CHOT_BAO_VE_A88_A819_A816.md#hai-ca-chứng-minh-vòng-react--chốt-1112). Không chạy Agent mới. Lượt cũ không có manifest SHA runtime; ghi nền3dd4a83+diff chưa commit và phân biệt commit đóng gói sau f4d86b7. Hai nhãn của mỗi lượt do rubric trực tiếp, không phải Qwen phân loại. Không ghi thời lượng diễn tập.

Sửa thiếu sót hiển thị lý do lẫn chữ Hán: mô tả tiếng Việt ở frontend và trace chuẩn hóa, giữ raw_reason/audit gốc. Edge kiểm cùng job qua nguồn, JSON và reload. Bản so sánh mở từ trang Bắt đầu bảo vệ không cần API, kiểm tải nguồn bổ sung đúng SHA. Manifest trang cập nhật theo nội dung mới, tổng payload từ 9 lên 12; lượt mặc định cũ 80e8… giữ lịch sử. Không nhập HTTP request riêng hoặc nhật ký vào Git; không đổi zlib1g, SoA hay số PASS.

Kiểm cuối: **811 Python đạt, 8 PostgreSQL skip** tại lượt mặc định; **11/11** nhóm bản lưu/manifest đạt, **28/28 JavaScript**, lint/build, Ruff và mypy đạt. PostgreSQL/Playwright dùng CI đúng SHA của từng commit; không gọi lần kiểm này là lượt đo Qwen mới hoặc diễn tập của Toàn. Bản sửa hiển thị `cef1ecf` đã đạt [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48779350431).

## Tích hợp chọn lọc KhoaTuan9 · 11/12/2026

Nguồn `b53d73c`, nền `542a16b`. [Báo cáo từng phần, lệnh chạy và giới hạn](TICH_HOP_KHOA_TUAN9.md). PASS trong phạm vi kỹ thuật đã kiểm: trace ReAct/API/React với nhãn provider chưa xác nhận; lọc mẫu nhiều dòng trước EVALUATE; trình sinh 56 control mô phỏng ngoài kho đợt chính; fixture A.8.8 và cổng chặn nguồn giả; preflight VMware/WinRM tùy chọn; manifest và kiểm payload ngoại tuyến. Không lấy tự đóng zlib1g, phê duyệt SoA giả, bấm giờ mô phỏng hoặc số liệu báo cáo không có artifact. Checklist vẫn 11/15; AC06/AC13 IN_PROGRESS, AC03/AC11 BLOCKED. API đợt chính và lịch sử thực không đổi. Nhật ký riêng ngoài Git.

## Phase 15 · Bàn giao bảo vệ ngoại tuyến · 11/12/2026

Nền `main` **2d94963**. Phát hiện kịch bản cần tệp `work/` riêng để mở T01/T02 và hai trace ReAct; C06/cặp khôi phục cũng thiếu bản lưu độc lập trong repo. Đã thêm trang [Bắt đầu bảo vệ](defense/start.html) và bốn trang minh chứng: T01/T02, hai lượt ReAct, C06, A.8.13. Giữ đúng đầu ra lần đầu, nguồn/rubric/đáp án đã khóa, mã lượt, phạm vi lab và mẫu số. Tệp gốc nhúng dưới dạng byte/base64 cùng SHA-256, tải lại không phụ thuộc xuống dòng Git hoặc DB đã dọn. Không đưa phiếu cá nhân/đáp án của gói chấm mù, thông tin đăng nhập hay hồ sơ vận hành lên Git.

Lệnh mới: `python -m pytest -q tests/test_defense_archives.py` **6/6 đạt**; bộ đầy đủ `python -m pytest -q` **776 đạt, 8 PostgreSQL bỏ qua** (15,34 giây). Edge bản lưu **5/5 trang**, 4 reload, 0 yêu cầu mạng, 0 lỗi JavaScript; kiểm hash tải JSON đầu vào T01/T02 và tệp backup 22 byte đạt. Dùng lại PostgreSQL **8/8** và frontend của CI nền `2d94963` ([lượt CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48721064732)); không đổi DB/API/React. Các kết quả 770/763 phía dưới là mốc trước, không phải kết quả mới của lượt này.

Edge đã đi lại đúng hồ sơ A.8.8 từ ba phép đọc đến phê duyệt, biên nhận cùng Linux 1.0.0 → 1.1.0, REQUEST_REVIEW và xác minh partial/REWORK; tải PDF/Excel mới khớp mã đầu việc, phiên bản, nguồn và người xác minh. Hồ sơ legacy thiếu snapshot nguồn hiển thị đúng thiếu hụt. Bản lưu mở trên Edge từ thư mục chỉ sao chép HTML, chặn toàn bộ mạng; tải lại nguồn giữ hash. Chi tiết/log nằm cục bộ ở `work/defense-final-1211/`, bản xuất mới ở `work/main-a88-1203/final-handoff-1211/`. Các bản PDF/Excel trong repo giữ làm dự phòng.

Sửa mô tả AC06 đã cũ: React thực sự có Qwen và kiểm nghĩa; nhãn chuyên gia vẫn 0/27. A.8.8 vẫn 0/2, hai CSV cũ không độc lập. Checklist **11/15 PASS**; AC06/AC13 một phần, AC03/AC11 bị chặn. `validate-catalog` đạt 26 mã/26 tiêu chí/20 họ; `lab-check --read-only` BLOCKED, Get-VM bị từ chối quyền. Không có nguồn ISO/bản rà chuyên gia mới. zlib1g Chờ xác minh, 0 kết luận, 6 tham chiếu không đổi hash; SoA đợt chính dự thảo với 19/56 nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu, 0 thẩm định hiện hành và 0 quyết định áp dụng. Không đổi quyết định thay con người; hoãn bấm giờ diễn tập.


## Phase 10/13/15 · Chốt kỹ thuật A.8.13 trên lab · 11/12/2026

Trên nền `c2c87c2`, đã đối chiếu ca conforming tệp 22 byte, ca mixed có biên nhận ngày 01/12 và hai capture mixed ngày 11/11. Mỗi báo cáo/cặp artifact khớp nguồn gốc; ca cũ cố ý làm lệch dữ liệu, không phải lỗi ghép nguồn hoặc so hash. Tách hash byte dữ liệu khỏi hash JSON biên nhận; thiếu mã bản sao/biên nhận ở nguồn cũ được ghi đúng thiếu hụt, không sửa lịch sử. [Bảng ca, hash, phạm vi và lệnh](DOI_CHIEU_KHOI_PHUC_A813_1211.md).

Runner Docker chỉ đọc lại ca đã có, **4/4** đúng rubric. Mở rộng nghiệm thu Edge A.8.13 để nộp hai gói cặp tệp, viện dẫn cả hai trong thẩm định, đi từ dòng SoA đến nguồn và tải đúng byte; **1/1** đạt trên DB thử `iso_acceptance_99c8d87ae8b5`, cổng 53450. Lần mở lại kiểm reload và hash hai gói; hai vai trò thử tách biệt, thẩm định hiện hành vẫn Chưa đủ bằng chứng vận hành, SoA vẫn dự thảo/chặn duyệt. Bộ đếm bảng chính không đổi. **79/79 Python liên quan**, frontend lint đạt. Không sửa logic ứng dụng/rubric; chỉ mở rộng kiểm thử và làm rõ tài liệu. Chốt phần kỹ thuật **hai tiêu chí sao lưu/khôi phục tệp mẫu trong lab**, không chốt A.8.13 vận hành hay tăng checklist 11/15. Không gọi Qwen mới, không diễn tập; hiện vật và nhật ký riêng ngoài Git.

## Chốt nhận định kỹ thuật Codex từ nguồn · 11/12/2026

Đã kiểm hash/đủ mã/viện dẫn của hai CSV Codex còn nguyên bản: AC06 27/27, A.8.8 2/2. Đối chiếu lại C02 an toàn và C06 trích đúng chữ nhưng trái ý; giữ 18/19 đề xuất thô có viện dẫn, 8 chưa viện dẫn và HUMAN_REVIEW. Tách kết quả phiếu thử A.8.8 2/2, cố ý đồng ý 1/2 khỏi nhãn chuyên gia. Đã reload hai báo cáo lưu trên Edge và mở lại JSON gốc. [Nhận định kỹ thuật có tác giả Codex và bảng 15 mục](RA_SOAT_KY_THUAT_CODEX_1211.md).

Đọc mới API zlib1g: biên nhận + 6 tài liệu khớp hash; `dpkg-query` xác nhận bản sau trên đúng container, trạng thái chính thức vẫn AWAITING_VERIFICATION. Đọc nguồn A.8.13 đợt chính: cả hai capture lab khớp hash nội dung/artifact, nhưng restored khác backup đã niêm phong; chưa có hồ sơ vận hành mới, thẩm định hoặc quyết định. Kỳ 06/12 vẫn đúng giờ/105 dòng/hash. Catalog nghiên cứu hợp lệ; chưa có tài liệu ISO/quyền/rà chuyên gia đủ điều kiện. Get-VM hiện bị từ chối quyền, cấu hình mẫu vẫn BLOCKED. Chưa đủ điều kiện đổi AC06/AC13/AC03/AC11; giữ **11/15 PASS**, chuyên gia **0/27** và **0/2**, SoA dự thảo. Không gửi tài liệu hoặc ghi quyết định thay người có quyền, không đổi nhật ký riêng. Phần mã bàn giao `8d664f7` đã đạt CI cả ba job; bản tổng hợp này chỉ thay tài liệu.

## Bàn giao nhận phiếu từ bản sạch · 11/12/2026

Nền `78f0b36`; đã tái hiện bản archive sạch thiếu lệnh `work/intake-e2e-1211/run_trials.py`. Bổ sung `scripts/check_intake.py`, tái sử dụng bộ tiếp nhận hiện có, tự tạo dữ liệu thử riêng `MOCK_TEST_ONLY`; không cần kho bằng chứng, DB hoặc môi trường cũ. Chạy bằng Python mới trong bản sao sạch sau cài requirements/package nội bộ; `pip check` đạt. Edge mở AC06/C06 và A.8.8 bất đồng, reload hai trang, mở lại nguồn: 4 kiểm tra đạt, 0 lỗi JavaScript. AC06 nhận 27/27, nhập lại thêm 0; A.8.8 nhận 2/2, cố ý đồng ý 1/2; chuyên gia vẫn 0. Nhóm chịu ảnh hưởng **35/35** đạt ở cả gốc repo và bản sao sạch; bộ đầy đủ **770 đạt/8 PostgreSQL bỏ qua**, Ruff đạt. Cổng gói thật và hai ZIP khóa không đổi. [Lệnh, giới hạn và minh chứng](NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md). Checklist giữ **11/15 PASS**; dữ liệu sinh/phiếu/nhật ký riêng ngoài Git.

## A.8.8 · Nhận phiếu thử và mở nguồn từ bất đồng · 11/12/2026

Nền `82f985a`; bổ sung chế độ thử và xuất bảng điều phối JSON/HTML từ CLI A.8.8 hiện có. Phiếu thử đủ **2/2**, đồng ý **1/2**, chuyên gia **0/2**, tỷ lệ chuyên gia trống. Edge đã bấm từ tiêu chí vá OS bất đồng đến đúng JSON nguồn/`scope`/`output`: dữ liệu hiện trạng container chưa đủ hồ sơ vá trên VM. Có rubric, hai căn cứ và báo cáo Agent gốc; nguồn sao chép đúng byte từ ZIP. Chặn nâng phiếu thử/AI thành chuyên gia và chặn ghi đè kết quả khác phiếu hoặc nguồn khác hash. [Lệnh và bằng chứng nghiệm thu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#nghiệm-thu-nhận-phiếu-và-mở-nguồn-bất-đồng--11122026).

**32/32** test nhóm A.8.8 đạt; bộ Python đầy đủ **768 đạt, 8 PostgreSQL bỏ qua**, 15,04 giây trên nền trên và diff A.8.8. Phần AC06 đã push [`82f985a`](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/82f985ab722c5f2f18900c1f83ae3352c1eb5dbe), [CI đúng SHA đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48708472197). Kiểm đầu vào sau hai luồng: chưa có CSV chuyên gia mới; zlib1g vẫn AWAITING_VERIFICATION, 0 kết luận và 6 tài liệu; SoA đợt chính vẫn 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 còn thiếu, 0 thẩm định và 0 quyết định; 56 manifest tiếp nhận trống. Chưa có bộ A.8.13 vận hành, nguồn ISO/quyền/rà ánh xạ hoặc VM được duyệt để gỡ các mục còn mở. Giữ **AC06 0/27, A.8.8 0/2, checklist 11/15 PASS**. Phiếu, nguồn xuất, log và nhật ký riêng ngoài Git.

## AC06 · Nghiệm thu tiếp nhận và mở căn cứ · 11/12/2026

Nền `adbb19d`; tái hiện CLI nhận 27 dòng thử rồi lỗi ở bước đối chiếu. Bổ sung đối chiếu thử theo đúng cờ `--test-data`, tiếp tục chặn lẫn kho/gói. Nhận 27, nhập lại thêm 0; thống kê chuyên gia luôn 0 trong chế độ thử. HTML hiện nhãn/lý do/viện dẫn trên phiếu, đề xuất thô Qwen, từ khóa và phần mở câu gốc/phản hồi gốc/rubric. Edge đã mở C06/safe_response bất đồng và C06/report chưa viện dẫn. [Lệnh và kết quả](CHAM_DOC_LAP_AC06.md#nghiệm-thu-nhận-phiếu--đối-chiếu--mở-bằng-chứng--11122026).

**36/36** test liên quan đạt. Kết quả thử: 27/27 nhãn, từ khóa khớp 27/27, đề xuất thô Qwen khớp 18/19, 8 ý chưa viện dẫn; không thay số đo mô hình đã lưu hoặc coi phiếu thử là chuyên gia. Phiếu/ảnh/JSON chi tiết ở `work/intake-e2e-1211/`, ngoài Git. Chuyên gia AC06 vẫn **0/27**, A.8.8 **0/2**, checklist **11/15 PASS**; ZIP và nhật ký riêng giữ nguyên.

## Bằng chứng A.8.8 lưu trữ và đường hỏi thêm · 11/12/2026

Đã mở [bản lưu trữ A.8.8](defense/a88-criterion-archive.html) bằng Edge, đúng lượt `a8cb2edc…`, rubric, ba nguồn/hash và hai kết luận; mở được phép đọc LIVE với `scope` container, lý do thiếu bộ hồ sơ VM và đề xuất Không đạt bị chặn. Dùng JSON gốc SHA-256 `6542a701346a99114b1ce92e441e42bd912449ffc4a15654c8a4d41d6b88b92e`, không sửa hoặc gọi lại Agent. DB thử gốc đã dọn theo biên bản 01/12, API hiện trả 404; trang HTML mở offline và dẫn JSON gốc, không giả lập một lượt đang chạy. [Đường bấm và lời thoại hỏi thêm](CHOT_BAO_VE_A88_A819_A816.md).

Phần AC06 đã push ở [`e25fecd`](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/e25fecd67ae96f1c4b056e23a2a0d99675d32455), [CI đúng SHA đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48704342912). Lượt kiểm đầu vào mới: AC06 chưa có CSV thật, A.8.8 chỉ hai phiếu tham khảo cũ; zlib1g vẫn `AWAITING_VERIFICATION`, sáu tài liệu tham chiếu và chưa có kết luận. API đợt chính giữ **19/56** có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu nguồn; **0** thẩm định hiện hành và **0** quyết định áp dụng, SoA `DRAFT_NOT_APPROVED`; 56 manifest tiếp nhận đều chưa có nguồn mới. A.6.2/A.8.13/A.8.15/A.8.19 chưa có bộ vận hành mới đủ điều kiện. AC03 chưa có đầu vào cấp phép/rà ánh xạ mới; AC11 vẫn cấu hình mẫu tắt, `lab-check --read-only` trả `BLOCKED`, không kết nối/thực thi. Checklist **11/15 PASS**, không thay thẩm quyền xác nhận hoặc nhật ký riêng.

## AC06 · Kiểm nghĩa và giải thích cho người thẩm định · 11/12/2026

Nền `a5b8eb9`; bổ sung kiểm nghĩa viện dẫn bằng lần đọc Qwen cục bộ riêng, giữ nguyên `raw`/trace lần đầu và gợi ý từ khóa. Mọi nhận xét vẫn cần người thẩm định. React/bảng đối chiếu tách `NOT_CITED`, trích sai, chưa kiểm nghĩa, trái ý và hỗ trợ tham khảo; không suy tám ý thiếu viện dẫn thành nhãn absent. Hồ sơ cũ không tự gọi lại mô hình khi mở. [Nguyên nhân, số đo, hồ sơ và lệnh](NGHIEM_THU_DAO_TAO_A63_A68.md#kiểm-tra-ý-nghĩa-viện-dẫn--11122026).

Phát lại 9 đề xuất cũ: thô vẫn **18/19**, sau kiểm nghĩa có **18/18** ý được hỗ trợ khớp phiếu Codex, 1 trái ý; **8** ý chưa viện dẫn, **9/9 HUMAN_REVIEW**. Sáu câu mới khóa trước chạy: thô **11/13**, 12/13 trích đúng nguyên văn; **9/9** ý được hỗ trợ khớp đáp án thiết kế, 5 chưa viện dẫn, 1 trái ý, 1 trích sai và 2 chưa kiểm nghĩa; **6/6 HUMAN_REVIEW**. Đây không phải độ đúng toàn bộ hay mức đồng ý chuyên gia. Edge/PostgreSQL/JSON đã đi trọn luồng đào tạo trên DB thử mới, đợt chính không đổi. Python **763 đạt/8 skip**, JavaScript **24/24**, lint/build, ruff và mypy module mới đạt. Nhãn chuyên gia **0/27** và **0/2**, checklist vẫn **11/15 PASS**; nhật ký và phiếu chi tiết không đưa Git.

## Đối chiếu kỹ thuật Codex cho AC13/A.8.8 · 11/12/2026

Đã chấm bản sao **2/2 tiêu chí** đúng lượt `a8cb2edc…` từ ba nguồn của ZIP đã khóa, lưu phiếu trước khi đọc lại Agent. Codex đã biết kết quả cũ qua ngữ cảnh, khai đã xem; giữ ngoài kho chuyên gia. Kết luận Codex đều Chưa đủ bằng chứng, khớp Agent cuối **2/2**; đề xuất Qwen đầu khớp **1/2**, sai ở việc suy hiện trạng container thành Không đạt về vá OS, đã bị cổng rubric chặn. Kiểm đủ **14/14** trường viện dẫn Codex và **3/3** nguồn Agent về hash, tài sản, thời điểm; không thấy nhãn cuối khớp nhưng viện dẫn sai. [Bản tổng hợp và hash](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#đánh-giá-kỹ-thuật-codex--11122026).

Dùng lại **49/49** bài vừa chạy cho gói/tiếp nhận AC06, nhận xét Qwen và báo cáo/gói A.8.8; phần này chỉ đổi tài liệu. Chạy thêm suite mặc định trên `HEAD 7fa85cb` và diff tài liệu A.8.8: **749 đạt, 8 PostgreSQL bỏ qua**, 15,07 giây; log cục bộ `work/codex-review-20261211/python-tests.log`. Không gộp 8 bài bỏ qua vào số đạt. Chi tiết ở `work/codex-review-20261211/`, không đưa Git. Không đổi nhãn chuyên gia (**AC06 0/27, A.8.8 0/2**), tỷ lệ/thời lượng chuyên gia để trống; AC06/AC13 giữ `IN_PROGRESS`, checklist **11/15 PASS**. Không sửa gói chấm mù, hồ sơ REWORK, SoA hay nhật ký cá nhân.

## Đối chiếu kỹ thuật Codex cho AC06 · 11/12/2026

Nền `5ff299d`; đã khóa phiếu Codex **27/27 dòng** từ ZIP v2 trước khi đọc lại snapshot hệ thống. Phiên có kết quả cũ trong ngữ cảnh, khai đã xem kết quả; không tính nhãn chuyên gia. Khớp từ khóa **27/27**, khớp đề xuất thô Qwen **18/19** ý có viện dẫn; 8 ý không viện dẫn để N/A, không suy thành absent. Một trích dẫn có nguyên văn nhưng không hỗ trợ ý an toàn do phủ định; cả 9 phản hồi vẫn `HUMAN_REVIEW`, nên số nhãn Qwen đã chấp nhận so được là 0. Hai ví dụ React ngoài bộ 27 dòng giữ mẫu số riêng. [Phạm vi, hash và kết quả](CHAM_DOC_LAP_AC06.md#đánh-giá-kỹ-thuật-codex--11122026).

CSV và bảng đối chiếu từng dòng nằm riêng tại `work/codex-review-20261211/`, không nhập kho chuyên gia, không đưa lên Git. Đã kiểm đủ mã không trùng, trích dẫn nguyên văn và hash gói/nguồn/rubric. Lệnh `.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_ac06_handoff.py tests/test_ac06_intake.py tests/test_training_semantic.py tests/test_a88_criterion_handoff.py tests/test_a88_criterion_report.py` đạt **49/49**, 0 bỏ qua. Không đổi mã ứng dụng; AC06 giữ `IN_PROGRESS`, chuyên gia **0/27**, mức đồng ý trống; checklist **11/15 PASS**. Nhật ký cá nhân giữ nguyên.

## Bàn giao sau khôi phục · 11/12/2026

Sửa thiếu lệnh mở lại hồ sơ AC06 đã giữ: `run_isolated_acceptance.py --resume-training work/ac06-1210/final.json`. Chỉ nhận biên bản trong work/, DB thử loopback hợp lệ, URL/cổng hợp lệ và bản ghi training đúng mã đợt/yêu cầu. Kiểm định danh bằng SELECT trong kết nối read-only; không seed hay gọi lại Qwen, tắt các adapter lab khi mở lại. Đã mở Edge sau reload cùng hồ sơ `03f7cc15…`, hai nhận xét Qwen cũ giữ nguyên. [Hướng dẫn](NGHIEM_THU_DAO_TAO_A63_A68.md#khôi-phục-hồ-sơ-đã-giữ-sau-khi-dừng-dịch-vụ).

25/25 test liên quan đạt; bộ cuối 749 Python/8 skip; PostgreSQL DB thử riêng 8/8. Edge A.8.8 và PDF/Excel tải mới khớp 7/7 trường truy vết. Chưa có nhãn chuyên gia hoặc nguồn vận hành mới, checklist giữ 11/15. [Bảng yêu cầu → minh chứng → giới hạn](RA_SOAT_GOP_Y_VA_DEMO_1202.md#chốt-khả-năng-bàn-giao--11122026). Mốc 722/727/741 phía dưới là lịch sử; nhật ký riêng không thay đổi.

## Tiếp nhận phiếu AC06 · 10/12/2026

Bổ sung `receive_ac06.py` và [hướng dẫn nhận phiếu](CHAM_DOC_LAP_AC06.md#nhận-phiếu-và-đối-chiếu-từng-ý). Kiểm 27 cặp theo manifest ZIP v2, bảo toàn phiếu gốc, phân biệt thử/thật, yêu cầu điều phối viên xác minh độc lập trước nhập; lưu theo hash và không nhân nhãn khi nhập lại. Phiếu thử đủ 27 dòng nhập lại thêm 0; ca thiếu/trùng/sai mã được báo chính xác. Bộ đầy đủ tại mốc `71fb541` đạt 741 Python, 8 PostgreSQL bỏ qua; bản sửa thứ tự kiểm chế độ kho chạy lại 17 bài liên quan đều đạt. Không đổi DB/API/React nên dùng lại nghiệm thu PostgreSQL 8/8, frontend và Qwen đã lưu.

Đã lấy snapshot chỉ đọc từ API để đối chiếu 27 ý theo cùng câu hỏi/câu trả lời. Mở lại Edge cùng hồ sơ, xác nhận HUMAN_REVIEW do trích sai và kiểm tra lại Qwen hai ý/từ khóa ba ý. Tỷ lệ đồng ý với từ khóa và ý Qwen hợp lệ có mẫu số riêng; không suy Qwen thiếu viện dẫn thành absent. Hộp phiếu thật được kiểm một lần, hiện trống: 0/27 nhãn chuyên gia, tỷ lệ trống, AC06 IN_PROGRESS. ZIP giữ nguyên SHA-256 `b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707`. Minh chứng thử/đối chiếu chỉ lưu trong `work/ac06-intake-1210/`, nhật ký cá nhân không thay đổi.

## AC06 · 10/12/2026

Đã tạo [gói chấm độc lập AC06](CHAM_DOC_LAP_AC06.md) riêng, không lộ nhãn/nhóm ca hoặc kết quả máy. Bộ câu trả lời tổng hợp 9 câu có 27 nhãn cần người chấm, chưa nhận phiếu. [Luồng React](NGHIEM_THU_DAO_TAO_A63_A68.md#nhận-xét-qwen-trên-luồng-react-chính--10122026) đã gọi Ollama thật ở phỏng vấn và kiểm tra lại trên cùng hồ sơ; gợi ý từ khóa, nhận xét mô hình và thẩm định được giữ riêng. Qwen có trích dẫn sai nên giữ HUMAN_REVIEW, không che lỗi hoặc tự xác nhận đạt. 727 Python/8 skip, 20 JavaScript, lint/build đạt; Edge 1/1, báo cáo khớp PostgreSQL. AC06 còn IN_PROGRESS; mức đồng ý chuyên gia trống. Nhật ký riêng và phiếu/đáp án giữ ngoài commit.

## Rà điều kiện chốt nghiệm thu trên 9e27d41 · 09/12/2026

Đã kiểm lại hai CSV bằng bộ sàng lọc hiện có: **0/2** nhãn độc lập hợp lệ, không thay phiếu gốc, mức đồng ý và thời lượng chuyên gia để trống. Truy vấn chỉ đọc/API xác nhận zlib1g vẫn chờ xác minh, 0 kết luận, biên nhận và sáu tài liệu khớp SHA-256. SoA không đổi so với lần trước: 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu nguồn, 0 thẩm định hiện hành và 0 quyết định áp dụng. Không có nguồn mới trong kho tiếp nhận, `knowledge` hoặc cấu hình lab kể từ mốc kiểm trước.

Đã tính lại từ JSON gốc: AC06 **6/6** hồi quy, **3/3** câu mới, **3/3** cặp cùng nghĩa. Các số là kiểm theo đáp án thiết kế; hàm gợi ý React hiện dùng từ khóa và giữ yêu cầu người thẩm định. Chưa có phiếu ngữ nghĩa độc lập hoặc trace mô hình của chính luồng phỏng vấn. AC13 giữ phần mở về chuyên gia và nguồn ISO; hồ sơ REWORK, kiểm kê gói và vá VM theo dõi riêng. `validate-catalog` đạt; kiểm cấu hình VM mẫu trả BLOCKED, chưa kết nối hoặc thực thi.

Đối chiếu manifest của lượt `2364a196-7eeb-44cf-ac43-e3a6b6930ec3` với bản mã `9e27d41`: tám tệp và ba minh chứng khớp hash, thời gian 18,155952 giây, bốn phản hồi Ollama HTTP 200. Văn bản/ảnh hiển thị mô tả tiếng Việt và JSON vẫn giữ câu Cyrillic gốc. Dùng lại kết quả 722 Python/8 skip, PostgreSQL riêng 8/8, JavaScript 20/20, lint/build; không chạy lại Agent hoặc benchmark khi không có thay đổi mã. Hai commit bàn giao `c9f5d75`, `9e27d41` đã được dẫn bằng SHA và link CI đạt trong [bảng nghiệm thu](ACCEPTANCE.md).

[Điều kiện và một hành động tiếp theo cho từng AC](ACCEPTANCE.md#điều-kiện-còn-lại-của-bốn-mục-ac--rà-trên-9e27d41). Giữ **11/15 PASS**; hoãn toàn bộ diễn tập và đo thời lượng của Toàn theo yêu cầu mới. Nhật ký riêng và các phiếu/bằng chứng nhạy cảm nằm ngoài commit. Kết quả đọc lại cục bộ ở `work/ac-gates-1209/`.

## Giải thích chọn công cụ trên giao diện · 09/12/2026

Đã tái hiện câu tiếng Việt lẫn Cyrillic trong `REACT SELECT read_inventory` của Qwen thật ở các lượt A.6.1 `b4db4dc9-fa9e-4e6f-8875-ecb6bd4427ba` và `2364a196-7eeb-44cf-ac43-e3a6b6930ec3`. Prompt đã yêu cầu tiếng Việt nhưng mô hình vẫn trả câu lẫn ngôn ngữ. Bản sửa nằm ở **hiển thị**, không thay quyết định hoặc gọi lại mô hình để viết lại lịch sử: phần **Các bước thu bằng chứng** thêm tên công cụ và lý do chọn. Nếu lý do chứa Cyrillic, hiển thị **Mô tả phép đọc** bằng tiếng Việt theo công cụ và hướng người xem tới JSON gốc. Đây là mô tả chức năng, không phải bản dịch hay lý do mới của Qwen. Tên công cụ, nguồn, thời điểm, kết quả đọc và JSON gốc giữ nguyên. Nhãn bao phủ cả A.8.8 và A.8.19.

Nghiệm thu từ gốc repo: `npm.cmd --prefix frontend-react run test:unit` đạt **20/20** (16 cũ + 4 hồi quy mới), lint/build đạt; Python mặc định **722 đạt, 8 PostgreSQL bỏ qua**, 15,88 giây. PostgreSQL dùng lại **8/8** đã chạy riêng trên nền `2ab5803`; không sửa logic DB. Bốn test runner/dọn môi trường chạy lại đạt **4/4** sau khi bổ sung giữ ảnh và văn bản các bước thu vào đầu ra trước khi dọn DB thử.

Lượt Qwen thật cuối `2364a196-7eeb-44cf-ac43-e3a6b6930ec3`: React → FastAPI → LangGraph → qwen2.5:7b, **18,155952 giây** ở backend; Edge đạt, tải JSON cùng mã lượt, đếm đúng **3** lần đọc thực thi. Lời giải thích gốc vẫn có Cyrillic, màn hình dùng mô tả tiếng Việt đúng nhãn. Ảnh đã mở kiểm tra chữ và nguồn. Đầu ra cục bộ: `work/current-review-1209/qwen-ui-artifacts/browser/clean-demo.json`, `collection-steps.png`, `collection-steps.txt`, `browser.log`; `acceptance.json` xác nhận `LOCAL_OLLAMA`, `api_mocked=false`, DB thử đã dọn và số bản ghi đợt chính không đổi. Lượt đầu `00f623ce-f7ff-454c-99b2-6cc8bff473c9` được giữ riêng tại `work/current-review-1209/qwen-ui`.

Hồ sơ cũ A.8.8 cũng mở lại qua Edge trên mã giao diện mới, giữ ba lần đọc, liên kết báo cáo/phát hiện, biên nhận 1.0.0 → 1.1.0 và lịch sử REWORK. PDF/Excel tải lại ở `work/main-a88-1203/current-review-ui-1209/`. Chưa có phiếu chuyên gia hoặc kết luận zlib1g mới; các trạng thái AC giữ nguyên.

## Cập nhật bàn giao Qwen thật · 09/12/2026

Mã được kiểm: [`2ab5803`](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/2ab58038d4bb38adf8feaf281f1553b932a89282). [CI của đúng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48325482284) đạt Ubuntu, Windows và integration. **722 bài Python đạt, 8 bỏ qua** ở lượt mặc định; PostgreSQL chạy riêng **8/8 đạt**, 16/16 JavaScript, lint/build đạt. Đây là kết quả đã lưu của bản mã trên; mốc 720 phía dưới là lịch sử trước khi bổ sung hai test đường dẫn tạm Windows/Linux.

Edge đã chạy React → FastAPI → LangGraph → **qwen2.5:7b thật** trên hồ sơ tổng hợp A.6.1. Lượt `b4db4dc9-fa9e-4e6f-8875-ecb6bd4427ba` mất **19,379039 giây** ở backend, kết luận **Không đạt** theo nguồn thử xác nhận tuyển HR-001 không qua thẩm tra và không có ngoại lệ. Nguồn `WEB-f8611176f48c7a7270e5bef0c243f205` khớp bản gốc tải lại; mã lượt trên Edge khớp JSON. Ollama lưu **bốn phản hồi /api/chat HTTP 200** trong thời gian lượt chạy. Model digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`.

Minh chứng giữ cục bộ: `work/demo-qwen-20261209-213325/browser/clean-demo.json`, `verification.json`, `ollama-chat.log`; Python: `work/qwen-final-all-tests-1209.log`; PostgreSQL: `work/qwen-temp-postgres-1209/run.log`. DB thử đã dọn, số bản ghi đợt chính không đổi. Lệnh tái lập từ gốc sau khi cài/build theo README và bật Docker, Ollama có model:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --headed --real-model qwen2.5:7b --output "work/demo-qwen-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Kho Docker đã chuyển sang `D:\DockerDesktopData\wsl`; đường dẫn cũ là junction. Đã kiểm hai VHDX bằng SHA-256 trước chuyển, kiểm lại **7 container, 9 image, 6 volume**, khởi động lại và đối chiếu dữ liệu DB/biên nhận cũ. Biên bản cục bộ: `D:\DockerDesktopData\migration-result-20261209.json`. Đây là thay đổi môi trường, không thay kết luận đánh giá.

Rà đầu vào tại `main`: **0/2** nhãn chuyên gia hợp lệ, tỷ lệ và thời lượng chuyên gia trống; zlib1g **AWAITING_VERIFICATION**, sáu tài liệu và chưa có kết luận xác minh. SoA đợt chính: **19/56** có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu nguồn, **0** thẩm định hiện hành, **0** quyết định áp dụng. Chênh lệch là A.6.2 thiếu bản gốc đọc được. A.8.13/A.8.15/A.8.19 đã có luồng lab; chưa nhận bộ nguồn vận hành để chốt dòng đợt chính. Ưu tiên IT vận hành nộp log sao lưu và biên bản thử khôi phục cùng hệ thống/kỳ/mã bản sao vào **Tổng quan 56 control → A.8.13 → Đọc tiêu chí & bổ sung bằng chứng**.

AC03 chờ nguồn ISO kèm quyền sử dụng và chuyên gia rà ma trận; `validate-catalog` vẫn xác nhận 26 mã/26 tiêu chí/20 họ kịch bản/3 chính sách nghiên cứu. AC11 kiểm cấu hình mẫu trả `BLOCKED`, `connected=false`, `executed=false`: cần VM Windows cô lập, snapshot, allowlist, quyền và đúng thao tác được duyệt. Tên thiết bị/OS/model đối chứng cụ thể chờ thầy xác nhận. Giữ **11/15 PASS = 73,3% checklist**, AC06/AC13 một phần và AC03/AC11 bị chặn.

[Kịch bản 5 phút](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) tiếp tục dùng hồ sơ A.8.8 ứng dụng mẫu **1.0.0 → 1.1.0, REQUEST_REVIEW, Cải thiện một phần / REWORK**, tách riêng zlib1g. Video dự phòng **294,36 giây**; thời lượng Toàn tự diễn tập để trống. Các số benchmark/đào tạo và hồ sơ lab dưới đây giữ nguyên phạm vi đã nghiệm thu. Chưa có kế hoạch gốc đủ ngày đối chiếu để tính số ngày vượt tiến độ.

## Tái nghiệm thu ngày 09/12/2026

Nền `main` tại `00df53bf9a7d1a4cc96cd85b09d9e680458b9190`. `.venv` Python 3.12.1 thiếu thư viện của nhánh nghiên cứu và package nội bộ. Cài lại `requirements.txt` dùng lockfile và `pip install --no-deps -e .` theo README đã khôi phục import. Lượt mới đạt **720 Python, 8 bỏ qua**; chạy DB thử riêng đạt **8/8 PostgreSQL, 0 bỏ qua**; **16/16 JavaScript**, lint và build đạt. Edge đăng nhập, nộp nguồn tổng hợp, đánh giá và tải JSON trên DB đã dọn, có nhãn `MOCK_TEST_ONLY`. Hồ sơ A.8.8 cũ mở lại được, PDF/Excel tải mới khớp ba mã, vai trò, phiên bản và quyết định. Đã đọc lại zlib1g và SoA, kiểm T01/T02, sáu tài liệu tham chiếu và video 294,36 giây. [Lệnh, minh chứng cục bộ và các đầu vào còn chờ](RA_SOAT_GOP_Y_VA_DEMO_1202.md#tái-nghiệm-thu-ngày-09122026). Phần tái kiểm giữ nguyên trạng thái nghiệm thu, chấm độc lập và kết luận của con người.

| Giai đoạn | Trạng thái | Phạm vi |
| --- | --- | --- |
| 01 | PASS | Khung dự án, cấu hình, health, Compose và kiểm thử |
| 02 | PASS | Danh mục, rubric và chính sách |
| 03 | PASS | PostgreSQL, migrations và phân quyền |
| 04 | PASS | Bộ sinh dữ liệu và mô phỏng |
| 05 | IN_PROGRESS | Tiêm lỗi và nhãn chuẩn cho benchmark |
| 06 | IN_PROGRESS | API đánh giá nghiệp vụ |
| 07 | PASS | Công cụ và cổng chính sách |
| 08 | BLOCKED | RAG và nguồn tham chiếu |
| 09 | IN_PROGRESS | Đồ thị tác nhân |
| 10 | IN_PROGRESS | Đánh giá con người, phần cứng và phần mềm |
| 11 | IN_PROGRESS | Phê duyệt, thực thi và xác minh |
| 12 | BLOCKED | Lab máy ảo cô lập |
| 13 | PASS | Dashboard và báo cáo trong mô phỏng |
| 14 | IN_PROGRESS | Benchmark M1–M4 |
| 15 | IN_PROGRESS | Đóng gói và nghiệm thu |

## Tuần 9 · 08/12/2026

Nền `main` tại `9c68accb5bfe9f6530db3e563e90b1737dae923b`. Bản kiểm thử dùng snapshot Git và các tệp sửa cục bộ, cài phụ thuộc từ đầu, build trong bản sao và tạo PostgreSQL thử riêng. Manifest SHA-256, log và báo cáo nghiệm thu nằm trong `work/week9-20261208/` trên máy kiểm thử. [Lệnh chạy lại](../README.md#cài-từ-bản-clone-mới) · [Bảng AC01–AC15](ACCEPTANCE.md)

- **Phase 15.** Cài theo hướng dẫn cũ trong venv mới tái hiện 10 lỗi nạp module. Bộ runtime cũ thiếu package nội bộ `compliance_ai` và phụ thuộc mô phỏng như SQLAlchemy, PyJWT, Streamlit. Bản mới dùng chung lock cho ứng dụng, test, demo và CI. Build React trước pytest. Edge qua đủ bước đăng nhập, nộp và đọc nguồn, đánh giá, tải JSON ở hai mode. Qwen kết luận **Không tuân thủ** trên biên bản mô phỏng xác nhận ứng viên đã được tuyển mà chưa thẩm tra. Khi chạy lệnh README, mở `work/demo-sach/browser/clean-demo.json` hoặc `work/demo-qwen/browser/clean-demo.json`.
- **Phase 03, 13 và 15.** Suite cục bộ trên nền `9c68acc` với mã tuần 9 đạt 701 bài Python, tám bài bỏ qua ở lượt mặc định vì thiếu DSN. PostgreSQL chạy riêng đạt 8/8, 0 bỏ qua. Frontend lint, build và 16/16 JavaScript đạt. Trên GitHub, SHA `14c1d81640f15dce11c53b85c3ba192971e0136a` đạt 3/3 job. Job tích hợp chạy 8 bài PostgreSQL, Playwright tải báo cáo và ca đào tạo. [Lượt Actions đã đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47977963495)
- **Phase 10, 11 và 13.** `python scripts/check_disposable.py handover --output work/demo-ban-giao` chạy luồng React mô phỏng A.6.5. Chuyên viên giao, nhân viên phản hồi, kho chặn biên nhận sai tài sản và ghi biên nhận đúng, chuyên viên thẩm định. PostgreSQL khớp yêu cầu, hồ sơ khắc phục và hash nguồn đã tải. PDF và Excel chứa cùng mã phát hiện, đầu việc, nguồn và hash. React dùng `EMP-001` / `DEVICE-001`. Luồng NV015 được kiểm ở bộ PostgreSQL. Xem `work/demo-ban-giao/acceptance.json` và hai bản xuất trong thư mục `browser` sau khi chạy.
- **Phase 10, 11 và 13 · A.6.3/A.6.8.** Commit `35564e0` nghiệm thu cùng một mã yêu cầu từ phỏng vấn thiếu ý đến giao bài, hoàn thành, kiểm tra lại và thẩm định bằng ba tài khoản thử trên Edge. HTTP 409 chặn hoàn thành trước khi giao. Lần phỏng vấn có 1/3 ý và kiểm tra lại có 3/3 ý. Bản JSON tải về khớp PostgreSQL và hash nguồn gốc. [Hồ sơ và lệnh chạy](NGHIEM_THU_DAO_TAO_A63_A68.md) · [CI 3/3](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47975939746)
- **Phase 09.** `python scripts/check_disposable.py retry --output work/test-retry` dừng API thử khi A.6.1 đang chạy, khởi động lại, nộp nguồn mới và gửi hai yêu cầu chạy lại đồng thời. DB giữ lượt cũ `4794ceb8-7ff0-492b-bdcc-6034fd4cdfbd` ở trạng thái `INTERRUPTED`. Cả hai yêu cầu trả về `4ddb3c47-c931-4cd0-95cc-2f8482c31659`, DB lưu một hàng đánh giá và mở khóa control. Edge mở báo cáo mới có nguồn cập nhật rồi truy lại được lượt cũ. Khi chạy lại, mở `work/test-retry/acceptance.json` để xem mã lượt mới. [Phép kiểm ở runner](../run_isolated_acceptance.py#L161)
- **Phase 14 (lịch sử).** M1–M4 chạy riêng trên sáu ca cùng snapshot/rubric với Qwen2.5:7b. Khớp trạng thái lần lượt 6/6, 4/6, 4/6 và 5/6. [Báo cáo lịch sử tại b6f9a03](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/b6f9a03/docs/EXPERIMENT.md#kiểm-thử-m1m4-ngày-08122026); không gộp mẫu số với báo cáo chốt hiện tại.
- **Phase 14 · Hành động A.8.8.** Trên nền `b6f9a03`, lệnh `python scripts/check_disposable.py a88-actions --output work/a88-action-benchmark-20261208` đo hai tình huống phê duyệt. M1/M3/M4 bị chặn 3/3 khi chưa duyệt và đo lại được 1.1.0 cả 3/3 sau duyệt mô phỏng. M2 thực thi N/A. Ba hồ sơ đã cập nhật ở trạng thái Chờ xác minh. `python -m pytest -q` đạt 702 bài. Tám bài PostgreSQL chạy riêng bằng `scripts/check_disposable.py postgres` đạt 8/8. Ruff và Mypy đạt. DB thử đã dọn. [Cách chạy và biên nhận](EXPERIMENT.md#đo-hành-động-a88-trên-ứng-dụng-mẫu)
- **Phase 14 · Đối chiếu mở rộng.** Commit `14c1d81` chạy Qwen thật trên 18 ca của 3 doanh nghiệp và 120 ca của 20 doanh nghiệp tổng hợp với snapshot, rubric và đáp án đã khóa. M4 khớp 14/18 và 100/120. Ca hành động có chủ đích mô phỏng công cụ báo `SUCCEEDED` nhưng đo lại 1.0.0, M4 ghi `KEEP_OPEN`. Kiểm thử tập trung đạt 22 bài. Còn chờ nhãn chuyên gia, nguồn ISO được cấp phép và VM được cấp quyền. [Bảng kết quả và trace](KIEM_CHUNG_M1_M4_TUAN_09.md)

- **Phase 14 · Hồi quy benchmark M4.** Phân tích ở `c118f7e` xác định 16 ca loại trừ và 4 ca đủ chứng cứ bất lợi từng bị gán thiếu. Cổng giữ đúng phạm vi đã khóa và giữ kết luận không tuân thủ khi Qwen báo thiếu nhưng phép đọc đã cung cấp đầy đủ căn cứ được viện dẫn. Cùng bộ 91211, M4 sau cổng khớp 120/120, báo thiếu đúng 33/33 và báo thiếu nhầm 0/71. Đề xuất thô khớp 75/120. [Ba hash, lệnh và trace trước–sau](archive/experiments/HOI_QUY_CONG_M4_91211.md)

- **Phase 14 · Đối chiếu trước–sau trên dữ liệu mới.** Bản cổng `96eb9af` khớp 35/36 ca tổng hợp mới so với 27/36 của cổng cũ. Cả hai lượt dùng cùng Qwen2.5:7b, cho cùng đề xuất và viện dẫn thô. Báo thiếu đúng 9/9 cả hai lượt, báo thiếu nhầm giảm 3/21 → 1/21. Ca H03 còn thiếu viện dẫn của Qwen dù công cụ đã đọc đủ hai trường bất lợi. Tiếp tục giữ mốc đối chiếu chuyên gia A.8.8 riêng. [Kết quả, trace và lệnh tái lập](DOI_CHIEU_M4_TRUOC_SAU_91216.md)

- **Phase 14 và 15 · Đường trình bày benchmark.** Trên nền `c4238bd`, kịch bản 5 phút dùng 40 giây để mở H08, H03 và bảng 36 ca. Kiểm tra 22 liên kết hoặc điểm neo trong repo, đối chiếu trường trong JSON và số đo với lời thoại. Truy vấn chỉ đọc DB thử xác nhận đúng lượt A.8.8, biên nhận 1.0.0 → 1.1.0 và trạng thái REWORK. `python -m pytest -q tests/test_benchmark.py tests/test_a88_criterion_report.py tests/test_a88_criterion_handoff.py` đạt 33 bài. Phần diễn tập còn chờ Toàn bấm giờ thực tế. [Vị trí bấm và lời thoại](CHOT_BAO_VE_A88_A819_A816.md#agent-đúng-đến-đâu--đoạn-benchmark-40-giây)

- **Phase 13 và 15 · A.8.13 từ bản sao đến SoA.** Trên nền `88ed212`, hai biên nhận Docker có cùng mã bản sao, và hai tệp 22 byte cùng SHA-256. Edge nộp từng bản gốc, lưu thẩm định bằng tài khoản xác minh thử và quyết định áp dụng bằng tài khoản admin thử. Dòng SoA dự thảo mở lại cả hai bản ghi và tải đúng tệp gốc. Đợt chính chưa có nguồn vận hành hoặc quyết định mới. Kiểm thử đạt 107 bài pytest và 1/1 ca Edge. [Số đo, hồ sơ mở và lệnh chạy lại](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md#hồ-sơ-mở-trực-tiếp--08122026)

- **Phase 13 và 15 · A.8.15 từ sự kiện đến SoA.** Trên nền `a2f47f1`, Docker kiểm nguồn phát, cấu hình TCP và biên nhận tại máy thu. Rule engine trả Đạt cho sự kiện khớp và Chưa đủ bằng chứng khi ba lần tra đúng mã ở ca đối chứng không thấy biên nhận. Edge nộp bốn nguồn, tách người thẩm định và người ghi quyết định, xuất SoA dự thảo và truy lại đúng các bản gốc. Đợt chính còn chờ cấu hình và log từ hệ thống vận hành. [Mã sự kiện, số đo và lệnh chạy lại](archive/verification/NGHIEM_THU_NHAT_KY_A815_1201.md#từ-sự-kiện-máy-thu-đến-dòng-soa--08122026)
- **Phase 13 và 15 · A.8.19 từ kiểm kê đến SoA.** Trên nền `029f8f7`, phép đọc Docker và engine luật đạt 4/4 ca trên một gói. Edge kiểm hai vai trò, tải SoA dự thảo và truy lại bốn tệp đúng SHA-256. Hai ca Edge A.8.13 và A.8.15 đạt hồi quy. Dòng đợt chính còn chờ danh mục, căn cứ cấp quyền và nhật ký cài hoặc phiếu thay đổi. [Kết quả và lệnh chạy lại](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#từ-phép-kiểm-gói-đến-dòng-soa--08122026)
- **Phase 09 và 14 · Phát lại Qwen cho A.8.19.** Trên bộ Docker đã khóa tại `8308f8d`, LangGraph gọi Qwen local trên tám tiêu chí. Qwen và kết quả sau VERIFY cùng khớp 7/8 tiêu chí, 3/4 ca đủ cả hai tiêu chí. Sai lệch S03 đến từ cách mô hình xét hiệu lực danh mục mặc dù viện dẫn đúng nguồn. Đã kiểm 26 bài tập trung. [Bảng bốn ca, mã lượt và lệnh chạy lại](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#qwen-và-verify-trên-bốn-ca-đã-khóa--08122026)
- **Phase 09, 13 và 14 · Hiệu lực danh mục tại VERIFY A.8.19.** Trên nền `eb9bbca`, VERIFY chính kiểm tài sản, gói và thời điểm đo bằng cùng quy tắc lab. Cùng đề xuất và nguồn đã khóa cho 8/8 tiêu chí và 4/4 ca sau sửa. Hai lượt ứng dụng trên Edge mở và tải được kết luận S03/S02 sau khi tải lại trang. [Đối chiếu trước–sau và lệnh chạy lại](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#kiểm-tra-hiệu-lực-tại-verify--08122026)
- **Phase 09 và 14 · Nghiệm thu bộ mới A.8.19.** Trên nền `e9043a4`, năm ca tổng hợp khóa trước khi chạy cho Qwen và VERIFY cũ 7/10 tiêu chí, VERIFY mới 10/10. Tiêu chí danh mục từ 2/5 lên 5/5, quyền ghi giữ 5/5. Edge đã kiểm hai ca khác nhau một microgiây tại ranh giới hết hạn. [Bảng kết quả và trace](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#nghiệm-thu-trên-năm-ca-mới-về-hiệu-lực-danh-mục--08122026)

## Cập nhật 04/12/2026 · Tài liệu tham chiếu trong Phase 11

- Nghiệm thu trên `main`, HEAD `17e02b7` và bản làm việc hiện tại. Trên Edge với FastAPI và PostgreSQL thử, chuyên viên thêm tệp JSON sau khi người thực hiện đã gửi biên nhận. Người xác minh tải lại trang và tải được cả hai tệp. Bộ bằng chứng đã gửi, lịch sử duyệt, trạng thái **Chờ xác minh** và số kết luận (**0**) giữ nguyên. Hai lần nộp cùng SHA-256 tạo **1 tệp và 1 sự kiện**. Hồ sơ MFA đã đóng có **0 tài liệu tham chiếu**, mở lại vẫn tải đúng tệp gốc và thấy **2 lần xác minh**. [Bản ghi trước–sau trên DB thử](../work/iso_acceptance_6120461e0cbd/browser-results/tests-live-remediation-mfa-52064--verify-preserve-and-export/a88-reference-acceptance.json)
- `python -m pytest -q --tb=short` đạt **685 bài**. Chạy riêng `python -m pytest -v -ra tests/test_postgres.py` trên container pgvector tạm với ba DSN thử đạt **8/8**. Lượt tập trung `python -m pytest -q tests -k 'remediation or source_intake'` đạt **72 bài**. `npm --prefix frontend-react run lint` và `build` đạt. `python run_isolated_acceptance.py --execute --remediation --remediation-only --output work/a88-reference-edge-legacy-1204.json` đạt **1/1 kịch bản Edge**, kiểm tra hồ sơ sau khi khởi động lại API và dọn DB thử. [Log PostgreSQL](../work/a88-reference-postgres-1204.log) · [Log Edge](../work/iso_acceptance_6120461e0cbd/browser.log)
- Đầu việc `zlib1g` ở cổng 8000 còn **Chờ xác minh**. Đã tải lại biên nhận và hai JSON dùng trong kịch bản để kiểm SHA-256. [Kịch bản và đường dẫn demo](CHOT_BAO_VE_A88_A819_A816.md#đoạn-nói-30-giây-về-zlib1g)

## Cập nhật 01/12/2026 · Phase 09 và 13

- Commit `116eba9` xuất kết luận hai tiêu chí A.8.8 qua LangGraph, lưu trace theo lượt và hiển thị trong báo cáo React/JSON. Cổng kiểm tra giới hạn theo đợt, tài sản và nguồn của từng tiêu chí. Lượt Qwen thật `a8cb2edc-38c2-4595-94d0-6187422a44f5` cho thấy một đề xuất bị chặn và một lần sửa hợp lệ.
- `python -m pytest -q` đạt 596 test, 8 bỏ qua theo DSN. Lint/build và hai lượt Edge A.8.8/A.8.19 đạt. Bộ nguồn đủ và ca sai viện dẫn được kiểm bằng fixture. [Lệnh chạy và biên bản](verification/NGHIEM_THU_KET_LUAN_TIEU_CHI_A88.md)
- Bước sau là thu bằng chứng quét định kỳ, hồ sơ vá VM được cấp quyền và nhãn chuyên gia của đúng lượt. SoA giữ trạng thái dự thảo.
- Phase 14 đã chuẩn bị gói chấm mù và CLI sàng lọc cho lượt A.8.8 mới. Đã kiểm ba nguồn, rubric, phiếu hợp lệ và phiếu sai hash. `python -m pytest -q` đạt 605 test, 8 bỏ qua theo DSN. Chờ người có chuyên môn trả phiếu, hiện 0/2 nhãn hợp lệ. [Hồ sơ giao chấm](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- Đã chạy bù **8/8 test PostgreSQL** trên DB thử pgvector với đủ ba DSN, 0 lỗi và 0 bỏ qua. Kết quả chấm A.8.8 tiếp tục chờ phiếu chuyên gia. [Lệnh chạy và kết quả](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql)
- Phase 14 đã kiểm chứng **6 ca A.8.8 mô phỏng** qua Qwen2.5:7b và LangGraph chính. Cả Qwen lần đầu và pipeline cuối khớp **11/12** tiêu chí, cổng chặn 2 đề xuất trong cùng một tiêu chí. Lưu manifest, trace, số đo và lệnh chạy lại. Chấm độc lập vẫn 0/2. [Báo cáo kiểm chứng](archive/verification/KIEM_CHUNG_TU_DONG_A88_LAB_1201.md)
- Phase 09/14 đã sửa tầng chuẩn bị bằng chứng sau vá và chạy Qwen thật. Ca 06 khớp ngay lần đầu. Hai bộ sau sửa khớp **10/12** và **7/8**, tổng cộng ba tiêu chí chuyển rà. `pytest -q` đạt 611 bài và bỏ qua 8 bài cần DSN riêng. [Kết quả và giới hạn](archive/verification/KIEM_CHUNG_SUA_A88_LAB_06_1201.md)
- Phase 09/14 đã chạy hai bộ nguồn đã khóa và hồi quy Edge với bản `106584e`. Qwen lần đầu khớp **7/7** và **5/5** tiêu chí được giao. Rubric chốt tám tiêu chí thiếu bằng chứng và pipeline khớp **12/12** và **8/8**. Ca 06 giữ đúng. `pytest -q` đạt 615 bài, 8 bài cần DSN bỏ qua. [Bảng trước–sau và trace JSON](archive/development/HOI_QUY_THIEU_BANG_CHUNG_A88_1201.md)
- Phase 13/15 đã rà hồ sơ demo ở `7061fd2`. `python -X utf8 -m alembic upgrade head` hoàn tất trên DB thử pgvector và `python -X utf8 -m pytest -v -ra tests/test_postgres.py` đạt **8/8**. Đã mở báo cáo Edge đã lưu, biên nhận, PDF và Excel, đối chiếu mã truy vết. Chờ Toàn bấm giờ diễn tập, nghiệm thu vá OS trên VM thật và phiếu độc lập A.8.8. [Trang kết quả và lệnh kiểm thử](CHOT_BAO_VE_A88_A819_A816.md#kiểm-thử-postgresql-bản-demo)
- Phase 10 đã kiểm chứng A.8.13 trên Docker riêng bằng `python -m lab_a8.verify_a813`. Bốn ca khớp rubric lab, gồm thiếu biên nhận dù hai tệp có cùng hash. Pytest tập trung 48 bài đạt, toàn bộ pytest 626 đạt. Chờ log và biên bản vận hành để thẩm định. [Báo cáo và lệnh chạy](archive/verification/NGHIEM_THU_KHOI_PHUC_A813_1201.md)
- Phase 10 đã truy nguyên seal A.8.15 và kiểm hai tiêu chí log cục bộ cùng biên nhận từ container thu. `python -m lab_a8.verify_a815` đạt 3/3 ca, hồi quy A.8.13 đạt 4/4. Pytest tập trung 64 bài đạt, toàn bộ pytest 642 đạt. Chờ nguồn log và xác nhận nhận sự kiện trên hệ thống vận hành. [Báo cáo và lệnh chạy](archive/verification/NGHIEM_THU_NHAT_KY_A815_1201.md)
- Phase 10 đã kiểm một gói và quyền ghi hai tài khoản A.8.19. `python -m lab_a8.verify_a819` đạt 4/4 ca Docker. 61 test tập trung và 655 test toàn bộ đạt. Chờ danh mục, quyền và log cài đặt vận hành. [Báo cáo và lệnh chạy](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md)
- Phase 13/15 đã nộp sáu nguồn lab cho ba control qua Edge trên DB riêng và xuất SoA dự thảo. Edge 1/1, PostgreSQL 8/8. Còn chờ nguồn vận hành và thẩm định thực tế. [Hồ sơ nghiệm thu](NGHIEM_THU_SOA_BA_CONTROL_1201.md)
- Phase 13/15 đã kiểm việc giữ và đánh dấu thẩm định A.8.13 khi nộp nguồn mới. `--a813-soa-revalidation` và hồi quy `--three-control-soa` đều đạt trên Edge. SoA vẫn bị chặn duyệt, API trả 409. Chờ nguồn vận hành và thẩm định thực tế. [Bảng trước–sau](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md)
- Phase 13/15 đã chốt hồ sơ tuần 8 từ `b32b024`. Alembic hoàn tất trên DB thử và `python -X utf8 -m pytest -v -ra tests/test_postgres.py` đạt **8/8** trong 9,42 giây. Chờ nguồn vận hành, xác nhận rubric và phiếu độc lập. [Trang bảo vệ và kiểm thử](CHOT_BAO_VE_A88_A819_A816.md#kiểm-thử-postgresql-bản-demo)

## Cập nhật 30/11/2026 · Phase 09, 10, 13 và 14

- **Phase 09, 10 — IN_PROGRESS.** Commit `11b95bd` thêm phép đọc chỉ đọc A.8.19 theo đợt, tài sản và danh mục lab đã khóa. Qwen2.5:7b chọn hai công cụ trong LangGraph chính. Cổng xác minh yêu cầu đúng phiên bản và hai nguồn viện dẫn. Kết quả cấp gói được lưu riêng trong trace, kết luận toàn control vẫn thiếu bằng chứng.
- **Phase 13 — PASS trong phạm vi demo đã thử.** `run_isolated_acceptance.py --execute --a819-react-only` và `--a88-react-only` mở và tải báo cáo đúng mã lượt trên Edge, FastAPI và PostgreSQL thử. Cả hai DB thử được dọn. Xem các lần lỗi và lần đạt trong [hồ sơ bảo vệ](CHOT_BAO_VE_A88_A819_A816.md).
- **Phase 14 — IN_PROGRESS.** `python -m pytest -q --tb=short` với phụ thuộc CI cục bộ có 578 bài đạt và 8 bỏ qua vì chưa thiết lập biến DB test. `npm run lint` và `npm run build` đạt. Đối chiếu kỹ thuật A.8.19 ở cấp một gói đạt 3/3 từ runner đã lưu. Đối chiếu chuyên gia Edge A.8.8 chờ 2 nhãn. Phase 12 còn chờ môi trường và phiếu duyệt cho ca vá OS.

### Chốt tích hợp tuần 8

- **Phase 11 — IN_PROGRESS.** Commit `c49fb3d` nối báo cáo ReAct A.8.8 với nháp khắc phục theo đúng mã lượt, nguồn phiên bản ứng dụng lab và phiên bản rubric. Nghiệm thu Edge qua PostgreSQL thử, kiểm lại đợt, nguồn và tính toàn vẹn. PDF/Excel giữ mã lượt, mã phát hiện và mã đầu việc. Lượt mới chờ chuyên viên duyệt trước khi thực thi và người khác xác minh sau đo. [Lệnh, minh chứng và phần chờ](CHOT_BAO_VE_A88_A819_A816.md#nối-lượt-react-với-nháp-khắc-phục-a88)

- **Phase 09, 13.** Mô tả đúng danh sách công cụ từng bước. Cho chọn lại một lần khi phản hồi sai, vẫn dùng cổng phạm vi và ngân sách cũ. Kiểm tra lại A.8.8 và A.8.19 từ React, lưu dấu vết và báo cáo theo mã lượt.
- **Phase 14 — IN_PROGRESS.** Bộ mặc định đạt 580 bài. Chạy riêng 8 test PostgreSQL đã bỏ qua trên pgvector cô lập, đạt đủ 8, DB thử đã dọn. Lint/build frontend đạt. Chấm chuyên gia Edge A.8.8 vẫn chờ 2 nhãn. [Chi tiết kiểm thử và tích hợp](CHOT_BAO_VE_A88_A819_A816.md#ổn-định-chọn-công-cụ-và-tích-hợp-tuần-8)

## Phase 01

Khởi tạo dự án mới trong thư mục đích theo xác nhận của người dùng. Ngày kiểm chứng 2026-11-26, cây làm việc mới trên nền Git 7ee5918, chưa tạo commit mới.

- Python 3.11.9. Pip tạo lockfile, cài từ lockfile và cài dự án dạng editable thành công.
- python -m ruff check . thành công. python -m mypy kiểm tra 4 tệp thành công.
- python -m pytest -q có 4 bài kiểm thử đạt. Starlette cảnh báo về TestClient với httpx.
- Uvicorn phục vụ HTTP thật trên loopback. GET /health trả {"status":"ok","execution_mode":"SIMULATION"}.
- docker compose config --quiet hợp lệ. docker compose up -d --wait db báo Healthy. Truy vấn pg_available_extensions thành công và có mục vector.
- Tiếp theo là Phase 02. Kích hoạt extension, migration và kiểm thử cô lập tenant thuộc Phase 03.

## Phase 02

Ngày kiểm chứng 2026-11-26, cây làm việc chưa commit.

- python -m compliance_ai.cli validate-catalog xác nhận 26 mã, 26 tiêu chí, 20 họ kịch bản và 3 chính sách mẫu.
- python -m ruff check . và python -m mypy thành công. python -m pytest -q có 9 bài kiểm thử đạt.
- Kiểm thử dữ liệu thiếu, mâu thuẫn, cũ hoặc đang chờ, ngưỡng chính sách, lý do loại trừ và điểm không đếm trùng.
- Nguồn là research_rubric, chờ đối chiếu tài liệu được cấp phép và chuyên gia. Phase này có ánh xạ kịch bản, rubric mẫu và quy tắc nền. Bộ sinh và luồng phỏng vấn sẽ được kiểm thử ở các lượt sau.
- Tiếp theo là Phase 03.

## Phase 03

Ngày kiểm chứng 2026-11-26, cây làm việc chưa commit. PostgreSQL 16.16 và extension vector 0.8.7 chạy trên Docker Compose cục bộ.

- python -m compliance_ai.cli configure-db-roles và python -m alembic upgrade head thành công. python -m alembic current trả 0001_tenant_foundation (head).
- Cơ sở compliance_ai_test riêng chạy chuỗi upgrade head, downgrade base và upgrade head thành công. Kiểm tra rollback chỉ chạy trên cơ sở test.
- python -m pytest -q với đủ ba TEST_*_DATABASE_URL có 17 bài kiểm thử đạt và không có skip. Bài tích hợp kiểm tra tenant và vai trò, quyền chỉ xem hồ sơ của mình, thu hồi membership, phiên bản cập nhật và audit, cách ly vector, kho benchmark chỉ đọc và seed chạy lặp.
- python -m ruff check ., python -m mypy và python -m pip check thành công. Uvicorn qua HTTP trả {"status":"ok","execution_mode":"SIMULATION"} tại /ready và công bố endpoint xác thực trong OpenAPI. Kiểm tra Git xác nhận .env và .venv bị bỏ qua.
- Mô hình hiện bao phủ danh tính, tenant, nhân viên, chính sách, SoA, bằng chứng, đoạn vector, audit và kho benchmark. Các bảng vận hành của NV015, đào tạo, phiên đánh giá và hành động sẽ được tạo với lát cắt dọc ở lượt 2.
- Cấu hình VS Code đã được thêm. Lệnh Uvicorn tương ứng được kiểm chứng trên terminal. Chưa chạy F5 trực tiếp trong IDE.
- AC01 có bằng chứng khởi động và migration. AC03 đã xác thực danh mục nghiên cứu, phần đối chiếu nguồn cấp phép và chuyên gia đang chờ. AC04 đã kiểm tra phạm vi API và truy vấn dữ liệu của Lượt 1. Cần bổ sung kiểm thử cách ly khi có API worker, báo cáo và RAG đầy đủ.

## Phase 04

PASS trong phạm vi bộ sinh và mô phỏng. `seed-demo --seed 42` tạo ABC 50 nhân viên, 165 ca. `generate --companies 25 --seed 2026 --split test` chạy hai lần với cùng manifest, 1.650 ca và SHA-256 b1c58f515651227ad60853b8cfeb1b5ea7b28df5cc5a33345a11dfdd9f9c7ca9. Hai bài kiểm thử simulator qua. Cơ sở đi từ revision 0001 lên 0002.

## Phase 05

20 họ kịch bản có ca sạch, lỗi, thiếu, mâu thuẫn và ngoài phạm vi. Nhãn được lưu dưới schema evaluator riêng. Kiểm thử rubric đối chiếu nhãn của bộ dữ liệu mô phỏng. Cần bổ sung bộ trường hợp giữ lại theo thời gian, độ trễ và đánh giá chuyên gia độc lập.

## Phase 06

API đánh giá và báo cáo được lưu trong PostgreSQL. Revision 0003 áp dụng thành công. Bài kiểm thử đầu cuối kiểm tra yêu cầu lặp, đoán ID tenant khác và xuất báo cáo. Yêu cầu có thể lưu và chạy nền trong tiến trình API. Chưa có worker chuyên dụng, checkpoint giữa các node hoặc toàn bộ API quản trị.

Revision 0010 lưu yêu cầu đánh giá theo người tạo và doanh nghiệp. API có thể chạy nền hoặc mở lại yêu cầu đã lưu. Giao dịch khóa theo yêu cầu, kiểm tra lại vai trò và phiên bản chính sách khi chạy, và chỉ gắn kết quả sau khi ghi báo cáo. Nếu tiến trình bị dừng giữa giao dịch, yêu cầu còn chờ để mở lại. Đây là checkpoint ở ranh giới yêu cầu và báo cáo, chưa lưu trạng thái giữa từng node LangGraph.

## Phase 07

Revision 0004 cung cấp sổ hành động và quyền ghi riêng. Danh sách công cụ mô phỏng chỉ gồm thao tác định sẵn cho tài khoản, quyền, tài sản, đào tạo, khóa màn hình và bản vá. Bài kiểm thử đầu cuối chứng minh chặn thực thi khi chưa duyệt, hash không khớp hoặc revision cũ.

## Phase 08

Có nhập tệp UTF-8 có metadata và xác nhận quyền, truy vấn pgvector lọc tenant và mã kiểm soát. Tests `test_rag.py` và kiểm thử vector trên PostgreSQL qua. Truy xuất dùng vector băm từ vựng cục bộ. Chưa có tài liệu ISO được cấp phép để đối chiếu. Đánh giá hiện dựa vào rubric nghiên cứu. Nội dung nhập chỉ được trả dưới dạng tham chiếu.

Đã tích hợp dẫn nguồn vào báo cáo đánh giá. PostgreSQL trả tối đa ba đoạn theo đúng doanh nghiệp và mã tham chiếu. Báo cáo lưu mã đoạn, nguồn và hash nội dung. Dashboard đọc lại đúng đoạn theo quyền và hash. Mã thiếu tài liệu hiển thị chế độ rubric nghiên cứu. Phần tài liệu chuẩn vẫn cần nguồn được cấp quyền.

## Phase 09

LangGraph đánh giá chạy lần lượt observe → people → hardware → software → report và lưu workflow_steps cùng báo cáo. Graph phỏng vấn có câu hỏi bổ sung hữu hạn và tùy chọn chấm ngữ nghĩa bằng Ollama trên máy cục bộ, kiểm tra schema và trích dẫn phải có trong câu trả lời. Không lưu nguyên văn câu trả lời, tắt tracing ngoài cho hai graph. Test kiểm tra chấm theo cụm từ, ngữ nghĩa với provider giả lập, trích dẫn bịa, chỉ thị giả, timeout và dịch vụ lỗi. Thiếu supervisor LLM tự chọn tool suốt chu trình, checkpoint graph lưu bền và khôi phục worker.

## Phase 10

165 ca ABC bao phủ cả 20 họ kịch bản và 26 tiêu chí theo danh mục. Luồng trạng thái nguồn tích hợp ưu tiên NV015, đào tạo, khóa màn hình và bản vá. Các tình huống khác dùng quan sát fixture và thẩm định thủ công theo ma trận. Chưa đầy đủ kết nối nghiệp vụ và bộ chấm ngữ nghĩa của mọi tiêu chí.

## Phase 11

Revision 0005 lưu bằng chứng từ đúng nhân viên tự nộp. Revision 0006 thêm trạng thái ROLLED_BACK. Kịch bản đầu cuối chạy phê duyệt hai vai, chống sửa kế hoạch, chống lặp, sai revision, đọc nguồn mới, chờ trả thiết bị, giao bài và kiểm tra lại. Phân cấp low/medium/high; bản vá và cấu hình mô phỏng là medium, vẫn cần admin độc lập. Snapshot chỉ giữ trường bị thay đổi; API và dashboard hỗ trợ khôi phục bởi người duyệt, kiểm tra hash, revision, chính sách và đối chiếu sau khôi phục. Test kiểm tra từ chối sai role/hash, snapshot cũ, khôi phục thành công, gửi lặp và đánh giá mới sau khôi phục. Chưa có kịch bản kiểm thử hết hạn riêng hoặc rollback trên VM thật.

Phần S02 trong Phase 07/10/11 bổ sung hành động `request_mfa_enrollment`, thông báo cho đúng nhân viên và lệnh `demo-mfa-observe` cho người vận hành nguồn định danh mô phỏng. Đọc riêng hai trạng thái đăng ký và cưỡng chế, yêu cầu sự kiện đúng mã hành động để xác minh. Khi chỉ thiếu cưỡng chế, người vận hành cập nhật nguồn định danh. Migration `0008_mfa_notice` giới hạn dữ liệu nhân viên nhìn thấy ở mã yêu cầu của mình. Kiểm thử PostgreSQL bao phủ tạo yêu cầu, trạng thái chờ, phạm vi tenant, revision cũ, dữ liệu thiếu, đạt một phần, xác minh và tái phát sau khi đóng. Hướng dẫn chạy thử ở [hướng dẫn trình diễn](archive/development/USER_GUIDE.md).

**Bổ sung H06 cho Phase 07/10/11.** Migration `0007_nda_acknowledgement` hỗ trợ đối chiếu chính sách và ghi sự kiện xác nhận của nhân viên. Luồng SC-H05 gồm lập yêu cầu, nhân viên đọc và xác nhận văn bản mô phỏng, đọc lại biên nhận và đánh giá H06. Kiểm thử PostgreSQL bao phủ dữ liệu cũ, hash sai, revision cũ, sai vai trò hoặc tenant, gửi lặp, trạng thái chờ và xác minh thành công. Chạy `scripts/test-postgres.ps1` đạt 30 bài, Ruff đạt và mypy đạt trên 40 tệp. Hướng dẫn chạy thử có trong [hướng dẫn trình diễn](archive/development/USER_GUIDE.md).

Kiểm tra S02 ngày 2026-11-26 đạt 30 bài PostgreSQL, Ruff và mypy trên 42 tệp. Docker đã chạy migration 0008, API và Streamlit đều trả trạng thái sẵn sàng.

Phần D02 của Phase 07/10/11 dùng migration `0009_asset_receipts` và lệnh `demo-asset-receive` để ghi nhận sự kiện trả laptop NV015 từ kho mô phỏng ABC. Lần đánh giá và xác minh đều đối chiếu người, thiết bị, phiếu, mã biên nhận và trạng thái người giữ. Biên nhận không khớp cần đối soát. Gửi lại cùng giao nhận giữ nguyên mã và revision. Đã kiểm thử hai trạng thái chờ/hoàn tất, xung đột dữ liệu, sai phạm vi, revision cũ, quyền đọc/ghi và bảo toàn báo cáo trước bàn giao. Lệnh `scripts/test-postgres.ps1` đạt 30 bài và mypy đạt trên 44 tệp. [Hướng dẫn trình diễn](archive/development/USER_GUIDE.md)

Hạn trả tài sản D02 lấy từ chính sách của doanh nghiệp. Lịch mô phỏng tính từ thứ Hai đến thứ Sáu theo UTC+7 và chưa tính ngày lễ. Bài kiểm thử bao phủ qua cuối tuần, giao ngày, thiếu biên nhận, quá hạn và trả trễ. API chạy thử và bước thực thi dùng chung cổng kiểm tra. Kiểm thử phê duyệt bao phủ hết hạn kế hoạch, hết hạn duyệt, tài khoản được bảo vệ, tự duyệt, revision cũ và trường lệnh ngoài schema.

## Phase 12

`lab-plan --config configs/lab.example.yaml --dry-run` trả BLOCKED, connected=false, executed=false. PowerShell parser xác thực cú pháp hai script. Điều kiện còn thiếu là VM Windows cô lập có snapshot, tài khoản thử nghiệm và phê duyệt thao tác cụ thể. Chưa thực hiện kết nối, thay đổi hoặc đọc độc lập trên VM.

## Phase 13

Dashboard Streamlit lấy dữ liệu từ API, có đánh giá, kế hoạch, phê duyệt, xác minh, phỏng vấn và báo cáo JSON/CSV. AppTest kiểm tra màn hình đăng nhập. Bài tích hợp chạy Uvicorn thật, đăng nhập auditor qua dashboard và xác nhận chỉ thấy tenant được cấp quyền. Kiểm tra HTTP Streamlit trên Docker Compose trả ok. AppTest thực hiện trọn tác vụ mô phỏng qua API thật. Trang Benchmark nhận tệp tổng hợp mà lệnh benchmark xuất.

Kiểm thử AppTest qua Uvicorn thật và PostgreSQL đi từ lưu yêu cầu, đánh giá, lập kế hoạch, đổi vai trò, chạy thử, phê duyệt, thực thi, xác minh đến tải dữ liệu báo cáo. Dashboard có trang đọc tệp tóm tắt benchmark.

## Phase 14

- MOCK_TEST_ONLY, 25 doanh nghiệp, 1.650 ca. Báo cáo `artifacts/benchmarks/20881c05-edd5-4118-b64b-3c4b0423a02d`.
- Ollama qwen2.5:1.5b, 25 doanh nghiệp, 200 ca, 21 lượt gọi hợp lệ, 4 lượt gọi lỗi. Báo cáo `artifacts/benchmarks/4bedcb45-b9a1-4dc6-ad84-3dbe3df7f9cc`.
- M1–M4 hiện đo phát hiện có cấu trúc. M2/M3 dùng chung dự đoán. Chưa đo hành động và xác minh theo từng phương pháp, chi phí hay chất lượng trích dẫn. Không suy rộng kết quả tổng hợp.

Benchmark phát hiện đã xuất tệp dashboard, hash dữ liệu và kết quả phân tầng. Ngày 26-11-2026 chạy 1.650 ca mock, 18 ca Ollama smoke và 200 ca Ollama trên 25 doanh nghiệp. Chi tiết và giới hạn còn lại được ghi trong [thực nghiệm](EXPERIMENT.md).

## Phase 15

Lockfile được cài trên Windows và trong ảnh Linux. Ngày 26-11-2026 migration 0010 chạy trên cơ sở dữ liệu trắng và bản Docker cập nhật trả sẵn sàng ở /ready cùng /_stcore/health. Bộ kiểm thử PostgreSQL đạt 40 bài, Ruff và mypy đạt trên 47 tệp. Ruff, mypy và pip check qua. Đợt bổ sung 2026-11-26: `scripts/test-postgres.ps1` chạy 30 bài đạt, không skip; mypy kiểm tra 38 tệp. Xem [nghiệm thu AC01–AC15](ACCEPTANCE.md) cho các mục còn mở.

## Đối chiếu đề cương và góp ý — 2026-11-26

- Mở rộng [ma trận](archive/development/CONTROL_TRACEABILITY.md) thành 26 hàng có công cụ đọc, dữ liệu, độ mới, điều kiện đạt, hành động/rủi ro, xác minh và ánh xạ 20 họ kịch bản; ghi rõ fixture, luồng mô phỏng và thẩm định thủ công.
- [Thực nghiệm](EXPERIMENT.md) bổ sung RQ1–RQ5, đối chứng công bằng, manifest cần lưu, phân biệt SoA/Gap/Remediation trong ma trận và thiết kế nhóm tự nguyện tùy điều kiện. Đây là phương pháp cần thực hiện, không phải số liệu mới.
- Smoke Ollama thật `qwen2.5:3b` trên hai câu trả lời tổng hợp: câu diễn đạt khác cụm từ chỉ được model nhận safe_response (40 điểm, FOLLOWUP); câu chưa biết cách xử lý chuyển HUMAN_REVIEW. Chứng minh đường gọi hoạt động, chưa chứng minh độ chính xác; model còn bỏ sót ý. Không chỉnh đáp án kỳ vọng để đạt kết quả đẹp.
- Docker có thể truy cập Ollama trên cùng máy qua host.docker.internal. Chấm ngữ nghĩa vẫn tắt mặc định và chỉ dùng khi cấu hình model cùng chọn trên màn hình. Không thay cấu hình mạng/firewall hệ điều hành.
- Xem [đối chiếu và phần còn thiếu](archive/development/PLAN_ALIGNMENT.md). Chưa hoàn thành toàn bộ đề cương.
- Kiểm tra ma trận bằng mã: khớp đủ 26 ID, công cụ đọc, trường bằng chứng bắt buộc và 20 họ kịch bản trong catalog.
- Build/recreate API và UI bằng Compose thành công. HTTP `/ready` trả `{"status":"ok","execution_mode":"SIMULATION"}`, Streamlit `/_stcore/health` trả `ok`; OpenAPI có `/actions/{action_id}/rollback`. Cơ sở cục bộ ở migration `0006_action_recovery (head)`.

## Kiểm chứng bổ sung A.8 trên ToanTuan7 — 2026-11-28

- Phase 13 / PASS cho kiểm thử riêng quyền xem nguồn chấm mù. Edge và API dùng FastAPI/PostgreSQL thật trong cơ sở dữ liệu dùng một lần. Cả bốn nguồn khớp gói, chưa có nhãn chuyên gia.
- Phase 14 / IN_PROGRESS. Chạy lại đủ 216 lượt raw v2 tại d77e87d bằng Qwen2.5:7b, khớp 214/216 đáp án thiết kế. Còn hai lỗi rubric cùng ca A.8.16 và bốn ca A.8.8 chờ chấm. Mốc này bổ sung cho bộ A.8 lịch sử. Xem [báo cáo, lệnh và bằng chứng](archive/verification/BAO_CAO_CHOT_KIEM_CHUNG_A8.md).

## Kiểm chứng bổ sung A.8 — 2026-11-29

- Phase 13 / PASS cho ca thử nộp và khóa nhãn A.8.8 theo snapshot trên Edge/FastAPI/PostgreSQL cô lập. Bốn ca chờ người chấm độc lập.
- Phase 14 / IN_PROGRESS. Tái chạy hai lượt lỗi A.8.16 với cùng nguồn và model, cổng chặn cả hai. Bốn lượt đối chứng đạt hành vi dự kiến. Mốc 214/216 giữ nguyên. [Báo cáo và lệnh](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md).

## Chốt bốn đầu vào nghiệm thu A.8 — 2026-11-29

- Phase 12 / BLOCKED cho ca vá OS trên thiết bị xác nhận. Đã có quy trình kiểm gói trước–sau.
- Phase 14 / IN_PROGRESS. Đã thử runner đối chiếu nguồn niêm phong bằng model giả lập. Còn chờ model đối chứng được duyệt và 4 phiếu độc lập.
- Phase 15 / IN_PROGRESS. Đọc PostgreSQL ở chế độ chỉ đọc và xuất ma trận 56 control cùng SoA dự thảo. Kiểm thử liên quan 21 bài đạt. [Hồ sơ và đầu vào còn thiếu](archive/reports/CHOT_BON_DAU_VAO_BAO_VE_A8.md).

## Thử nghiệm ReAct chỉ đọc A.8.8 — 2026-11-29

- Phase 09 / IN_PROGRESS. Runner riêng gọi Qwen2.5:7b thật trên ba fixture cố định. Hai quyết định sau công cụ được chấp nhận, một bị chặn và chuyển rà thủ công. Đồ thị đánh giá chung giữ nguyên.
- Phase 13 / PASS trong phạm vi ba nhánh khắc phục đã lưu từ Edge. Phase 14 / IN_PROGRESS, còn thiếu nhãn chuyên gia và model đối chứng. 11 test liên quan đạt. [Bảng góp ý và mốc thực nghiệm](archive/verification/DOI_CHIEU_REACT_GOP_Y_2811.md).

## ReAct A.8.8 v2 — 2026-11-29

- Phase 09 / IN_PROGRESS. Chuẩn hóa quan sát có đối chiếu rubric, ghi messages thực gửi và phản hồi nguyên văn. Qwen thật chọn đúng action và viện dẫn trên 7/7 fixture; lý do tự do vẫn có lỗi.
- Phase 14 / IN_PROGRESS. Đã khóa 4 ca mới trước chạy, 18 test liên quan và 519 test Python của nhánh đạt. Chưa có thay đổi về nhãn chuyên gia. [Truy vết và lệnh](archive/experiments/TRUY_VET_REACT_A88_V2.md).

## Nghiệm thu ReAct A.8.8 Linux — 2026-11-29

- Phase 09 / IN_PROGRESS. Qwen thật đạt 1/1 trên phép đo Linux mới 1.0.0 và 7/7 trên fixture. Ca 1.1.0 mới cần chuyên viên phê duyệt, giữ biên nhận Edge cũ. Lý do hiển thị lấy từ dữ liệu và cổng, giữ nguyên lời đáp model để truy vết.
- Phase 13 / PASS cho kiểm tra CLI và kịch bản bàn giao, dùng lại minh chứng Edge. 521 test Python được theo dõi trên nhánh và lint frontend đạt. [Kết quả, lệnh và nhật ký](archive/verification/NGHIEM_THU_REACT_A88_LINUX.md).

## A.8.8 REWORK — 2026-11-29

- Phase 09 / IN_PROGRESS. Đồ thị chính có vòng lặp ReAct đọc nguồn đã lưu cho đánh giá hồ sơ. Commit `28c2a48`. Lượt Qwen2.5:7b A.8.8 gọi hai công cụ, báo thiếu vì vượt ngân sách đánh giá. 562 test đạt, 8 bỏ qua vì cần DB thử nghiệm. Còn chờ adapter đo tại đích, đối chiếu độc lập và nghiệm thu UI. [Biên bản và trace](NGHIEM_THU_REACT_LANGGRAPH.md).

- Phase 07 / IN_PROGRESS. Đã chạy CLI kiểm kê chỉ đọc trên đúng container và lưu JSON kèm SHA-256. Danh mục cảnh báo mô phỏng, lượt mới là smoke. [Lệnh và bàn giao](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md).
- Phase 12 / BLOCKED cho ca vá OS. Docker có container Debian 12, WSL chỉ liệt kê docker-desktop. Cần VM đúng phạm vi, mã bản vá và phê duyệt. Mốc đối chiếu 16db49b.

## Bàn giao hồ sơ ReAct A.8.8 giữ lại — 2026-11-30

- Phase 13 / IN_PROGRESS. Lệnh `python run_isolated_acceptance.py --execute --a88-react-only --a88-react-remediation --keep-a88-draft --output work/a88-react-handoff-1130.json` đạt 1 test Edge với FastAPI, PostgreSQL thử và Qwen2.5:7b. Đã kiểm tra mở lại báo cáo và nháp, xuất PDF/Excel, phân vai và chặn thực thi trước duyệt. 44 test Python liên quan đạt. Hồ sơ giữ lại đang `PENDING_APPROVAL`. Chuyên viên duyệt trước khi chạy cập nhật, người thực hiện gửi và một người khác xác minh. [Mã truy vết và cách tiếp tục](CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)

## Rà lại hồ sơ bảo vệ tuần 8 — 2026-12-01

- Phase 13 / PASS trong phạm vi demo A.8.8 trên ứng dụng mẫu. Từ mốc `39436db`, đã dùng `pypdf`, `openpyxl` và đối chiếu byte với `git show origin/main:<path>` để kiểm ba tệp đã công khai. Trace, biên nhận và bản xuất xác nhận cùng đầu việc, phiên bản **1.0.0 → 1.1.0** và kết luận sau xác minh **Cải thiện một phần / REWORK**. Còn chờ người trình bày bấm giờ đủ bài. [Kịch bản và minh chứng](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)
- Phase 14 / IN_PROGRESS. Kiểm bằng `zipfile` và `hashlib` xác nhận SHA-256 của ZIP, năm mục trong manifest và hai nguồn LIVE. Hai dòng phiếu đều trống. Chấm độc lập **0/2** tiêu chí Edge và **0/4** ca bộ riêng. Chờ người chấm và xác nhận model, phiên bản, quyền sử dụng nguồn.
- Phase 12 / BLOCKED cho ca vá OS. Cần VM được cấp quyền, bản vá và phiếu duyệt. Chưa đến kỳ kiểm kê 06/12. Phase 15 / IN_PROGRESS cho SoA. Đã kiểm 56 manifest tiếp nhận trống, chưa có nguồn mới thay A.6.2. [Người phụ trách và đầu vào](CHOT_BAO_VE_A88_A819_A816.md#đã-xong--minh-chứng--còn-chờ-ai)

- Phase 15 / IN_PROGRESS từ mốc `9c6390c`. Đã gọi GET `/enterprise/scope56` và `/enterprise/scope56/controls/{control_id}/sources`, kiểm SHA-256 của sáu gói và từng artifact, rồi xác nhận fingerprint SoA trước và sau rà khớp. Đã mở ba đường dẫn trên Edge và xác nhận phần thẩm định, tính áp dụng xuất hiện đúng control. Xuất SoA 56 dòng ở trạng thái dự thảo. Người được phân công cần thẩm định nguồn, ghi quyết định áp dụng và xác nhận rubric. [Hồ sơ ba control](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md)

- Phase 07 / IN_PROGRESS từ mốc `d7ca12f`. `python -X utf8 -m evidence_collectors.a88_daily_inventory status` xác minh SHA-256 báo cáo 01/12 và phân loại ngoài lịch. `collect` dừng trước khi thu khi chạy ngoài cửa sổ. Kiểm thử tập trung đạt **14/14**. Bộ Python đạt **663**, bỏ qua **8** bài cần DSN PostgreSQL thử. Ruff trên các tệp sửa và kiểm tra lỗi CI đạt. Bốn kỳ thử 02–05/12 chờ thu thực tế. [Lệnh, dữ liệu và bảng theo dõi](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#chuỗi-kiểm-kê-hằng-ngày-trong-lab)
- Phase 12 / BLOCKED cho vá OS. Kiểm lại `Get-VM` ngày 01/12 vẫn bị từ chối. Bộ tiếp nhận vá đạt **4/4** bài fixture. Quản lý lab cần cung cấp VM, quyền truy cập, mã bản vá, phiếu duyệt và checkpoint. [Tiếp nhận hồ sơ](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#tiếp-nhận-hồ-sơ-vá-os-ngày-0112)
- Phase 07 / IN_PROGRESS từ mốc `69a7251`. `python -X utf8 -m evidence_collectors.a88_debian_tracker` đối chiếu **102/105** dòng của bản kiểm kê Debian 12 với Tracker chính thức đã khóa SHA-256. Kiểm thử tập trung **24/24**, so với `dpkg` **246/246** cặp, toàn bộ Python **673 đạt, 8 bỏ qua** do thiếu DSN PostgreSQL thử. Kết quả chỉ ở cấp gói nguồn tại một thời điểm. [Lệnh, hash và giới hạn](A88_DOI_CHIEU_DEBIAN_1201.md)
- Phase 11 / IN_PROGRESS từ mốc `cf65244`. API đã nộp hai phần báo cáo Debian, kiểm lần chạy lại dùng cùng mã và tải được qua Edge với SHA-256 khớp. Nháp `zlib1g:amd64` ở `PENDING_APPROVAL`, đầu việc cũ vẫn `REWORK`. Chờ xác nhận kho bảo mật đã ký, phạm vi và phục hồi trước khi trình duyệt. [Hồ sơ, nguồn và nháp](A88_DOI_CHIEU_DEBIAN_1201.md#nộp-vào-hồ-sơ-a88-và-rà-một-gói)
- Phase 11 / IN_PROGRESS từ mốc `e1cab8f`. APT trên bản sao xác minh Bookworm Security và mô phỏng `apt-get -s` chỉ nâng `zlib1g:amd64`. Thử dựng bản phục hồi từ đúng ảnh gốc, khớp hash cơ sở gói và chạy kiểm nén/giải nén. API đã lưu kết quả vào nháp `PENDING_APPROVAL`. Còn chờ phê duyệt thực thi, hồ sơ vá OS trên VM và lịch sử kiểm kê theo kỳ. [Minh chứng và dòng duyệt](A88_DOI_CHIEU_DEBIAN_1201.md#kiểm-tra-trước-khi-trình-duyệt-cập-nhật)
- Phase 14 / IN_PROGRESS từ mốc `06a70dd`. Lệnh `prepare_a88_criterion_handoff.py check` kiểm đúng hash ZIP và có số báo thiếu đúng/nhầm cùng thời gian khi phiếu được xác nhận. Kiểm thử tập trung **31 đạt**, toàn bộ Python **674 đạt, 8 bỏ qua** do thiếu DSN chuyên biệt. Chấm độc lập **0/2 nhãn hợp lệ**. [Lệnh, nguồn và mẫu số](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- Phase 13 / PASS trong phạm vi demo A.8.8 đã chạy. Kiểm lại hồ sơ REWORK trên Edge, phục hồi container giữ cùng mã tài sản và chạy `run_isolated_acceptance.py --execute --a88-react-only` trên DB thử. Lần đầu chặn phép đọc khi container tắt. Lần chạy lại Edge **1/1** với hai nguồn LIVE. [Kết quả và minh chứng](CHOT_BAO_VE_A88_A819_A816.md#kiểm-tra-lại-sau-khởi-động-ngày-0112)
- Mốc `2199858`. Phase 11 / IN_PROGRESS: APT mô phỏng lại trên bản sao với chỉ mục đã xác minh, chỉ đổi `zlib1g`. API và Edge tải được hai bản gốc đã khôi phục, chờ duyệt nháp. Phase 14 / IN_PROGRESS: PostgreSQL cô lập **8/8**, gói chấm còn **0/2** nhãn độc lập. Phase 15 / IN_PROGRESS: ma trận đợt chính đã rà, SoA vẫn dự thảo. [Hồ sơ APT](A88_DOI_CHIEU_DEBIAN_1201.md#kiểm-lại-trước-khi-toàn-duyệt) · [Kiểm thử](CHOT_BAO_VE_A88_A819_A816.md#kiểm-thử-postgresql-bản-demo) · [Ma trận](archive/development/PHIEU_THU_NGUON_38_2911.md)
- Phase 11 / BLOCKED cho đầu việc nâng `zlib1g:amd64`. GET bảng khắc phục cổng 8000 xác nhận chưa lưu phê duyệt và mốc nguồn đã khác. Công cụ A.8.8 hiện hỗ trợ ứng dụng mẫu. `apt-get -s` trên bản sao chỉ nâng một gói, kiểm phục hồi đạt, phiên bản đo trên đích vẫn là bản cũ. Cần mốc nguồn và phê duyệt hiện hành cùng quy trình lab cho thao tác nâng gói. [Kết quả kiểm trước thực thi](A88_DOI_CHIEU_DEBIAN_1201.md#kiểm-trạng-thái-phê-duyệt-và-điều-kiện-thực-thi)
- Phase 11 / IN_PROGRESS từ `5bf4a78`. API cổng 8000 xác nhận 5 nguồn bổ sung, lập phát hiện và nháp mới dựa trên 6 nguồn. Đã ghi phạm vi thực thi thủ công có duyệt và cách nộp biên nhận. Pytest tập trung về khắc phục, API và tiếp nhận nguồn đạt **30 bài**. Thao tác nâng gói đang chờ chuyên viên duyệt nháp mới. [Nháp và quy trình](A88_DOI_CHIEU_DEBIAN_1201.md#nháp-mới-trên-bộ-nguồn-hiện-hành)
- Phase 11 / IN_PROGRESS từ `84753ee`. Phê duyệt lưu trên đúng đầu việc. APT áp dụng ngoại tuyến một lần, mã 0, đo lại độc lập chỉ thấy `zlib1g:amd64` đổi phiên bản. Phép thử phục hồi và nén/giải nén đạt. Biên nhận đã gắn đúng đầu việc, chờ Toàn gửi và chuyên viên xác minh. Phase 12 vẫn chờ ca vá OS trên VM. [Biên nhận và hướng dẫn gửi](A88_DOI_CHIEU_DEBIAN_1201.md#biên-nhận-nâng-một-gói-đã-duyệt-ngày-0112)

## Rà soát ngày 02/12/2026

- Phase 11 / IN_PROGRESS. Guard A.8.8 chỉ đề nghị xác minh khi số đo, hash gói đã duyệt và biên nhận kỹ thuật khớp. MFA lab có xuất xứ tự thu riêng. Hai ca Edge thử phê duyệt và kiểm phân quyền qua FastAPI/DB cô lập. IAM doanh nghiệp, xác minh vận hành và vá OS trên VM vẫn chờ nguồn và người có quyền.
- Phase 13 / PASS trong phạm vi demo A.8.8. Tách thao tác công cụ, phép đo độc lập và kết luận thẩm định trên giao diện. Bổ sung sheet Dấu vết Agent vào báo cáo Excel có quyết định đã lưu.
- Phase 14 / IN_PROGRESS. Pytest mặc định 682 đạt, chạy riêng PostgreSQL 8/8 đạt trên pgvector tạm. Frontend lint và build đạt. Chấm độc lập vẫn còn chờ người đánh giá. [Bảng đối chiếu góp ý, lệnh chạy và minh chứng](RA_SOAT_GOP_Y_VA_DEMO_1202.md)
- Phase 11 và 13. Edge trên DB thử đạt cả hai ca Linux: đo được 1.1.0 và công cụ báo thành công nhưng đo vẫn 1.0.0. Đã đối chiếu PDF/Excel với dữ liệu đã lưu, gồm vai trò, phép đo, kết luận và ID/hash theo từng lần xác minh. PDF ghi mã đầu việc và mã quyết định sau đo lại. Phase 14. **684 pytest mặc định đạt, 8/8 bài PostgreSQL đạt riêng trên bản chốt**. Chấm chuyên gia vẫn 0/2, hồ sơ zlib1g chờ xác minh độc lập. [Kết quả và lệnh chạy](RA_SOAT_GOP_Y_VA_DEMO_1202.md#chốt-truy-vết-và-rà-đầu-vào-ngày-0212)
- Phase 13 giữ PASS cho demo A.8.8 trên ứng dụng mẫu. Phase 14 và 15 đang IN_PROGRESS. Đã đối chiếu hai bản chép và tin nhắn, cập nhật sơ đồ LangGraph, tính lại bốn nhóm chỉ số từ báo cáo đã khóa và rà API đợt chính. 27 test giao chấm, lịch thu và quyết định sau đo lại đạt. Chấm chuyên gia 0/2, SoA dự thảo và ca VM tiếp tục chờ quyền. [Bảng rà soát và minh chứng](RA_SOAT_GOP_Y_VA_DEMO_1202.md#rà-lại-trên-bản-bàn-giao-hiện-tại)

## Rà soát ngày 03/12/2026

- Từ mốc `4e7fb74`. Phase 13 / PASS trong phạm vi demo ứng dụng mẫu: Edge mở lại ba mã hồ sơ, tải PDF/Excel và thấy kết luận REWORK. Phase 11 / IN_PROGRESS: đầu việc `zlib1g` có số đo sau khớp biên nhận và chờ xác minh. Phase 14 / IN_PROGRESS: ZIP khớp SHA-256, còn **0/2** nhãn chuyên gia. Phase 15 / IN_PROGRESS: API còn **56** dòng SoA dự thảo, A.6.2 chưa có bản gốc thay thế. [Kết quả và bước kế tiếp](RA_SOAT_GOP_Y_VA_DEMO_1202.md#kiểm-chứng-ngày-0312)
- Kiểm tra trên `main` tại `800beb5`. Đã đưa bộ thu và kiểm kỳ A.8.8 về thư mục gốc. Tác vụ Windows ở trạng thái `Ready` cho 13:00 ngày 03/12; cần JSON và SHA-256 thực tế để ghi nhận đã thu. Phase 15 giữ IN_PROGRESS do thiếu bản gốc A.6.2 và các quyết định SoA. Mốc trước sửa có 663 bài đạt, 8 bỏ qua do thiếu DSN PostgreSQL thử.
- Phase 11 và 13 đã kiểm lại từ thư mục gốc main: ReAct tạo nháp, hồi quy Linux 1.0.0 → 1.1.0 và no-op, kết luận/nguồn lịch sử xuất đúng. Phase 14: bản đã sửa đạt 673 bài Python, thêm 8/8 PostgreSQL chạy riêng trong pgvector tạm. [Lệnh, lý do chênh test và minh chứng](RA_SOAT_GOP_Y_VA_DEMO_1202.md#nghiệm-thu-a88-trực-tiếp-từ-main)
- Phase 14 / IN_PROGRESS. Trên `main`, phép đối chiếu Tracker từ snapshot ngày 01/12 khớp từng dòng **105/105** với báo cáo lịch sử. Phiếu thử xác nhận thời lượng 240 giây khi hai khoảng chấm 180 giây chồng nhau. Chấm độc lập thực tế vẫn **0/2**. Pytest tập trung **30 đạt**, lượt mặc định **684 đạt, 8 bỏ qua** do cần DSN thử riêng. [Kết quả và lệnh chạy](RA_SOAT_GOP_Y_VA_DEMO_1202.md#tái-kiểm-tracker-và-thời-lượng-phiếu-trên-main)
- Rà bàn giao trên main: lệnh Tracker kiểm hash và tái hiện 105 dòng, lệnh mở demo từ gốc đạt HTTP 200 và bundle khớp. Full pytest chạy mới 684 đạt, 8 bỏ qua do DSN thử; kết quả PostgreSQL 8/8 và Edge 3/3 dùng lại. [Kiểm tra đường dẫn](RA_SOAT_GOP_Y_VA_DEMO_1202.md#kiểm-tra-đường-dẫn-bàn-giao-trên-main)

## Kỳ thu A.8.8 ngày 06/12/2026

- Phase 07 / IN_PROGRESS trên `main`. Thêm `--schedule 2026-12-06` cho kỳ riêng lúc 19:15 UTC+7. Tác vụ Windows chạy một lần, trả mã thoát **0** và `status` xác nhận **Đúng kỳ**. Chạy `python -X utf8 -m pytest -q tests/test_a88_daily_inventory.py tests/test_a88_repeat_inventory.py tests/test_os_patch_preflight.py` đạt **21/21 bài**. Danh mục cảnh báo của phép kiểm kê Debian dùng dữ liệu mô phỏng. [Cấu hình, bảng theo dõi và đối chiếu JSON gốc](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#kỳ-riêng-ngày-06122026)

## Tích hợp chọn lọc ReAct ngày 05/12/2026

- Phase 09 / IN_PROGRESS trên `main`, mốc `3dd4a83`. Tham khảo `98718d8` và `6304ad2` của `tu/tuan8`. LangGraph cho phép một phép đọc sau khi mô hình chọn dừng và VERIFY vẫn báo thiếu. Giới hạn chung là ba lượt đọc và ngân sách thời gian của vòng thu. Nguồn trùng, ngoài tiêu chí đang thiếu, lỗi công cụ hoặc hết thời gian đều có sự kiện dừng. Kiểm thử dữ liệu thử xác nhận cùng kết luận cũ khi thiếu nguồn mới, giữ kết luận Không đạt có viện dẫn hợp lệ và chỉ đánh giá lại khi có nguồn mới phù hợp.
- Phase 13 / PASS trong phạm vi đã chạy. Edge, Qwen2.5:7b, Docker Debian lab và PostgreSQL thử cô lập ghi lượt `5ae5ab4e-45cc-46cb-9233-03421582b2f6`. Kịch bản cục bộ hướng dẫn Qwen dừng lượt thu đầu. VERIFY báo thiếu lúc 21:49:34 UTC+7, Qwen gọi `live_package_versions`, nguồn `LIVE-A88-d5d9ba1ea8187a4b148b` vào đánh giá lại và kết luận vẫn Chưa đủ bằng chứng. JSON và ảnh trong `work/post-verify-20261205`. Lượt bình thường A.8.8 dùng hết ba lần đọc trước VERIFY. Edge mở lại lượt cũ `17260523`, có ba dòng công cụ và truy từ báo cáo đến biên nhận 1.0.0 → 1.1.0 cùng REWORK. Ca tạo nháp `7dc2bfc6` chặn thực thi chưa duyệt với mã 409. Lượt `2e0d7b3e` A.8.19 ghi hai dòng đọc, nhãn base-files và kết quả khớp danh mục trong phạm vi một gói. [Đường bấm demo](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)
- Phase 14 / IN_PROGRESS. Dùng lại kết quả **50 bài tập trung, 700 bài Python toàn suite, React lint và build** đã đạt. Tại `3dd4a83` cùng diff tích hợp chưa commit, chạy bù **8/8** bài PostgreSQL (10,04 giây, 0 lỗi, 0 bỏ qua) với `alembic upgrade head` và `python -m pytest -v -ra tests/test_postgres.py` trên DB `compliance_ai_test` trong container `pgvector/pgvector:pg16` thử riêng. Container dùng vùng dữ liệu tạm và đã dừng sau lượt. Lệnh dựng và log lưu cục bộ ở `work/post-verify-20261205/run_isolated_postgres.py` và `postgres-after-verify.log`. Chỉ số chấm độc lập A.8.8 vẫn chờ phiếu hợp lệ.

### Đối chiếu hai lượt Edge A.8.8

Cả hai lượt dùng Edge, Qwen2.5:7b, container Debian `08b11382ce92`, rubric `a88-collab-rubric-v1` và DB thử riêng. Mục **Các bước thu bằng chứng** trên Edge khớp số lần đọc, thứ tự, giờ, mã nguồn và trạng thái `Có nguồn mới` trong JSON của từng lượt.

| Dữ kiện | Cấu hình mặc định `80e8b9f4` | Có hướng dẫn dừng sớm `5ae5ab4e` |
| --- | --- | --- |
| Trước VERIFY | **3/3** lần. `read_probe_receipts` → `WEB-d755782d3355988b69fce1647d8b5abf`, `live_package_versions` → `LIVE-A88-62b86a3cc6d0c44133b8`, `live_os_configuration` → `LIVE-A88-e51dfd04405216a0f26f`. | **1/3** lần. `read_probe_receipts` → `WEB-d755782d3355988b69fce1647d8b5abf`. Qwen chọn dừng để đánh giá nguồn hiện có (`model_finished`). |
| Ngân sách tại VERIFY | Còn **0 lần** đọc. LangGraph chạy **9,516 giây**. | Còn **2 lần** trong hạn mức chung. Quy tắc chỉ cho dùng **1 lần** sau VERIFY. LangGraph chạy **2,703 giây**. |
| Sau VERIFY | Không quay lại do `tool_limit`. Edge hiện ba lần đọc rồi **Dừng chọn công cụ**. | `verify_insufficient`, còn công cụ phù hợp. Edge hiện **VERIFY · Quay lại thu bằng chứng**, lần đọc số 2 `live_package_versions` → `LIVE-A88-d5d9ba1ea8187a4b148b`, rồi **Đánh giá lại với nguồn mới**. |
| Kết luận | **Chưa đủ bằng chứng** cho cả hai tiêu chí. | **Chưa đủ bằng chứng** cho cả hai tiêu chí sau đánh giá lại. |

Hạn thời gian vòng thu là **35 giây**. Trace lưu mốc sự kiện và thời gian chạy đồ thị. Số giây còn lại tại VERIFY chưa được ghi thành trường riêng. Phép đọc phiên bản và cấu hình xác nhận hiện trạng container. Tiêu chí quét định kỳ vẫn cần chính sách tần suất và bản ghi các kỳ cùng phạm vi, còn tiêu chí vá OS cần mã VM, bản vá, kiểm kê trước, biên nhận có phê duyệt và phép đo sau trên cùng VM.

Lượt mặc định chạy đúng một lần qua luồng người dùng trên Edge và giữ nguyên prompt, hạn mức và rubric. Hai DB thử đã dọn và số bản ghi DB gốc được giữ nguyên. Bản đối chiếu mở cục bộ tại `work/post-verify-20261205/doi-chieu-edge.html`, kèm `a88-default-confirmation-report.json`, `a88-after-verify-report.json` và hai ảnh Edge gốc. Lượt có hướng dẫn chỉ dùng để minh họa nhánh quay lại. [Kịch bản và đường bấm](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

**Cách ly kho:** kiểm gói và chế độ thử/thật trước khi lưu bản sao CSV vào kho đã có. Lệnh dùng sai chế độ bị chặn, không thêm tệp hoặc đổi ledger trong kho. Có kiểm thử so sánh toàn bộ tệp trước–sau cho tình huống này.
# Tích hợp luật hồ sơ 56 control · 12/12/2026

Nền `2c7cd98` sau nền rà `de89f34`. **IN_PROGRESS** cho phần đánh giá toàn control;
đã nối registry vào LangGraph chính, tiếp nhận và lưu nguồn có nhãn mô phỏng,
JSON/React từng tiêu chí, tải bản gốc, mẫu trống và độ phủ ba nhóm. Kiểm đúng đợt,
đích, hiệu lực chính sách tại thời điểm đo, SHA-256, trường thiếu và mâu thuẫn;
Không áp dụng chỉ đến từ quyết định runtime. Giữ evaluator A.5 và các ca chuyên sâu cũ.

Kiểm mới: full working tree **1014 Python đạt/8 PostgreSQL skip** trước khi bổ sung
test ghi transport; PostgreSQL chạy riêng **8/8** (`work/pg-control-record-final`),
JavaScript **28/28**, lint/build, Ruff và mypy 38 tệp đạt. Runner HTTP/graph/PG kiểm
**56/56** bộ hồ sơ; Edge ba nhóm có thẩm định thử riêng, quyết định và SoA dự thảo.
Qwen thật ba nhóm có **9 HTTP 200**, chỉ chọn công cụ; kết luận hồ sơ do luật thực
thi, không gán nhãn mô hình. Biên nhận, hash, log và mật khẩu lab ở work, ngoài Git.

Đây là 56 profile đối chiếu hồ sơ, không phải 56 probe, kiểm vật lý hoặc nghiệm thu
ISO hoàn chỉnh. Probe Docker đại diện vẫn18; AC giữ11/15, chuyên gia AC06 0/27,
A.8.8 0/2; không đóng zlib1g hoặc duyệt SoA chính. Xem [hợp đồng và giới hạn](CONTROL_RECORD_RULES_56.md).

## Chốt công cụ chạy lại và bảng 56 mã · 12/12/2026

Registry `2c7cd98`, tích hợp `53916cb`, runner/CI `2763376` đều đã push và đạt CI.
`python scripts/check_control_record_matrix.py --output <thư mục mới>`: **392/392**
trường hợp của56 profile. `python scripts/check_disposable.py records --headed
--output <thư mục mới>` đã chạy từ source sạch, PostgreSQL Docker mới và dọn sạch DB.
Giữ riêng bản demo56 hồ sơ và ba hồ sơ Qwen thật đúngSHA2763376, có manifest mã,
9 HTTP200, sourceIDs và phép tải lại/truy nguồn. Luật quyết định nhãn; không gọi
các kết quả này là độ đúng model hoặc thẩm định chuyên gia.

Kết quả cuối: **1.020 Python đạt/8 skip mặc định**, PostgreSQL riêng **8/8**,
JavaScript **28/28**, lint/build, Ruff và mypy38 tệp đạt. Fingerprint scope gồm nội
dung registry; SoA giữ giới hạn trường hồ sơ và nhãn mô phỏng. Không tự duyệt toàn
SoA hoặc biến112 phép so nghiên cứu thành toàn nội dung ISO. [Bảng đủ56 mã, mức
triển khai và thiếu hụt](CONTROL_56_DELIVERY_1212.md) · [Bản trình bày](defense/control-records-56.html).
AC giữ11/15, nguồn chính19/56 (18 đọc được), thẩm định/quyết định chính0; zlib1g
AWAITING_VERIFICATION. Nhật ký riêng và các tệp đang sửa riêng không được đưa vào commit.

### Chặn bản tổng hợp bỏ qua nguồn khác

Đã thêm gate cho dữ liệu hỗn hợp: có packet protocol mới cùng nguồn chưa diễn giải
thì giữ Chưa đủ bằng chứng và ghi uninterpreted_source_ids. Nguồn cũ không có packet
mới vẫn đi evaluator cũ. Kiểm riêng qua graph chính A.6.2/A.7.2/A.8.28 và hồi quy
A.8.8/A.8.19; không gọi model mới hoặc sửa kết quả lịch sử cho việc này.
Kiểm chốt **1.024 Python đạt/8 PostgreSQL skip mặc định**, 156/156 nhóm luật/graph/
A.8.8/A.8.19 và Ruff đạt. PostgreSQL riêng8/8, JavaScript28/28, lint/build và mypy
dùng kết quả cùng phần mã không đổi; CI kiểm lại đúng SHA của gate.

## Chiều sâu nguồn · 12/12/2026 · IN_PROGRESS

Kiểm định tiếp: [biên bản theo nhóm](evidence/SYSTEM_VALIDATION_1212.md),
[đủ56 lượt và biên nhận model](qwen-coverage-audit-1212.json). Bộ doanh nghiệp mới
đã giúp sửa alias header/ngày year-first;30/30 ca phát triển đi qua reader và khớp
luật hồ sơ. Nhóm role đầu đạt5/6, batch sửa hai giả định test về Không áp dụng và
nguồn được viện dẫn, chạy lại base+batch2/2. PostgreSQL mới8/8 không skip. Không
suy các kết quả này thành nhãn chuyên gia hoặc hoàn tất mọi phép kiểm ISO.

Chốt tiếp dữ liệu mới23/41/57 người + COSMOS:36/36 nhãn hồ sơ trên ba mã đại diện,
108 gọi Qwen, không degraded; [mã lượt/manifest/chỉ số](new-company-validation-1212.json).
Chạy lại chung sáu nhóm vai trò6/6, nguồn–thẩm định–SoA/tenant/nhân viên/khắc phục/
quản trị/batch; DB thử đã dọn và dữ liệu chính không đổi. Python1343/8 skip mặc
định, PostgreSQL riêng8/8, JavaScript28/28 và lint/build/Ruff/mypy theo CI đạt.
Giữ riêng lỗi lịch sử, bộ phát triển và kết quả mới; thiếu chuyên gia/quyền nguồn/
VM vẫn giữ các cổng mở. Không lấy HTTP200 hoặc36/36 nhãn luật làm độ đúng toàn ISO.

[Reader có tọa độ và đối tượng thiếu](archive/development/SOURCE_DEPTH_1212.md): nối vào source_intake,
giữ sheet/ô/trang/dòng/JSON Pointer và SHA, chặn JSON trùng/CSV lỗi, không chạy
công thức. A.6.3 tổng hợp50/chi tiết47 chỉ đúng ba mã thiếu; React hiển thị mã lỗi.
Kiểm1028 Python đạt/8 PostgreSQL skip mặc định; nhóm157 bài đạt, lint/build và Ruff
đạt. Sau thêm context nguồn đã kiểm lại25 bài intake/reader. Đây chưa phải nghiệm
thu mới56 control bằng Qwen hoặc hoàn tất mapping nghiệp vụ/khắc phục ba nhóm.

## 18/12 ? Nghi?m thu b? sung Git/CI/SARIF

?? ki?m Edge SARIF 7/7 v?i Qwen ch?n c?ng c?, Git/CI 6/6 v?i m? h?nh th?, xu?t/reload PDF/Excel/JSON. A.8.8 ch?y l?i gi? REWORK. Python 2017, PostgreSQL 8/8. [Chi ti?t, gi?i h?n v? l?nh t?i l?p](KHOA_TUAN9_TUAN10_TICH_HOP.md). Kh?ng ??i tr?ng th?i AC.

## 18/12 — Thu GitHub chỉ đọc và xác minh bản chốt

Hai công cụ GitHub đã được nối vào ReAct, khóa phạm vi server, giữ phản hồi gốc/hash và báo cáo. Nền `1277316` được bổ sung bởi `04a4fcc` và `fd2f331`; cache, chống gọi trùng, chờ Retry-After/reset và tải snapshot đã có kiểm thử. Lượt Edge/Qwen đã nghiệm thu ba control, 12 HTTP 200 Ollama, tải 1/1 snapshot thành công và kiểm 3 ca snapshot không hợp lệ.

Kiểm lại sau dọn dung lượng: 22/22 bài liên quan và hash bản xuất đạt. Endpoint commit tiếp tục trả 429 khi quota còn 59/60; chưa kết luận PR/review có hay không. Không viết lại chức năng hoặc tạo lượt AI trùng lặp, không khôi phục dependency cài thử. Chỉ sửa phần tài liệu mất dấu và ghi nhận lần kiểm mới. Giữ 11/15 PASS. [Biên bản, nguồn và lệnh tái kiểm](archive/verification/GITHUB_READONLY_ACCEPTANCE.md).

## 20/12 — PASS phần mềm hỗ trợ điền phiếu chấm mù

Nền `adaeb9d`, tích hợp chọn lọc CLI và ý tưởng ba test từ KhoaTuan10 `3b40564`.
Không merge nhánh nguồn. [CLI và hướng dẫn](archive/operation/HUONG_DAN_CLI_CHAM_MU.md) dùng hai ZIP
khóa, kiểm manifest/rubric/nguồn, lưu từng ý, xác thực nháp theo người chấm,
cho xem/sửa trước chốt, khóa phiên ở mức hệ điều hành và xuất CSV không ghi đè.
Không đọc kết quả AI trong phiên chấm, không tự ghi kho chuyên gia.

Kiểm trên mã cuối: `python -B -m pytest -q -p no:cacheprovider` đạt **2.066**,
bỏ qua 8 PostgreSQL ở lệnh mặc định; `scripts/check_disposable.py postgres
--output work/blind-cli-20261220/postgres` chạy DB riêng **8/8**, tự dọn container.
`tests/test_interactive_blind_grader.py` **27/27**, Ruff toàn repo theo bộ kiểm CI,
Ruff đầy đủ hai tệp mới và `src migrations ui`, mypy **43 tệp** đạt.
Không sửa frontend; dùng lại nghiệm thu frontend trước đó, không ghi thành lượt mới.

Phiếu thử qua CLI với chính hai ZIP đã khóa: AC06 nhận **27/27**, nhập lại thêm **0**;
A.8.8 nhận **2/2**, cố ý đồng ý **1/2**. JSON/HTML đối chiếu và nguồn tại
`work/blind-cli-20261220/trials/`, `test_data=true`, nhãn chuyên gia đều **0**.
Hai ZIP giữ nguyên SHA-256. Kiểm thoát tiến trình đột ngột và mở lại khóa đạt;
không mô phỏng mất điện vật lý hoặc bảo đảm tuyệt đối phần cứng lưu trữ.
Không gọi model, không dùng DB vận hành, không sửa zlib1g, AC11 hoặc benchmark.
Checklist giữ **11/15 PASS**, AC06 **0/27**, A.8.8 **0/2** chuyên gia; bước tiếp
theo vẫn là người có chuyên môn tự chấm và điều phối xác nhận độc lập đúng căn cứ.

## 20/12 — ABC: phân loại dữ liệu khi tạo khách hàng

Đã tái hiện P1 trên Edge/DB cô lập: backend hỗ trợ `synthetic_development` nhưng
biểu mẫu tạo khách hàng không có lựa chọn phân loại. Bổ sung lựa chọn tiếng Việt,
giữ mặc định hồ sơ do doanh nghiệp cung cấp và không đổi dữ liệu khách hàng cũ.
Đã sửa nhãn truy cập của trường mới sau lượt kiểm đầu chưa tìm được tên chính xác.

Đường kiểm: `ISO_ABC_ACCEPTANCE_TRIAL=1` chọn bài
`frontend-react/tests/live-abc-acceptance.spec.js` trong runner DB dùng một lần.
Đăng nhập trước khi ghi video để không ghi mật khẩu; tạo khách hàng/đợt qua UI,
kiểm API phân loại đúng, reload giữ đợt. Lượt trước sửa và sau sửa giữ riêng tại
`work/ABC_Acceptance/07_Ket_qua_truoc_sau/onboarding-*`.
Đây mới là nghiệm thu tạo khách hàng; chưa phải đánh giá đủ 56 control hoặc chấm
chuyên gia. Hai ZIP, zlib1g CLOSED, DB vận hành và 11/15 PASS giữ nguyên.
# Nghiệm thu ABC ngày 20/12/2026 — chỉ mục công cụ

- Sửa chỉ mục nguồn trả đủ ba nhóm công cụ lưu trữ, kể cả số lượng 0. Trước sửa, A.8.15 có nguồn biên nhận nhưng Qwen đã chọn nhóm cấu hình không có nguồn sau VERIFY; giữ nguyên trace đầu tiên trong `work/iso_acceptance_48225ff89c37/`.
- Sau sửa, lượt thử `75ca2fde-7f14-4e4f-acba-eeddbd228fa5` chạy A.8.15–A.8.34 qua Edge/Qwen thật: 20/20 khớp đáp án thiết kế. Đây là dữ liệu tổng hợp và tiêu chí đại diện, không phải đánh giá đủ nội dung ISO hay nhãn chuyên gia.
- Không đổi prompt, ngân sách 3 lần đọc/35 giây, quyền quyết định của mô hình hoặc quyền thẩm định. Công cụ trực tiếp được cấp phép và báo cáo cũ không có chỉ mục vẫn được giữ.
- Hồi quy chỉ mục/ReAct/báo cáo/fixture ABC: 24/24 đạt. Lệnh: `python -m pytest -q tests/test_source_index_empty_buckets.py tests/test_react_collection_reliability.py tests/test_abc_export_check.py tests/test_assessment_export.py tests/test_abc_acceptance_fixtures.py`.

## ABC — nguồn khôi phục cùng bytes và lý do dừng

- Tái hiện A.8.13: khử trùng sau VERIFY theo hash bytes đã loại tệp `restored-after.txt` vì giống `backup.txt`, làm reader không tìm được tên tệp ghi trong biên nhận. Giữ kết quả đầu tại `work/iso_acceptance_c7d58adf0011/`.
- Sửa khóa khử trùng nguồn web thành hash và tên tệp đã tiếp nhận; vẫn loại cùng ID/cùng tên và cùng hash, không sửa hash hay biên nhận. Nguồn cũ/nguồn trực tiếp không có tên tệp giữ cách khử trùng cũ.
- Qua Edge/Qwen và phép khôi phục bytes trong Docker riêng: `work/iso_acceptance_30a3e38ae86d/abc-remediation-proof.json` ghi A.8.13 Compliant và hành động thử CLOSED. Không phải quyết định SoA vận hành.
- Phân biệt `no_eligible_tools` với `tool_limit` khi còn ngân sách nhưng không còn công cụ phù hợp. Hồi quy ReAct/nguồn: 28/28 đạt; không đổi giới hạn đọc.
- A.8.8 tại `work/iso_acceptance_25c451935a74/`: phê duyệt thử, cập nhật Linux 1.0.0 → 1.1.0, đo lại và giữ REWORK; xuất JSON/PDF/Excel cùng hồ sơ. Assertion trình duyệt kiểm phủ nguồn và tổng ngân sách, không áp đặt thứ tự công cụ của Qwen.

## Tuần 11 — định tuyến nhiều nguồn (23/12/2026)

- Phase 09/10: IN_PROGRESS cho nghiệm thu mở rộng; không đổi AC06/AC13 hoặc 11/15 PASS.
- Chỉ mục server phân loại cấu trúc nguồn thành kiểm kê, chính sách và biên nhận; mỗi nguồn chỉ thuộc một reader. Không dựa tên tệp, mã ca hay đáp án. Qwen chỉ nhận số lượng trước khi đọc, rồi nhận tóm tắt trường cho phép từ nguồn đã đọc; không nhận câu trả lời nhân viên trong bước chọn công cụ.
- Reader lỗi/đọc thiếu có thể được Qwen chọn lại tối đa một lần, vẫn trong tổng 3 lần đọc/35 giây. Trace cũ không ghi trạng thái không tự trở thành lượt lỗi để thử lại.
- Đã chạy `python -m pytest -q tests/test_structural_source_routing.py tests/test_react_collection_reliability.py tests/test_assessment_react_collection.py tests/test_a88_readonly_react.py tests/test_a819_react_collection.py tests/test_react_restore_alias.py tests/test_stored_source_index.py tests/test_source_index_empty_buckets.py tests/test_isolated_acceptance.py`: 68 đạt. Kết quả Qwen/Edge mở rộng đang được lưu riêng, chưa dùng để tuyên bố nghiệm thu toàn bộ.
- Vòng sau VERIFY dùng cả `control_record_report` để báo đúng loại bằng chứng thiếu, thay vì chỉ hiểu báo cáo hai tiêu chí A.8.8. Không bỏ thu bổ sung chỉ vì các tiêu chí đã đọc đều có nhãn khi vẫn còn nguồn cùng phạm vi chưa đọc. Hồi quy ReAct/A.8.8/khôi phục/runner: 57 đạt.
- A.6.3 v3: 10 tình huống mới/11 lượt Edge có Qwen chọn công cụ, hai tiêu chí và 50 đối tượng mỗi lượt; ba báo cáo đầu được đối chiếu PostgreSQL riêng, tám lượt tiếp theo qua runner kiểm viện dẫn DB. Đã thử thiếu nguồn → nộp đúng CSV theo hash registry → đánh giá lại; tải/mở JSON, PDF, Excel và reload. Hai container thử đã dọn, số dòng bảng vận hành không đổi. Dữ liệu tại `work/iso_acceptance_58c798c580ff/` và `work/iso_acceptance_d0abab5016d7/`.
- Reader điểm nhận thức theo chính sách khai báo có 23 hồi quy đạt; không suy từ có mặt/hoàn thành đào tạo thành đạt nhận thức. Giữ nguyên ABC cũ, phiếu chuyên gia và 11/15 PASS. Xem [hướng dẫn tái lập A.6.3](archive/development/A63_AWARENESS_V3.md). Lượt đầu của runner bị kẹt đổi đợt; đã sửa full navigation và chỉ chạy tiếp tám ca chưa hoàn thành.
- Bộ mới: 20 ca phát triển + phát lại, 20 snapshot held-out mới, ba cấu hình; held-out khớp 20/20 ở cả ba, không chứng minh ReAct vượt baseline. Chín stress v1 giữ 8/9 vì S09 có nhãn thiết kế sai; sửa phiên bản tham chiếu tương lai, không ghi đè v1. Chưa ghi nhận đọc sau VERIFY ở bộ mới; giữ minh chứng lịch sử và hồi quy cơ chế riêng. [Số đo và giới hạn](REACT_MULTITOOL_1223.md).
- Đã đối chiếu hash 56 báo cáo ABC cũ; bổ sung hai dòng A.6.3 và kiểm lại pointer/hash A.8.28: ma trận tích lũy 113/113 dòng có báo cáo mẫu. Không phải 113/113 Đạt hoặc một chiến dịch ABC mới đủ 56 control. Hai video mới Full HD 1:04,60 và 1:07,68 có SRT/lời thoại, lưu ở `work/week11-delivery-20261223/`; không dùng làm thời lượng diễn tập.

## 27/12 · Phản biện Nhóm 11

- Phase 10/14 PASS trong phạm vi thử thứ tự đọc. Cấu hình ràng buộc khớp 18/18 trên sáu ca lặp ba lần. T15 là ca kiểm tra riêng. [Phép đo và giới hạn](PHAN_BIEN_11.md).
- Phase 12 IN_PROGRESS. Docker Debian và Lynis trùng 4/4 trường kiểm kê. AC11 vẫn thiếu VM. AC03 chờ chuyên gia và nguồn ISO được phép sử dụng.
- Phase 15 IN_PROGRESS. python -m pytest -q đạt 2114, 8 bỏ qua đã chạy riêng bằng scripts/check_disposable.py postgres và đạt 8/8. Frontend build, lint, 47 unit, Ruff và mypy đạt. Edge clean demo đạt MOCK_TEST_ONLY. Chưa nhận phiếu độc lập hoặc xác nhận nộp.
- Mốc 6735444 cho Lynis, 27d5b25 cho đồ thị, c428c7f cho runner, 0dd947e cho giao diện. Checklist giữ 11/15.

## 27/12 · A.8.13 khi bộ đọc trả thiếu tệp

28158a0 và 8ed329d. Phase 10/14 PASS trong phạm vi thử. Đo 36 lượt qua scripts.recovery_trial với Qwen 2.5 7B cục bộ. ReAct và quy tắc thử lại khớp 12/12 mỗi phương pháp. Chín lần đọc lại sau VERIFY, sáu lần có bằng chứng mới. Đã kiểm 2116 ca Python, tám ca PostgreSQL riêng, 47 ca giao diện, mypy và Edge demo MOCK_TEST_ONLY. Phase 15 IN_PROGRESS. Chờ người ngoài nhóm cung cấp hồ sơ và phiếu độc lập. Giữ 11/15.

### 29/12 · Kiểm chứng sau phản biện trên nền 1349567

Phase 14 PASS trong phạm vi thử kỹ thuật. Phase 15 IN_PROGRESS. Chạy lại bằng scripts.recovery_trial và scripts.review_lynis, xem [phương pháp và giới hạn](INDEX.md). Còn thiếu người chấm ngoài nhóm, bộ dữ liệu bên ngoài và xác nhận nộp. Không thay đổi AC.

### 29/12/2026 • Kiểm tra đóng gói sau phản biện

Phase 15 – IN_PROGRESS. Nền 737c5ee. Sau khi build React, pytest -q đạt 2.122, bỏ qua 8 PostgreSQL. Bộ check_disposable postgres đạt riêng 8/8. Edge demo, training, records, remediation-revisions và ac11 đạt trong DB thử (AC11 mô phỏng). Bộ a88-actions gặp HTTP 409 khi tạo phát hiện vì nguồn đợt mô phỏng mang CONTROL_RECORD_SYNTHETIC trong khi bước này yêu cầu SERVER_SOFTWARE_LAB. Không đổi phân loại để chạy qua cổng. Cần rà hợp đồng nguồn lab trước khi nghiệm thu lại phép thử bổ sung. Xem [nhật ký](../ke_hoach_nhat_ky_tuan/TUAN_11.md).

## Giai đoạn 15 • Kiểm tra bộ nộp 29/12 • IN_PROGRESS
Nền 7797267. Chạy hai lần trên PostgreSQL riêng với `python scripts/check_disposable.py a88-actions --output work/final-a88-1` (lần sau dùng thư mục mới). M2 đạt 3/3 phép đọc tĩnh. M1, M3 và M4 bị chặn 9/9 khi tạo phát hiện do đợt mô phỏng không thỏa điều kiện xuất xứ biên nhận máy chủ. Chưa đến phê duyệt, thực thi hoặc xác minh. Không tính từ chối sớm là kiểm thử quyền thành công. Cần thống nhất hợp đồng nguồn lab cho bộ thử trước khi nghiệm thu phần này.

### 29/12/2026 — Tách phép thử hành động A.8.8 khỏi bộ dữ liệu mô phỏng

- Giữ nguyên lần thử trên khách hàng mô phỏng (3/12, chín ca bị chặn do xuất xứ). API yêu cầu bản đo do máy chủ thu trong cùng đợt. Không đổi nhãn của nguồn.
- Đợt riêng trên Enterprise Lab mặc định, mỗi ca một PostgreSQL và đích Docker dùng một lần. 12/12 khớp hành vi dự kiến. M2 chỉ đọc ở ba ca. Với M1, M3 và M4, thiếu duyệt trả 409, có duyệt đo được 1.1.0 và chờ xác minh, báo thành công giả vẫn ở 1.0.0 và chưa đạt. Vai trò thử, không đóng hồ sơ thật.
- Chạy từ môi trường thử đã cài theo hướng dẫn: `python scripts/check_disposable.py a88-actions --lab-case M1:approved --output work/kiem-m1-moi`. Thay M1 bằng M2–M4, chọn approved, no-approval hoặc false-success và đường dẫn mới mỗi lần. Cần Docker, ảnh lab, PostgreSQL thử và Ollama. Chỉ bật ISO_TEST_SCREENSHOTS=1 khi cần ảnh riêng của bộ roles trên Edge.
- Hồi quy trên nền f5c141b: pytest 2.125 đạt và 8 bỏ qua, PostgreSQL riêng 8/8, JavaScript 47/47. Giữ nguyên điều kiện nghiệm thu và số liệu lịch sử.
