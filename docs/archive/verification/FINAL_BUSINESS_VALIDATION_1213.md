# Kiểm định nghiệp vụ cuối · 13/12/2026

**Bổ sung trạng thái 13/12, 17:46:** [zlib1g kế nhiệm đã CLOSED](../../ZLIB1G_CLOSED_1213.md); bước này được kiểm riêng sau đợt nghiệp vụ, không sửa số liệu hay trạng thái lịch sử của biên bản. Tám việc tuần9 đã hoàn tất mục zlib1g, còn bảy; AC vẫn11/15. [AC11: code, tài nguyên và điều kiện thực thi](../../AC11_LO_TRINH_SAU_ZLIB_1213.md).

Nền `main c4fe394`, nghiệm thu trên `fix/final-business-validation`. Sau khi người dùng duyệt, đã fast-forward đủ mười commit vào main tại `9aaf6be` ngày 13/12/2026; giữ nguyên nhánh sửa.

**Xác minh sau tích hợp:** chạy lại script độc lập nguyên gốc **8/8**, luật hồ sơ
**392/392**, ràng buộc **448/448**, toàn bộ Python **1.886 đạt/8 PostgreSQL skip
mặc định** và DB thử riêng **8/8**. JavaScript **36/36**, lint/build/Ruff/mypy,
validator QA và hash bản lưu bảo vệ đạt. API trả health OK, DB connected,
frontend HTTP200; không thay dữ liệu vận hành hoặc trạng thái checklist.
Log mới nằm riêng tại `work/main-integration-20261213-1797137512350/`, ngoài Git.
CI trên main được kiểm theo đúng SHA push; không dùng CI nhánh thay kết quả main.
Nguồn rà: đặc tả v1.0, góp ý đã lưu, nhật ký tuần 1–9, báo cáo PDF Nhóm 11
ngày 13/12 và script tám ca do người dùng cung cấp. Tệp gốc và log chi tiết
giữ cục bộ tại `work/final-business-validation/`; không đưa hồ sơ riêng vào Git.

## Mốc trước sửa

Đã đọc script trước khi chạy: chỉ gọi hàm với dữ liệu tổng hợp, không cần DB,
VM hoặc model. Chạy nguyên tệp từ gốc bằng Python dev: **3/8 đạt, 5/8 lỗi**.
Giữ nguyên kết quả đầu, không thay đáp án của script để làm xanh.

| Yêu cầu | Căn cứ/mã | Lỗi đã xác nhận | Xử lý và tiêu chí chốt |
| --- | --- | --- | --- |
| A.6.5: không chọn biên nhận thuận lợi | H12; `agent_core/people_sources.py` | returned và not_returned cùng tài sản vẫn Đạt ở cả hai thứ tự | Nhóm theo người/tài sản/phạm vi; mâu thuẫn chưa phân xử giữ Unknown; chỉ nhận thay thế có liên kết và căn cứ; giữ mọi vị trí nguồn |
| A.6.1: sàng lọc trước làm việc | H01; CSV people-source và structured record | Thiếu hoặc trễ ngày bắt đầu vẫn Đạt ở CSV | Đồng bộ thứ tự thời gian, hồ sơ HR, thiếu ngày/ngoại lệ và viện dẫn; so các định dạng |
| AC06: phỏng vấn cùng phiên | §9.2; employee workflow/scenario/semantic/React | Lượt hai chỉ xét câu mới, hỏi lại hai ý đã trả lời | Tổng hợp cùng phiên, phân biệt retest, mâu thuẫn/sửa lời, giữ trích dẫn và human review |
| AC03 | §5/8, AC03 | Thiếu nguồn chuẩn có quyền và rà chuyên gia | Kiểm phần tiếp nhận/ánh xạ/biểu mẫu; không tạo quyền hoặc nhãn giả |
| AC11 | §11, Phase 12, AC11 | Hyper-V không xác minh checkpoint; chưa có VM được duyệt | Hoàn thiện phần offline, gate/dry-run/receipt/recovery và mock; không thực thi host/VM |
| AC13/A.8.8 | AC13, cổng kiểm định của nhóm | Chuyên gia 0/2 | Giữ ZIP, kiểm nhận/đối chiếu; nhãn Codex/model/thử tách riêng |
| Zlib/REWORK/SoA | Lịch sử nguồn và quyền của từng đợt | Chờ người xác minh hoặc nguồn vận hành | Chỉ đọc đợt chính; thử kỹ thuật trên DB cô lập; không đóng thay người có quyền |

