# Nghiệm thu QA trước bảo vệ ·12/12/2026

**Bổ sung13/12:** báo cáo ngoài phát hiện ba lỗi nghiệp vụ mà ma trận UI trước
chưa phát hiện: biên nhận bàn giao trái nhau, ngày bắt đầu/sàng lọc và hỏi bổ
sung mất ý cũ. [Biên bản sửa và phạm vi tái kiểm](FINAL_BUSINESS_VALIDATION_1213.md)
giữ lỗi đầu, đạt8/8 script ngoài, Edge/Qwen và source riêng. 49/1/3 bên dưới
là53 nhóm QA lịch sử, không được dùng để phủ nhận lỗi hoặc coi mọi nghiệp vụ
đã đúng. Không thay artifact, ngày chạy, mẫu số hoặc trạng thái AC còn thiếu.

**Nhánh:** `qa/pre-defense-final`. **Nền:** `4dafa36113378c21a5b86f5789934d6e0abcea92`. Main giữ nguyên. Lượt nghiệm thu ngày 12/12 chưa commit; lượt chốt ngày 13/12 được phép commit/push riêng nhánh QA, không merge. Không đổi đáp án, kết quả thực nghiệm cũ, DB chính, nhật ký riêng hoặc phiếu gốc.

**Mở trên máy nghiệm thu:** `work/qa-pre-defense-final/index.html`. Đường này và các đường `work/` trong ma trận là minh chứng cục bộ, cố ý không đưa lên Git; chúng không có sẵn khi clone. [Danh mục source và hướng dẫn bàn giao](../../qa-pre-defense-final/README.md) cùng các ma trận công khai được đưa vào nhánh QA. Các DB thử đã được dọn; báo cáo ngoại tuyến không giả định cổng thử vẫn đang chạy.

## 1. Kết luận và mẫu số

Bản hiện tại sẵn sàng trình diễn nguyên mẫu trong phạm vi lab đã kiểm. Không đủ căn cứ tuyên bố đã kiểm toán toàn diện56 control, mọi nút×vai trò hoặc hoàn thành toàn bộ đề tài. Checklist vẫn **11/15 PASS**, AC06/AC13 IN_PROGRESS, AC03/AC11 BLOCKED.

| Kiểm kê/phép kiểm | Kết quả | Phạm vi |
| --- | --- | --- |
| HTTP trong source |125 khai báo | Bao gồm7 đường trang tĩnh/redirect, health và login; không phải125 nghiệp vụ độc lập |
| Frontend |51 component,219 khai báo button,19 form | Vị trí input/select/textarea/summary/nav/link có trongCSV; không suy số khai báo thành số click |
| Chính sách đường vào |116/116 thao tác được bảo vệ trả401;9 đường công khai đúng thiết kế | Cả125 khai báo được đối chiếu chính sách; không thay kiểm dương tính từng nghiệp vụ |
| Nhóm chức năng/cổng QA |53 nhóm:49 PASS,1 PARTIAL,3 BLOCKED | Mẫu số do báo cáo phân rã; PASS ghi riêng NEW và REUSED_OR_UNIT; không là tỷ lệ hoàn thành đồ án |
|56 mã qua UI |56/56;112 evaluation trên56 nguồn | Mỗi mã nộp nguồn, chạy2job, tảiJSON/nguồn, kiểmhash vàreload; dữ liệu tổng hợp |
| Phiên quyền được quan sát |933 request;122 cặp handler/method | Metadata không có token/body; một handler có thể dùng cho nhiều routealias |

Không xác nhận lỗi sản phẩm mới từ các lượt test thất bại: DOM/response cho thấy lỗi nằm ở locator/đồng bộ của harness. Không sửa sản phẩm hoặc hạ đáp án để làm xanh test.

**Chưa đo được số nút duy nhất đã bấm trong219 vị trí JSX**, nên không công bố tỷ lệ coverage nút hoặc tự gán0 tổ hợp chưa kiểm. Các đường được nghiệm thu được ghi cụ thể dưới đây; không gọi49 nhóm PASS là toàn website đã được kiểm hết.

[Nhóm chức năng](../../qa-pre-defense-final/business-function-matrix.csv) · [125route](../../qa-pre-defense-final/api-route-matrix.csv) · [vai trò×route×status](../../qa-pre-defense-final/role-route-matrix.csv) · [56control](../../qa-pre-defense-final/56-control-matrix.csv) · [UIinventory](../../qa-pre-defense-final/ui-element-inventory.csv) · [summary](../../qa-pre-defense-final/summary.json).