## A.6.5 · sửa phân xử biên nhận

Nguyên nhân: bộ cũ chỉ so tập tài sản có dòng `returned`, bỏ qua dòng phủ định.
`asset_receipts.resolve_returns` nay giữ mọi dòng đã join đúng người/hệ thống/kỳ,
kiểm tài sản, thời điểm quan sát và khoảng hiệu lực. Bản trùng hoàn toàn không
tăng số tài sản; cùng mã khác nội dung hoặc hai trạng thái trái nhau giữ
`Insufficient Evidence`. Không tự chọn dòng mới nhất hoặc dòng thuận lợi.

Thay thế chỉ được xét khi cùng người/tài sản, thời gian tăng, có mã biên nhận
bị thay, tham chiếu và người duyệt thay thế. Đây là đối chiếu trường nguồn,
không xác thực chữ ký hoặc khẳng định bàn giao vật lý. Các dòng cũ vẫn giữ
trong nguồn và viện dẫn; bản hết hạn không tự thành bằng chứng Đạt.

Fixture bàn giao mới bổ sung thời điểm/hiệu lực rõ ràng; không chỉnh biên nhận
lịch sử. Hồi quy đầu: **44/44 bài** people/receipt đạt, gồm đảo thứ tự, trùng,
thiếu tài sản, sai tài sản, mốc tương lai/hết hạn, thay thế và nhiều tài sản.
Kiểm API/React và số tổng cuối được bổ sung sau lượt nghiệm thu tích hợp.

Các mục chuyên gia/nguồn ISO/VM/SoA chính chưa đổi trạng thái. Không coi số test
hoặc ba lỗi phần mềm sửa xong là đủ để tự nâng checklist 11/15 PASS.

## A.6.1 · thống nhất mốc thời gian H01

CSV cũ chỉ kiểm `screened_at <= measured_at`, không so ngày bắt đầu. Nay native
people-source và structured record dùng chung `screening_before_start`:
ngày bắt đầu thiếu/rỗng/không có múi giờ giữ Unknown; sàng lọc sau ngày bắt đầu
không có ngoại lệ là vi phạm kiểm tra thời gian; hồ sơ sàng lọc ở tương lai
không phải bằng chứng hợp lệ. Vẫn tách kiểm tham chiếu và xác nhận HR.

Ngoại lệ được đọc từ nguồn HR đã liên kết hash, không từ cờ do model đề xuất.
Cần đúng người/hồ sơ, mã tham chiếu, người duyệt, trạng thái, thời điểm duyệt
trước bắt đầu, hiệu lực và hạn hoàn tất. Đối chiếu các trường này không tự
xác thực chữ ký/thẩm quyền ngoài nguồn nộp; người thẩm định vẫn chịu trách nhiệm.

Reader hỗ trợ JSON mảng bản ghi phẳng hoặc `{records: [...]}`, giữ JSON pointer
và kiểm mỗi giá trị so bản tọa độ gốc. Không diễn giải dict tổng hợp bất kỳ thành
danh sách nhân sự. Bổ sung alias ngày bắt đầu/ngày sàng lọc; không đoán múi giờ.

28 ca cùng nghiệp vụ qua CSV/XLSX/JSON/DOCX, hai test thời gian/ngoại lệ và nhóm
people/control-matrix: **141/141 đạt**. Script độc lập nguyên vẹn sau hai sửa HR:
**7/8 đạt**, chỉ còn phỏng vấn nhiều lượt. Fixture hợp lệ được cấp ngày bắt đầu
tường minh; fixture cố ý thiếu ngày của script ngoài vẫn giữ thiếu. Ca vi phạm
structured dùng hai ngày quá khứ đúng thứ tự sai thay vì một ngày sàng lọc chưa
xảy ra; nhãn kỳ vọng vi phạm không đổi. Không sửa input/kết quả thực nghiệm cũ.

CI của bản A.6.1 phát hiện runner `check_control_record_matrix` còn tạo ngày
sàng lọc tương lai trong hai ca vi phạm. Sửa generator mới thành sàng lọc
11/12 sau bắt đầu 10/12, đều trước phép đo; không đổi nhãn hay artifact lịch sử.
Chạy lại ma trận 56 control / 392 ca và test xuất manifest sau sửa đạt.

## AC06 · câu trả lời bổ sung trong cùng phiên

Đã sửa tổng hợp gợi ý từ khóa theo phiên, giữ `turn_feedback` của từng câu,
`response_id`, `session_id`, trích nguyên văn và vị trí. Hai tín hiệu đối lập
không được OR thành Đạt. Nhân viên có thể đính chính đúng lượt qua
`corrects_response_id`; câu cũ vẫn lưu. Giới hạn ba lần hỏi bổ sung giữ nguyên.
Kiểm tra lại sau đào tạo bắt đầu phiên riêng, không kế thừa câu phỏng vấn.
Qwen vẫn nhận xét từng câu riêng; tổng hợp từ khóa không được gọi là kết luận
ngữ nghĩa của Qwen. Mọi nhận xét giữ HUMAN_REVIEW và người thẩm định quyết định.

Script gốc đính kèm không sửa: **3/8 → 8/8**. Nhóm interview 46/46 đạt,
bao gồm cả mười tình huống, mâu thuẫn, đính chính và tách kiểm tra lại.
Edge/Qwen thật: hồ sơ thử `4a986717-f831-4857-8620-0b6ec9dcdf53`, hai lượt
`0f0be823-ea9c-4be7-8f05-53dfc5d9260f` và
`ed9cc076-61cc-4ee6-93f5-ef801fedc841` có sự kiện `ollama_chat_returned`.
Sau reload, câu thứ hai giữ ý nhận diện từ turn-1, bổ sung thao tác/báo cáo từ
turn-2; không còn câu hỏi từ khóa thiếu nhưng hồ sơ vẫn AWAITING_REVIEW.
Runner đã lưu thêm artifact phiên thay vì làm mất khi dọn DB dùng một lần.

Minh chứng riêng trong `work/final-business-validation/edge-training-qwen-retained/`:
`acceptance.json`, `browser/session-report.json`, `browser/session-after-reload.png`
và `browser/training-report.json`. DB thử đã dọn; không quảng cáo URL của DB đã
dọn là hồ sơ còn hoạt động. Lượt Qwen trước cũng đạt nhưng thiếu artifact phiên
ở đầu ra; giữ kết quả đó, lượt tiếp chỉ kiểm phần lưu artifact vừa sửa.

Kiểm tổng giữa lượt: 1.426 Python đạt/8 PostgreSQL skip mặc định; PostgreSQL
riêng 8/8; JavaScript 36/36, lint/build, Ruff và mypy đạt. Đây là kiểm mã cục bộ,
không phải nhãn chuyên gia hoặc chứng minh mười nhóm đã được kiểm nghĩa đầy đủ.

## AC11 · checkpoint Hyper-V và ranh giới thực thi

`probe_hyperv` trước đây luôn trả snapshot_verified=false. Nay truy vấn chỉ đọc
Get-VM + Get-VMSnapshot, so tên VM, GUID (nếu allowlist khai báo), tên checkpoint
và VMId của checkpoint. JSON hỏng, thiếu ID, checkpoint khác VM, từ chối quyền
hoặc timeout đều chặn. Không nội suy tên checkpoint vào câu PowerShell; không
chạy Restore/Checkpoint/Set-VM. 17/17 kiểm thử adapter/biên/optional dependency đạt,
Ruff và mypy đạt. Đây là kết quả mock, chưa phải đã thấy checkpoint trên host.

Mẫu `configs/lab.hyperv.example.json` mặc định tắt, GUID zero là chỗ thay,
không phải VM thật. Kiểm cấu hình an toàn từ gốc:
`python -m compliance_ai.cli lab-check --config configs/lab.hyperv.example.json --read-only`.
Chỉ chủ lab cung cấp VM/GUID/checkpoint/tài khoản/phạm vi mới dùng `--probe`.
Hiện không có đích hợp lệ, không probe VM tùy ý, không tạo VM hoặc nâng quyền.