## 2. Vai trò, quyền và dữ liệu

Schema có hai role toàn cục admin/assessor và bốn role theo đợt consultant/verifier/business_admin/operator. Nhân viên là ràng buộc user↔employee; người xem báo cáo là quyền đọc theo đợt, không tự tạo thêm role độc lập. Với membership chưa gán role, mã hiện hành dùng fallback admin→consultant, assessor→operator; một số endpoint review có quy tắc tương thích legacy riêng.

| Vai trò | Thao tác hợp lệ đã kiểm | Thao tác từ chối đã kiểm | Căn cứ/giới hạn |
| --- | --- | --- | --- |
| Admin/consultant mặc định | Tạo thành viên/khách hàng/đợt; duyệt/giao; quyết định nháp | Version/hash cũ409; thiếu căn cứ422 | roles-observed; không tự có tư cách chuyên gia |
| Assessor thành viên | Nguồn/đánh giá/thẩm định theo quyền | Đợt,nguồn,timeline không thuộc quyền403 | 5spec thật trên DB thử |
| Business_admin | Inventory/yêu cầu/hồ sơ governance | Không ký thẩm định kỹ thuật thay reviewer | Role đợt tách role toàn cục |
| Operator/cộng tác | Việc được giao,nộp biên nhận,gửi xác minh | Không lập/duyệt kế hoạch; không thấy việc không được giao | live-remediation và employee-workflows |
| Verifier thử | UI thẩm định3mã,source/reviewer/SoA truy được | Người thực hiện không ký thẩm định thay vai trò được cấp | A.6.2/A.7.2/A.8.28; không mọi tổ hợp53mã khác |
| Nhân viên đã bind | Phản hồi,NDA,đào tạo,retest,MFA,bàn giao của mình | Không tự bind hoặc nhận danh tính khác; không đọc task người khác | Actor tổng hợp,không giả người thật |
| Người xem báo cáo | Mở vàexport trong đợt được cấp | Đợt không được cấp bị từ chối | Không có roleviewer chuyên biệt |
| Danh tính sai/khách | Trang công khai/login/health | 116API bảo vệ401 | Không thay kiểm mọi payload tấn công |


Kiểm không dừng ởHTTP200: spec có đối chiếu source/evaluation,version,state,actor,tenant,hash,baseline và nội dung export; runner lưu snapshotSQL vào receipt. Tài khoản thử không phải người có thẩm quyền của tổ chức thực.

## 3. Doanh nghiệp mới và chu trình15 bước

ĐợtClientA `cebecd56-2b0e-4cdc-89e6-042f4ac1360d` nằm trong DB `iso_acceptance_21e3d1b5e0af`, tách DB chính. Có inventory,member,nguồn,yêu cầu,phát hiệnA.8.13 và hành động thử. Đợt56profile và ca ứng dụngLinux là các hồ sơ khác, không ghép thành một lượt duy nhất.

| Bước | Thực tế | Thật/mô phỏng/giới hạn |
| --- | --- | --- |
| 1–3:doanh nghiệp/đợt/nhân sự/tài sản/phân công | TạoClientA/B,inventory,membership vàtimeline | API/React/PostgreSQL thật; dữ liệu tổng hợp |
| 4–6:control/nguồn/Agent | UI56mã,56source,112evaluation; Qwen thật riêngA.6.1 | 56profile dùngMOCK_TEST_ONLY selector và luật; không56lượt chuyên gia |
| 7–9:thiếu nguồn/yêu cầu/đề xuất | Giữmissing/stale;request cóhistory;Qwen tạoPENDING_APPROVAL | Rubric nghiên cứu,không chứng nhậnISO |
| 10:duyệt và giao | Role,version,assignment,collaborator được kiểm | Vai trò thử độc lập,không phê duyệt tổ chức thật |
| 11:thực hiện | Actor thử hoàn thànhtask/nộp biên nhận | Mô phỏng nghiệp vụ; không váOS/cập nhậtzlib lại. Biên nhậnLinux lịch sử dùng riêng |
| 12–13:đánh giá lại/xác minh | Nguồn mới,người rà khác người làm,trả lại/đóng hồ sơ thử | Không dùngCLOSED thử để đóngREWORK/zlibgốc |
| 14:SoA | 3thẩm định/3quyết định thử,56dòng xuất;DRAFT_NOT_APPROVED | Không quyết địnhSoA chính |
| 15:PDF/Excel/lịch sử | Đọc lạiPDF3trang,Excel8sheet,cóEMP-001/DEVICE-001/kết luận | Không chỉ kiểmmagicbytes hoặcHTTP200 |