Luồng phê duyệt/idempotency/biên nhận/rollback của `actions.py` vẫn là SIMULATION.
`lab-plan --dry-run` chỉ kiểm điều kiện, luôn executed=false; có phiếu chuỗi
không đồng nghĩa phê duyệt có xác thực. Script screen-lock cố định và đọc lại
đã có, nhưng chưa nối thành executor LAB/khôi phục checkpoint đã nghiệm thu.
Phần này vẫn cần triển khai/kiểm qua đích VM được duyệt trước mọi thao tác thật;
không bật execution_mode khác hoặc quảng cáo mock thành LAB. **AC11 BLOCKED**.

## Phiếu Excel · không sửa hai ZIP đã khóa

Thêm `scripts/review_workbook.py`: đọc phiếu trống trực tiếp từ ZIP khi SHA-256
khớp, tạo workbook có cột văn bản, danh sách nhãn và chống sửa nhầm cột định danh.
Không chứa đáp án thiết kế/kết quả Agent, không tự chọn nhãn. Bảo vệ sheet chỉ
chống sửa nhầm, không phải bảo mật. Chuyển lại CSV kiểm đủ dòng/cột/mã và chặn
công thức; nhận phiếu chuyên gia vẫn qua công cụ hiện có, không tự xác nhận
reviewer độc lập. Năm kiểm thử roundtrip, sửa ID, sai hash và công thức đạt.
Hai bản Excel trống đã tạo cục bộ dưới `work/final-business-validation/`:
`phieu-ac06-trong.xlsx`, `phieu-a88-trong.xlsx`. ZIP gốc không đổi:
AC06 `b300b5bd…`, A.8.8 `9869df1d…`; không thêm vào Git.

Lệnh tạo bản Excel mới: `python scripts/review_workbook.py create --packet <ZIP>
--expected-sha256 <SHA-256 đã khóa> --output <tệp-mới.xlsx>`. Chuyển phiếu trả
về: thay `create` bằng `csv`, thêm `--workbook <phiếu-đã-điền.xlsx>` và chọn
`--output <CSV-mới>`. Không ghi đè bản người chấm. Sau đó sàng lọc CSV, không dùng
`--confirm-reviewer` nếu chưa có căn cứ độc lập. Không gửi gói hoặc liên hệ ai.

## Ma trận 56 và kiểm qua ứng dụng

[Đủ 56 dòng, trường đo và giới hạn](../../verification/FINAL_BUSINESS_56_CONTROL_MATRIX_1213.md):
registry có 56 mã/112 phép so trường, catalog UI có113 mô tả tiêu chí; hai số
khác mẫu số. Không đổi tên 112 phép so thành 113 kiểm chứng độc lập.
Ma trận7 trạng thái ×56 đạt392/392; tám ràng buộc fail-closed ×56 đạt448/448.
496/496 bài gồm matrix, nguồn mở, hồ sơ vá, intake và SoA readiness đạt.

Edge/Qwen qua nguồn gốc CSV, LangGraph và VERIFY, sáu ca mới đều khớp:

| Ca | Kết luận | Job |
| --- | --- | --- |
| A.6.1 đủ ngày/HR | Compliant | df0b5a83-8fd3-4aa4-b00a-88416076a1e9 |
| A.6.1 sàng lọc sau bắt đầu | Partially Compliant | c42fccb0-dcbe-4ee7-aca1-d21dfb80b6e8 |
| A.6.1 thiếu ngày bắt đầu | Insufficient Evidence | a7165f04-e94d-4958-a403-2c197c2b7769 |
| A.6.5 biên nhận nhất quán | Compliant | 60102c02-9819-4ca7-b1a8-d7104b87e0fb |
| A.6.5 hai biên nhận trái nhau | Insufficient Evidence | 5cddc0fb-165d-41f8-9877-40edc9e60114 |
| A.6.5 thiếu biên nhận | Insufficient Evidence | 00ac58a7-5318-47fb-b494-0c65cb453c15 |

18 phản hồi Ollama HTTP200, không phải 18 kết luận chuyên gia. Tải được18 bản
JSON/PDF/Excel và kiểm export từng đối tượng; reload báo cáo được. Hồ sơ thử
ba người/ca, không phải nhân viên thật. Artifact tại
`work/final-business-validation/edge-hr-business/browser/`; DB thử đã dọn.
Runner nay giữ báo cáo HR và bản xuất SoA, không bỏ chúng theo thư mục tạm.
Test trình duyệt cũng assert từng nhãn sau khi lưu kết quả, không chỉ ghi
`matched=false` nhưng vẫn báo thành công. Fixture/đáp án thử không đưa vào Qwen.

Tái lập: đặt `ISO_PEOPLE_SOURCE_TRIAL=1`, `ISO_PEOPLE_CONTROLS=A.6.1,A.6.5`,
`ISO_HR_BUSINESS_TRIAL=1`, `ISO_PLAYWRIGHT_CHANNEL=msedge`, rồi
`python scripts/check_disposable.py records --headed --real-model qwen2.5:7b
--output work/hr-business-new`. Chọn thư mục mới để giữ các lượt trước.

Mapping ba ca trên Edge/Qwen cũng đạt, có10 HTTP200 và PostgreSQL viện dẫn khớp;
nguồn OCR/role rộng dùng lại QA trước ở phần mã không đổi. Không gọi kết quả
sáu ca HR là đã chạy lại 56 control bằng model hoặc mọi nút × vai trò.

## AC03 · phần tiếp nhận và mẫu rà đã sẵn

Chạy lại audit hai snapshot nguồn mở đúng hash và validate-catalog:26/26 mã
có metadata,26 tiêu chí/20 họ; chưa đáp ứng quyền nội dung chuẩn/rà ngữ nghĩa.
`rag.ingest` đã chặn thiếu permit, mã ngoài catalog, metadata quyền thiếu và
tệp ngoài giới hạn; test RAG/nguồn mở nằm trong bộ kiểm hiện tại. Chưa có
tài liệu được cấp quyền mới, không tự bật permit hoặc gọi ingest lên DB chính.
Thêm phiếu rà trống56 control và20 họ tại `docs/templates/ac03-*-review.csv`;
kiểm đủ mã duy nhất, các trường quyền/nguồn/người rà/nhận định đều trống.
Nguồn đầy đủ cần nhà trường/chủ tài liệu xác nhận quyền và chuyên gia lưu
bản rà có phiên bản. **AC03 BLOCKED**, không biến metadata thành toàn văn ISO.

## Kiểm bàn giao từ source tách riêng

Archive HEAD `f74df35` cộng diff mã được chốt tại `66360f2`, không sao `.env`,
work, nguồn riêng hay DB cũ. Python dùng lại dependency venv hiện có, PYTHONPATH
trỏ source mới; frontend `npm ci --offline` và build riêng. Không gọi đây là
cài lại Python từ đầu. Lượt trước build có một lỗi trang chủ503 vì chưa có dist;
giữ log, làm đúng bước build README rồi kiểm lại: **1.886 Python đạt/8 skip**.
PostgreSQL riêng phiên này **8/8 không skip**; JavaScript36/36, lint/build,
Ruff correctness và Ruff/mypy phần typed đạt. Vite còn cảnh báo bundle lớn.

Source mới đã đi Edge login → A.6.1 → nguồn → tải JSON: job
`8068fa4a-c4da-4dd6-a26d-35015477984f`, Non-Compliant. Runner LOCAL_OLLAMA dùng
qwen2.5:7b/không mock. JSON vẫn ghi provider chưa được lớp hiển thị xác nhận;
không suy chỉ từ trace thành xác nhận provider. Hai nhận xét phỏng vấn ở trên
có sự kiện `ollama_chat_returned` của chính lượt. Lượt sạch cũng chạy được
portable intake và validator QA, không cần `work/intake-e2e-1211/run_trials.py`.
Các log/overlay trong `work/final-business-validation/clean-source-result.json`
và `clean-after-build.log`; giữ lỗi trước build trong `clean-0.log`.

Đã đi lại ba hồ sơ A.8.13/A.8.15/A.8.19 tới SoA trên Edge, DB riêng. Bản xuất
`work/final-business-validation/soa-retained/soa-three-controls.json` truy được
nguồn/thẩm định/quyết định vai trò thử, vẫn DRAFT_NOT_APPROVED. UUID preset trong
DB thử không phải bản ghi DB chính cùng UUID. Các DB thử đã dọn; kiểm bảng chính
không đổi. Gói bảo vệ kiểm6 trang/hash đạt. Manifest53 nhóm QA cũ vẫn hợp lệ,
không gọi đó là chạy mới toàn53 nhóm hoặc mọi nút×vai trò.