## 4. Ma trận56 mã và tiêu chí

56/56 đi qua nộp nguồnUI,chạy,đánh giá lại,mở/tảiJSON,tải nguồn kiểmSHA vàreload. PostgreSQL có56nguồn/112evaluation; hai mãjob khác nhau mỗi control;báo cáo đầu không bị ghi đè. Không cópageerror trong phép thử56mã.

[Ma trận từng mã](../../qa-pre-defense-final/56-control-matrix.csv) ghi haijob,nguồn/hash,catalog/checks và phần thẩm định. Ba mãA.6.2/A.7.2/A.8.28 có thẩm định trênUI bằngverifier vàquyết định nháp; không nhận56/56mã đã được thẩm định/khắc phục.

**113 tiêu chí catalog khác112 checks trường.** A.8.1/A.8.5 có3 tiêu chí nhưng2 checks;A.8.26 có1 tiêu chí và2 checks. Catalog vàregistry không ánh xạ1-1. Không sửa đáp án hoặc tự tuyên bố113tiêu chí đã được kiểm bằng112checks. Profile trường không chứng minh toàn nội dungISO. Ca thiếu/mâu thuẫn/hết hạn/sai kỳ có hồi quy luật; không gọi đó là từng mã đã chạy mọi loại tài liệu qua model thật.

## 5. Tình huống bất thường

| Tình huống | Kết quả quyết định | Nguồn mới/dùng lại |
| --- | --- | --- |
| Thiếu thông tin | Unknown,không tựĐạt | Python mới;phiếu thử/nguồn gốc giữ riêng |
| Hết hiệu lực | So tạiobserved_at/finished_at;đúngexpires_at là hết hạn | Unit mới;T01/T02 lưu trữ dùng lại |
| Mâu thuẫn/sai doanh nghiệp/sai kỳ | Guard/rubric/binding không tựĐạt | Python mới;NOVA3ca dùng lại |
| Trùng hồ sơ/file | Lô4file:2lưu,1lỗi,1trùng;nộp lại thêm0;hash đúng | Edge mới |
| XLSX nhiều sheet/cột lạ | Người dùng xác nhậnmapping;conflict giữUnknown | NOVA3ca dùng lại;unit mới |
| PDFscan mờ | Pending/unclear không tự xác nhận | OCR9tệp/Edge dùng lại;unit parser/guard mới |
| Mất model | Hai lỗi connection;degraded/Unknown;reloadđúng | Endpointloopback thử bị đóng,không dừngOllama chính |
| API gián đoạn | Lượt cũINTERRUPTED;source ban đầu giữ;source mới vào retry | DB/API/Edge mới |
| Reload khiRUNNING | Cùngjob,0POSTchạy mới | Edge mới |
| Hai retry đồng thời | Cùngjob mới,1evaluation,controlmởkhóa | SQL/Edge mới |
| Khắc phục thất bại | Giữfailed/pending,không tựĐạt | Python mới vàreceiptlab đã lưu |
| Tool báo thành công nhưng chưa đổi | 1.0.0/met=false giữ hồ sơ mở | Biên nhận lịch sử+hồi quy mới |


## 6. Lỗi trước/sau và thay đổiQA

Không có lỗi sản phẩm mới được xác nhận trong phạm vi đã kiểm. Những lỗi dưới là của harness; log trước giữ nguyên,không đổi thànhPASS:

| Mã | Trước | Sửa | Sau |
| --- | --- | --- | --- |
| QA-T01 | Exactlabel chờselect dù accessiblecombobox có tên đúng;lượt đầu kẹt | Locator theo role,actionTimeout15s vàfile tiến độ |56/56UI đạt |
| QA-T02 | Đợifilename trongmultipart không được trình duyệt cung cấp,dùUI đã xử lý4/4 | SoSHA-256 củaresponse độc lập | Lưu2,lỗi1,trùng1;nộp lại thêm0 |
| QA-T03 | GETtoken ngay sau clicklogout,race trướcPOSTlogout hoàn tất | ĐợiresponsePOSTlogout rồi kiểmtoken | APIxong,token cũ401;không phải bypassxác thực |
| QA-GAP | Thiếu minh chứngUI providerdisconnect/RUNNINGreload vàmetadataquyền | Fault/observer chỉ trongDBthử;unit kiểmguard/privacy | Không đưa vào entrypoint sản phẩm |
| QA-T04 (13/12) | Test ma trận mới đọc BOM như một phần tên cột, gây `KeyError: control` trước assertion trùng mã | Đọc CSV bằng `utf-8-sig`, thống nhất với validator | Test từ chối mã trùng đạt; không thay dữ liệu hoặc đáp án |

Không thay đổi `frontend-react/src`,backend nghiệp vụ,rule/đáp án hoặcDB chính. Chỉ sửa/thêm test,runner quan sát vàtài liệu. Observer không ghiAuthorization/body/query;unit kiểm việc observer không làm thay đổi403 củaendpoint.

## 7. Kiểm thử vàCI

| Nhóm | Kết quả |
| --- | --- |
| Python cuối |1375 đạt,8PostgreSQLskip,0lỗi;XML/log trongwork/qa-pre-defense-final |
| PostgreSQL riêng |8/8,0skip;DBcontainer dùng một lần đã dọn |
| JavaScript |36/36;lint/build đạt |
| Ruff/mypy | Correctness toànrepo;style/mypy phầnprototype theoCI;đạt |
| Edge nghiệp vụ |6spec mới;5spec cóobserver; không cộng thành11nghiệp vụ độc lập |
| Edge56profile |1spec,9,4phút;56source,112evaluation;3review/decisionthử |
| Edge bổ sung | Responsive,Qwen,modeldown,sweep/profile/bulk,RUNNINGreload/retry đều đạt |
| Archive bảo vệ |6/6 trang/hash đạt;không chạy lại thí nghiệm cũ |

Mỗireceipt ghiDBdropped vàmain_table_counts_unchanged=true. HaiZIP thật giữhash;AC06gói9câu/27ý;thư mụcnhận không cóCSV thật. HaiCSV A.8.8cũ làthamkhảo,không thêmnhãnchuyên gia. Luồngnhậnphiếuthử giữ27/27và2/2nhãn thử,đồngýA.8.8thử1/2;không đổi số liệuchuyên gia.

Các lượt ghiHEAD nền4dafa36 vàhashmã lúcchạy. Lượt56chạytrước khi thêm một số modequan sát của runner,giữhashrunnercũ trongreceipt. Mãứngdụng/reader/graphkhông sửa;không gánhashharnessmới làm mãđãchạy của lượt cũ.

[CI của main4dafa36 đã lưu](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48990975827) là kết quả nền, không thay CI của diff QA. Workflow hiện có `on: [push, pull_request]`, không giới hạn tên nhánh; push nhánh QA đủ điều kiện kích hoạt. [Các lượt CI nhánh QA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions?query=branch%3Aqa%2Fpre-defense-final). Khi chốt tài liệu, CI của commit QA chưa chạy; trạng thái thực tế và SHA được bàn giao sau khi push. Không sửa workflow hoặc push main để lấy CI.

## 8. Lệnh tái lập từ gốc