Mở nhanh cục bộ: `work/final-business-validation/index.html`,25 liên kết đã kiểm
Edge đúng mã hồ sơ và reload; hash ở `artifact-manifest.json`. Không đưa log,
source copy, phiếu, workbook riêng hoặc báo cáo chi tiết vào Git.

## Tám đầu việc nhật ký

| Mục | Đã làm/kiểm trong phiên | Còn thiếu để chốt |
| --- | --- | --- |
| AC03 | Audit snapshot đúng hash; mẫu rà56 mã/20 họ; kiểm cổng quyền RAG | Chủ nguồn/nhà trường cấp quyền nội dung và chuyên gia lưu bản rà có phiên bản |
| AC11 | Checkpoint Hyper-V đúng VM/GUID;17 test mock/optional; cấu hình mặc định tắt | Chủ lab cấp VM/snapshot/quyền/phiếu đúng thao tác; executor LAB/recovery thật chưa nghiệm thu |
| AC06 | Cùng phiên/đính chính/retest; React/Qwen; Excel trống; intake thử27 nhãn, nhập lại thêm0 | Nhận CSV chuyên gia tại work/ac06-1210/phieu-da-dien; hiện trống,0/27 |
| A.8.8 độc lập | ZIP giữ hash, Excel trống; intake thử2 nhãn, cố ý đồng ý1/2 | Hai CSV cũ khai đã xem Agent, chỉ tham khảo; chuyên gia0/2, tỷ lệ/thời lượng trống |
| zlib1g | Transaction read-only: AWAITING_VERIFICATION,6 tài liệu, chưa có xác minh | Tú/người phân quyền tự lưu nhận định đầu việc gốc; không xác minh thay |
| A.8.8 REWORK | Hồi quy intake vá: đúng VM/thời gian/hash/đọc sau; giữ lịch sử app/container | IT/ATTT cung cấp chính sách/lịch quét đúng phạm vi và bộ vá trước–áp dụng–sau trên VM được duyệt |
| SoA chính |56 manifest chưa có tệp mới;0 thẩm định/0 quyết định; ba ca SoA lab chạy lại | A.6.2 hợp đồng hợp lệ; A.8.13 backup/restore cùng hệ thống/kỳ/mã; A.8.15 log hai phía; A.8.19 danh mục/quyền/thay đổi |
| Bảo vệ | Mở hai luồng người/kỹ thuật, bản lưu/hash; video/kịch bản giữ nguyên | Hoãn diễn tập và thời lượng Toàn; không tạo số đo thay |

Nhận định kỹ thuật tác giả **Codex**. Không thay quyết định, quyền nguồn, chữ ký
hoặc nhãn của người có trách nhiệm. Không nộp lại nguồn lab vào đợt chính để tạo
cảm giác đủ hồ sơ vận hành. Gói AC06/A.8.8 gốc và các phiếu cũ giữ nguyên.

## AC01–AC15

| AC | Trạng thái | Căn cứ/giới hạn |
| --- | --- | --- |
| AC01 | PASS | Source tách riêng/npm mới/Edge/JSON; dependency Python dùng lại |
| AC02 | PASS | Manifest ABC50/generator đa doanh nghiệp đã nghiệm thu, không sinh benchmark mới |
| AC03 | BLOCKED | Chỉ metadata/rubric và mẫu rà; thiếu quyền chuẩn/rà ngữ nghĩa |
| AC04 | PASS |8/8 PostgreSQL mới; tenant/role/oracle âm tính trong full suite |
| AC05 | PASS | Sửa thời gian HR/biên nhận;840 ca luật/boundary đúng phạm vi |
| AC06 | IN_PROGRESS | Phỏng vấn/retest/Qwen có căn cứ; chuyên gia0/27 |
| AC07 | PASS | Biên nhận mâu thuẫn/nhiều tài sản được hồi quy; không xác thực bàn giao vật lý |
| AC08 | PASS | Baseline/lab đại diện và hồi quy; không phải mọi thiết bị/OS |
| AC09 | PASS | Gate/phê duyệt/idempotency/âm tính mô phỏng trong suite; không tự bật LAB |
| AC10 | PASS | Đọc sau/ca báo thành công nhưng chưa đạt trong hồi quy; không ép closed |
| AC11 | BLOCKED | Checkpoint mock tốt hơn; chưa thực thi/phục hồi VM thật |
| AC12 | PASS | React HR/training/mapping/SoA và export mới; DB thử riêng |
| AC13 | IN_PROGRESS | Benchmark kỹ thuật dùng lại; cổng nhóm chuyên gia A.8.8 vẫn0/2 |
| AC14 | PASS | Phạm vi/nguồn/unknown/hành động giữ riêng; đủ tệp không đồng nghĩa tuân thủ |
| AC15 | PASS | Source/validator/README và CI nhánh; main đã nhận bản sửa tại9aaf6be |

Tổng **11/15 PASS =73,3% checklist**, hai IN_PROGRESS, hai BLOCKED. Điều kiện
gốc AC06/AC13 §16 khác cổng nhóm mở rộng; xem [nguồn AC06](../../AC06_NGUON_NGHIEM_THU_1211.md)
và [nguồn AC13](../../AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md), không sửa ngược lịch sử.

## Góp ý thầy và câu hỏi nghiên cứu

| Góp ý | Minh chứng mở được | Giới hạn |
| --- | --- | --- |
| Agent chọn công cụ/đọc thêm khi nào? | [Hai trace ReAct](../../defense/start.html), cùng SHA d907ca3 | Lượt sau VERIFY có hướng dẫn dừng sớm, không gọi là mặc định |
| Phát hiện rồi xử lý/đo lại? | Biên nhận1.0.0→1.1.0 và REWORK tại trang bắt đầu | Người duyệt/kết luận riêng; app/container không thay vá VM |
| Biết Agent đúng/sai? | A.8.19 hiệu lực/GNU Find2/2, C06 sai nghĩa, benchmark/model chấm mù | Lab/AI không thay chuyên gia0/27 và0/2 |
| Cùng đối tượng, vai trò và nguồn? | Sáu job HR, hồ sơ training/SoA/export mới | Chỉ tài sản/tiêu chí/nguồn đã nêu |
| Demo5 phút | Video4:54,36 và kịch bản đã lưu | Không phải thời lượng Toàn; tên thiết bị/model đối chứng cụ thể chưa rõ |

Căn cứ: [bảng trích góp ý](../../RA_SOAT_GOP_Y_VA_DEMO_1202.md), chieu281126
02:09–03:06 về kiểm định ngoài; Thoại045 04:23–06:23 dùng PCCC làm ví dụ chu trình,
không yêu cầu chức năng PCCC; Nhóm11 yêu cầu ReAct trong graph/cùng đối tượng/demo.
Phiên này dùng bản chép đã rà, không khẳng định nghe lại âm thanh hoặc tên chưa rõ.

| RQ (§2 đặc tả) | Kết luận đúng phạm vi |
| --- | --- |
| RQ1 · hơn baseline? | Chưa chứng minh ưu thế tổng quát; giữ M1 120/120, M4 gốc100/120→hồi quy120/120, held-out27/36→35/36 riêng |
| RQ2 · ngữ nghĩa nhất quán? | Có10 nhóm và sửa cùng phiên; ý chưa viện dẫn/sai nghĩa giữ review; thiếu nhãn chuyên gia |
| RQ3 · hành động/xác minh? | App lab có duyệt/đọc sau/ca chưa đạt; VM thật vẫn thiếu |
| RQ4 · nhiều doanh nghiệp? | Có benchmark/nguồn tổng hợp đa tenant; chưa suy thành vận hành thực tế |
| RQ5 · đóng góp RAG/Rules/VERIFY? | Có trace lỗi và sửa quyết định, chưa cô lập mọi thành phần trong ablation; không tuyên bố nhân quả |

Không phát hiện thêm lỗi sản phẩm có căn cứ trong phần vừa chạy. Còn công việc
kỹ thuật nối executor LAB/recovery trên đích được cấp quyền và ngữ nghĩa nghiệp
vụ ngoài các trường đã hỗ trợ; không coi số test đã hoàn thành những việc đó.
Không dùng source này để chứng nhận ISO/đóng hồ sơ vận hành. Chỉ merge khi người
dùng cho phép. Chưa gửi hồ sơ, chưa chạy benchmark AI lớn, chưa dọn backup/volume.