Docker và dependency/dev/Playwright/build theoREADME đã sẵn sàng. Mỗi lệnh chọnoutputmới,không ghiđèminh chứng:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_FULL_CONTROL_UI_TRIAL='1'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --output work/qa56-moi
Remove-Item Env:ISO_FULL_CONTROL_UI_TRIAL
$env:ISO_QA_PROVIDER_FAILURE='connection'
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --real-model qwen2.5:7b --output work/qa-model-down-moi
Remove-Item Env:ISO_QA_PROVIDER_FAILURE
$env:ISO_QA_PERMISSION_SWEEP='1'
$env:ISO_QA_OBSERVE='1'
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --output work/qa-quyen-moi
Remove-Item Env:ISO_QA_PERMISSION_SWEEP
Remove-Item Env:ISO_QA_OBSERVE
$env:ISO_QA_RELOAD_RUNNING='1'
.\.venv\Scripts\python.exe scripts/check_disposable.py retry --output work/qa-retry-moi
Remove-Item Env:ISO_QA_RELOAD_RUNNING
.\.venv\Scripts\python.exe scripts/check_disposable.py postgres --output work/qa-pg-moi
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --real-model qwen2.5:7b --output work/qa-qwen-moi
```

Năm/sáu specvai trò dùngrunnergốc vớiDATABASE_URLlocalđãcấp: `run_isolated_acceptance.py --execute --remediation --governance --clients --employee-workflows --output <mới.json> --artifact-dir <thư-mục-mới>`. Thêm`--extended`đểkiểm transportbatch/candidate nhỏ,không phải benchmarklớn. Runnerchỉtạo/drop `iso_acceptance_*`;không nhậnDBchính làmđíchcleanup. Không đưaDSN/password vàotài liệu/Git.

## 9. Rủi ro còn lại vàbốnAC

| Mục | Phần có bằng chứng | Điều kiện còn thiếu |
| --- | --- | --- |
| AC06 IN_PROGRESS | Actor/provider/phiếu/trace/guard ngữ nghĩa có | Chuyên gia0/27;Codex/model2 không thay |
| AC13 IN_PROGRESS | Benchmark/hành động/GNUFind/model2 có | Chuyên giaA.8.8 0/2 theo cổng nhóm;không tự nới checklist |
| AC03 BLOCKED | Metadata vàcatalog/rubric nghiên cứu | Quyền nội dungISO vàbản rà ánh xạ |
| AC11 BLOCKED | Preflightconfigdisabled/no vmrun;connected/executed=false | VM/snapshot/allowlist/quyền/thao tácduyệt |
| 56control | Đường hồ sơ vàchecks trường | Nguồn đúng phạm vi,thẩm định;nội dungISO chưa kiểm toàn bộ |
| Model/OCR/mapping | Có lỗi vàuncertainty,humanreview/bản lưu | Không coiOCRconfidence hoặcHTTP200 là đúng |
| Hồ sơgốc | Ứng dụngmẫuREWORK riêng,zlibchờxácminh theo bảnđã lưu | Người cóquyền lưu kết luận;hồ sơvận hành |
| CoverageUI | Các nhóm và56đường đã nêu | Không tuyênbố mọi nút×role đã chạy hoặc mọi trình duyệt |


**Kết luận:** bàn giao được nguyên mẫu lab và các bằng chứng nêu trên; chưa coi toàn bộ đề tài hoàn tất. Checklist giữ11/15PASS. Không sửaAC,nhật ký riêng,phiếu thật,quyền chuẩn,biên nhận gốc hoặcSoA chính. Tiếp tục hoãn bấm giờ diễn tập của Toàn.

## 10. Chốt QA và phạm vi bàn giao · 13/12/2026

### Một PARTIAL và ba BLOCKED

| Nhóm | Nguyên nhân và ảnh hưởng | Điều kiện hoàn thành | Có thể đóng bằng code hiện tại? |
| --- | --- | --- | --- |
| F50 — PARTIAL: chất lượng ngữ nghĩa độc lập | Đã có quy tắc, Qwen, kiểm viện dẫn, nhận phiếu và đối chiếu. Chưa có phiếu chuyên gia AC06 hợp lệ (0/27); A.8.8 cũng 0/2. Không suy độ đúng độc lập từ nhãn Codex/model hoặc phiếu thử. | Người có chuyên môn chấm độc lập đúng gói đã khóa; xác nhận điều kiện người chấm; sàng lọc và đối chiếu từng ý. Đánh giá lại điều kiện AC06/AC13, không tự nâng từ đủ số dòng. | Không. Luồng kỹ thuật nhận/đối chiếu đã kiểm; thiếu đầu vào xác nhận độc lập. |
| F51 — BLOCKED: nguồn chuẩn/ánh xạ | Metadata và rubric nghiên cứu không thay toàn văn được phép dùng hoặc xác nhận ngữ nghĩa. Ảnh hưởng tuyên bố ánh xạ chuẩn của AC03. | Có căn cứ quyền sử dụng đúng phiên bản nguồn; bản rà ánh xạ có tác giả/phạm vi và liên kết về từng tiêu chí. | Không thể tạo quyền dùng hoặc chữ ký chuyên gia bằng code. |
| F52 — BLOCKED: VM/AD/GPO | Preflight chưa có đích được cấu hình và vmrun; chưa kết nối/thực thi. Linux/container không thay ca VM của AC11. | VM cô lập, snapshot/phục hồi, allowlist, quyền truy cập và thao tác cụ thể được duyệt; sau đó đo trước–thực hiện–sau trên cùng đích. | Có thể chạy adapter đã có khi được cấp đủ điều kiện; không tự nâng quyền/cài hypervisor. |
| F53 — BLOCKED: SoA đợt chính | Ca lab đã chứng minh truy nguồn–thẩm định–quyết định–xuất. Không có bộ nguồn vận hành và quyết định chính thức để coi đợt chính hoàn tất. | Nguồn đúng tài sản/kỳ/phạm vi; người đánh giá lưu thẩm định có viện dẫn; người phụ trách ISMS lưu quyết định; bản xuất truy được cả hai. | Không thể thay người có thẩm quyền bằng tài khoản thử. |

Không có thay đổi bằng chứng bên ngoài trong lượt chốt; giữ **49 PASS / 1 PARTIAL / 3 BLOCKED** và checklist **11/15 PASS**. F50 là nhóm kiểm định chất lượng, không phải lỗi kỹ thuật đang chặn chạy ứng dụng.

### Chưa kiểm hoặc chưa chứng minh đầy đủ

- Chưa đo mọi tổ hợp 219 vị trí nút × vai trò × payload; không có tử số độ phủ nút để công bố 100%.
- Chưa chạy tất cả 56 control với Qwen thật hoặc mọi loại tài liệu, mọi kết luận và mọi tổ hợp quyền. Phép thử 56 profile dùng selector mock và luật trường; chỉ ba mã có thẩm định/quyết định UI trong lượt đó.
- Chưa kiểm production, tải lớn, mọi trình duyệt, thiết bị vật lý, Windows/AD/GPO được cấp quyền hoặc phục hồi host thực.
- Lỗi provider được chèn là mất kết nối loopback. Không suy đã kiểm mọi dạng timeout/stream lỗi của mọi provider.
- Các luồng OCR/mapping, ReAct lịch sử, cập nhật ứng dụng và SoA Docker được dùng lại đúng artifact; không nói đã chạy lại toàn bộ trong lượt QA này.

### Rà diff, bảo mật và quyết định đóng băng

Trạng thái đầu lượt chốt đúng phần QA của lượt trước, không có tệp cá nhân mới trong danh sách thay đổi. Giữ test locator theo accessible role, đợi response logout trước kiểm token, kiểm SHA độc lập khi nộp lô, cùng test provider/reload/observer: chúng bổ sung bằng chứng tái lập, không sửa đáp án hoặc bỏ assertion.

Chỉ stage theo đường dẫn cụ thể: runner/observer/inventory, các test, biên bản, trạng thái triển khai và sáu ma trận/tóm tắt công khai. Các CSV ở đây là số liệu tổng hợp từ dữ liệu thử; được thêm riêng dù quy tắc chung bỏ qua CSV. Không thay `.gitignore` để mở toàn bộ dữ liệu. Không đưa `work/`, mật khẩu, token, log thô, ảnh hồ sơ riêng, phiếu chi tiết hoặc nhật ký cá nhân vào Git.

Bổ sung `scripts/verify_qa_handover.py` và ba test: kiểm đủ 56 mã duy nhất, hai job khác nhau, trạng thái/nội dung các ma trận, từ chối mã trùng hoặc thiếu CSV. Người nhận clone có thể kiểm tính toàn vẹn ma trận mà không cần `work/`; đây không phải chạy lại thực nghiệm.

Kết quả 1.375 Python, PostgreSQL riêng 8/8, JavaScript 36/36 và các lượt Edge bên trên thuộc diff QA ngày 12/12. Lượt chốt chỉ thêm bộ kiểm toàn vẹn và tài liệu, chạy lại Python/checks chịu ảnh hưởng; kết quả cuối được ghi tại [manifest kiểm thử bàn giao](../../qa-pre-defense-final/validation.json). Các receipt lịch sử không bị ghi lại hash hoặc SHA mới.

**Đề xuất:** đóng băng chức năng để bảo vệ nguyên mẫu. Chỉ nhận sửa lỗi tái hiện được hoặc nhập đầu vào thật theo vai trò. Nhánh QA có thể được xem xét merge khi CI đúng SHA đạt và người duyệt chấp nhận phạm vi này; không coi merge QA là đóng bốn AC, không tự merge main.
