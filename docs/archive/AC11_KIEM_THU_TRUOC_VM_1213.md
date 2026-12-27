# AC11 · bàn giao kỹ thuật trước VM · 13/12/2026

## Cập nhật registry và WindowsPort thử · bản v2

Nền `bf805fa`. Đã bỏ phụ thuộc trực tiếp vào MockTransport trong API. Registry
[ac11_transports.py](../../src/compliance_ai/ac11_transports.py) chọn factory từ cấu
hình phía server, không nhận tên driver/lệnh/VM/profile từ request. Hai đăng ký
thử: `MOCK_TEST_ONLY` giữ tương thích cũ; `WINDOWS_PORT_TEST` bắt buộc có
WindowsTransport thật trong code, có port giả được tiêm và namespace DB cô lập.
Driver không đăng ký, port thiếu/tắt hoặc provenance khai WINRM trong phép thử
đều BLOCKED; không fallback. Không đăng ký concrete port Windows thật ở bản này.

`transport_id` và hash cấu hình được khóa vào hồ sơ cùng binding/script/policy.
Khi cấu hình phía server đổi, backend từ chối thao tác và React khóa nút có lý do.
Hồ sơ cũ vẫn đọc/xuất được khi driver tắt; không sửa hash/lịch sử. `profile_id`
mới được kiểm cùng asset/VM GUID/SID/checkpoint; trường vắng trong bản cũ không
bị thêm vào canonical hash. Trạng thái lỗi có hướng dẫn bước tiếp theo bằng tiếng Việt.

Đường đã kiểm: **React → API → LangGraph → registry → WindowsTransport →
WindowsPort giả → ledger PostgreSQL → đọc lại/xác minh/phục hồi → PDF/Excel/JSON**.
Port giả dùng cùng nguồn MOCK_TEST_ONLY; WhatIf là thao tác thử qua port, không
phải chạy PowerShell trên Windows. Không có lời gọi Qwen mới ở luồng AC11.

| Nhóm kiểm mới | Kết quả và phạm vi |
| --- | --- |
| Chu trình hợp lệ |900→300→900 giây; có WhatIf, đúng một apply, nguồn mới và xác minh theo vai trò thử |
| Thiếu duyệt/hết hạn | Nút bị khóa; request cưỡng bức vẫn409, apply0; hồ sơ giữ trạng thái lịch sử |
| VM GUID/SID/profile/checkpoint sai | BLOCKED trước apply; lưu trace lý do kiểm định danh |
| Thiếu checkpoint/WhatIf sai hash script | BLOCKED, apply0 |
| Timeout | UNKNOWN_OUTCOME; không chạy lại mù |
| Đo lại chưa đạt | REWORK; không suy công cụ thành công thành tuân thủ |
| Phục hồi thất bại | RECOVERY_FAILED, không ghi đã phục hồi |
| Gửi trùng/đồng thời | Một apply, cùng kết quả; UI khóa thao tác lặp |
| Edge/PostgreSQL |12/12 ca lỗi kiểm qua API và UI, reload và so trạng thái DB; ca hợp lệ tải ba định dạng |
| Unit/API/port và xuất |66/66 đạt; gồm tương thích hash bản cũ, driver không đăng ký, cấu hình đổi và xuất lịch sử khi bị chặn |
| Hồi quy |1.971 Python đạt/8 PGskip mặc định; PostgreSQL riêng8/8, JavaScript44/44; lint/build/Ruff/mypy và archive hợp lệ |

Ca hết hạn và các fault do runner chuẩn bị **trong DB dùng một lần**, không có
endpoint cho người dùng truyền fault hay thay hash/timestamp. Đây là fixture
kiểm thử, không phải bằng chứng VM hoặc phê duyệt của người thật. Các report,
ảnh và manifest source của từng lần chạy giữ trong `work/ac11-registry-*/trial`.
[Tóm tắt v2 đã lọc](../a8-results/ac11-registry-1213-summary.json).

Cách chạy từ root vẫn là lệnh `check_disposable.py ac11` bên dưới; runner hiện
đăng ký port thử trong factory có kiểm DB loopback `compliance_ai_test`, với
`ISO_AC11_DISPOSABLE=1`, `ISO_ISOLATED_TEST=1`, transport `WINDOWS_PORT_TEST` và
allowlist `ISO_AC11_TEST_ASSESSMENTS`. Chỉ sửa biến môi trường trên đợt vận hành
không tự tạo port hoặc cho phép Windows thực thi. Không dùng credentials Windows thật.

**Còn thiếu trong source để chạy thật:** concrete WindowsPort liên kết các thao
tác cố định với WinRM/Hyper-V, đọc đúng SID/profile/effective policy, xác minh
checkpoint và phục hồi thực tế; đăng ký nó theo allowlist/capability/phê duyệt
thật. Registry, luồng API/React, gate và reports đã đi xuyên suốt với fake port,
nhưng điều này không chứng minh provider hệ điều hành hoặc hành vi VM thật.
AC11 vẫn BLOCKED, checklist11/15 và bảy công việc tuần9 không đổi.

Các mục1–5 dưới đây giữ kết quả **bàn giao trước registry v2 tại bf805fa**.

**AC11 vẫn BLOCKED; checklist 11/15 PASS.** Đã triển khai và nghiệm thu đường
ứng dụng với transport giả, không kết nối WinRM/Hyper-V hoặc thay đổi Windows.
Đây là bước chuẩn bị cho §11/Phase12/AC11 của [đặc tả](CODEX_BUILD_SPEC.md),
không thay bằng chứng một thay đổi được phép trên VM thật.

## 1. Phần lập trình đã hoàn thành

| Thành phần | Đường mã và phạm vi |
| --- | --- |
| Contract | [ac11.py](../../src/compliance_ai/ac11.py): Pydantic nghiêm ngặt, mode kế hoạch LAB, UUID doanh nghiệp/đợt/tài sản/VM/checkpoint, SID, policy/version, nguồn trước, mục tiêu, hash script/plan, hạn và phục hồi đúng checkpoint |
| Agent/luật | LangGraph `AC11_READ → AC11_RUBRIC_PLAN`: đọc nguồn qua typed port, kiểm độ mới/đích, đề xuất giảm timeout theo baseline nghiên cứu. **Không gọi Qwen** ở luồng này; không gọi kết quả này là lựa chọn công cụ mới của Qwen |
| Gate | Duyệt khác người đề xuất/thực hiện; verifier khác cả người duyệt; hash/expiry/version/đợt/script, nguồn trước không drift, checkpoint và nguồn sau cùng định danh |
| Ledger | [API chính](../../backend/ac11_api.py): bảng bổ sung `ac11_trials`, khóa PostgreSQL theo đợt/kế hoạch; intent được commit trước dispatch, không chạy mù lại sau gián đoạn; hai request thực thi đồng thời trả cùng kết quả và chỉ một EXECUTE |
| Trạng thái | WAITING_APPROVAL/APPROVED/RUNNING/WAITING_VERIFICATION/AWAITING_VERIFICATION/VERIFIED/REWORK/FAILED/UNKNOWN_OUTCOME/BLOCKED/ROLLED_BACK/RECOVERY_FAILED. Trạng thái hành động không ghi đè kết luận control ban đầu |
| Đo lại/phục hồi | New read tách kết quả write, đối chiếu giá trị/identity/revision/time/hash; kiểm lại drift trước phục hồi, không suy thành công từ mã thoát |
| React | [AC11Panel](../../frontend-react/src/AC11Panel.jsx) nằm trong Tổng quan56, cùng khu vực khắc phục; nhìn thấy định danh, baseline, trước/mục tiêu, actor, nguồn/hash, lịch sử, phục hồi và lý do nút disabled |
| Báo cáo | [ac11_export.py](../../backend/ac11_export.py) dùng serializer PDF/XLSX khắc phục hiện có; JSON giữ record đầy đủ, PDF/Excel ghi rõ MOCK_TEST_ONLY, cùng ID/actor/nguồn/trạng thái |
| Cổng Windows | [ac11_windows.py](../../src/compliance_ai/ac11_windows.py): adapter typed tắt mặc định; bắt exact binding/script hash, WhatIf đúng delta và đọc lại chống drift;6/6 test với port giả. Không đăng ký network port trong API |
| Mặc định | GET trả BLOCKED. Không có production mode/Windows write transport; không có shell tùy ý, không có tự fallback LAB sang SIMULATION |

SIMULATION cũ không bị mở rộng thành thực thi LAB. Kế hoạch LAB là **ý định**;
trong bản thử `transport=MOCK_TEST_ONLY`, `actual_lab_execution=false`,
`is_synthetic=true`. Dry-run hiện là kiểm delta typed, không phải chạy PowerShell
WhatIf trên VM. Không đếm các bản ghi thử này vào số ca LAB thật.

Định danh doanh nghiệp thử được server buộc vào namespace đợt riêng, không nhận
company/VM/host/command từ body. Mục tiêu nghiên cứu của runner là300 giây;
đây không phải ngưỡng ISO. Script/catalog chỉ có `set_screen_lock_timeout` và
phương án `restore_exact_checkpoint` qua typed port. Không có transport mạng
được đăng ký trong API này.

## 2. Cách chạy từ gốc repo

Cài Python/dev, package nội bộ và frontend theo [README](../../README.md), bật Docker.
Không cần Ollama, Windows VM hoặc quyền Hyper-V cho phép thử này. Không cài thêm
Python Playwright: dùng `@playwright/test` của frontend đã khóa.

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py ac11 --headed --output "work/ac11-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Runner chỉ tạo PostgreSQL `--rm`/tmpfs, mật khẩu ngẫu nhiên trong môi trường con,
schema mới và bốn tài khoản thử. API/UI là `backend.main:app` và React của repo,
không phải một ứng dụng demo khác. Khi xong, dừng API/container **của lượt thử**;
DB vận hành và hai container ban đầu không bị reset/seed. Không tạo volume bền.
Mỗi output phải mới để giữ log lần lỗi/lần trước. Xem `trial/index.html`,
`report.json/pdf/xlsx`, `verified.png`, `restored.png`, `result.json` và
`source-sha256.json` dưới thư mục output. DB thử được dọn nên link API tạm không
còn hoạt động; dùng bản lưu hoặc chạy lại runner.

**Đường bấm:** đăng nhập từng tài khoản thử → Tổng quan56 →
**AC11 · Kế hoạch khóa màn hình Windows** → chọn người thực hiện → đọc nguồn/đề xuất
→ người duyệt riêng → người thực hiện → đọc lại → verifier riêng → người đã duyệt
yêu cầu phục hồi → tải báo cáo. Runner thực hiện đúng đường này, riêng ca đồng
thời dùng hai HTTP request thật tới cùng endpoint thực thi. Tài khoản và token
không được in hoặc đưa vào artifact công khai.

Trên ứng dụng vận hành mặc định tại8001, chỉ mở panel để thấy **BLOCKED** và các
điều kiện thiếu. Không bật cờ mock trên đợt chính để tạo hồ sơ thử trong dữ liệu thật.

## 3. Kết quả thực chạy và giới hạn

Nền `e34ab57`, contract `a58c6eb`; nhóm tích hợp được nghiệm thu trên diff có
manifest hash **kể cả tệp chưa tracked**, sau đó đóng tại `dd1ef4d`.
[Tóm tắt đã lọc](../a8-results/ac11-mock-1213-summary.json).

| Phép thử | Kết quả thực tế |
| --- | --- |
| Edge/API/PostgreSQL mock |900s →300s →900s; VERIFIED thử rồi ROLLED_BACK; JSON khớp DB, PDF/Excel mở lại đúng ID và trạng thái |
| Đồng thời/lặp | Hai request cùng hash/version trả cùng record, chỉ một sự kiện EXECUTE; không tăng số lần apply khi gửi lại |
| Quyền API |4 route bảo vệ trả401 khi không đăng nhập; sai đợt403; người thực hiện chỉ mở hồ sơ được giao |
| Unit/API AC11 |33/33; cùng port6/6 và bộ xuất hiện có thành49/49. Kiểm nguồn sai asset/checkpoint/userbinding/hash, stale, missing, drift, self-approval, expiry, raw command, timeout, unknown, false success, sai mục tiêu, recovery failure/unknown |
| Python mặc định |1.954 đạt,8 PostgreSQL skip ở bản cuối sau sửa snapshot nguồn xác minh; không có benchmark AI mới |
| PostgreSQL cũ |8/8 trên DB riêng, không skip |
| JavaScript |43/43; lint/build đạt |
| Nghiệp vụ cũ |392/392 luật hồ sơ,448/448 ràng buộc,8/8 script độc lập trong Downloads |
| Chất lượng/bàn giao |Ruff correctness/style và mypy đạt theo lệnh CI; validator QA53nhóm/56control/125route lịch sử và sáu archive hợp lệ |
| Bảo toàn dữ liệu |Hai hồ sơ zlib1g so với bản chụp trước triển khai khớp version/document; không thay CLOSED, nguồn, hash, nhận xét hoặc SoA |

Một lần runner đầu dừng vì không có package Python Playwright; đã sửa runner
để dùng Node Playwright sẵn trong lockfile. Giữ log lỗi đầu trong work, không
coi đó là lỗi VM. Các lần chạy mới tương ứng thay đổi source/format/auth checks,
không chạy benchmark AI để chọn kết quả tốt.

Khi xem PDF sau phục hồi, phát hiện phần xuất ban đầu lấy cả nguồn phục hồi
tạo sau thời điểm xác minh. Đã sửa phép chiếu báo cáo để chỉ lấy nguồn đến ID
được verifier viện dẫn; regression mới kiểm đúng hai nguồn trước/sau, loại nguồn
phục hồi khỏi snapshot xác minh. Edge xuất lại PDF/Excel/JSON đạt; không sửa JSON
nguồn/hồ sơ cũ để làm khớp. Bản lưu lượt trước vẫn giữ riêng trong work.

[CI contract đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49103651714) ·
[CI tích hợp có bước AC11 đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49104270360).

CI thêm bước `check_disposable.py ac11` vào job integration, giữ toàn bộ test cũ.
[Workflow](../../.github/workflows/ci.yml). Các số QA lịch sử không được sửa thành
đã kiểm mọi nút/vai trò mới; bốn route AC11 và các bước mới có bằng chứng riêng.

## 4. Chưa nghiệm thu và điều kiện cần VM

1. **Chưa có concrete WinRM/Hyper-V port thực tế được nghiệm thu** cho contract mới.
   Đã có WindowsTransport typed, tắt mặc định và kiểm bằng fake port; cần nối adapter WinRM/Hyper-V hiện có với fixed catalog/hash, exact VM/GUID,
   user/SID/profile, checkpoint và approval, không cho LLM tạo lệnh.
2. Cần actual WhatIf/read/apply/new-read trên cùng VM/user và kiểm hiệu lực trong
   phiên thử; đọc registry riêng lẻ không chứng minh toàn bộ khóa màn hình/GPO.
3. Cần handler phục hồi exact checkpoint được chủ lab duyệt và bằng chứng mới
   sau phục hồi; mock restore không chứng minh Hyper-V restore thực tế.
4. Cần VM được cấp quyền, license, mạng cô lập, recovery account, snapshot và
   phiếu duyệt. Tài liệu [vận hành và biểu mẫu](AC11_HUONG_DAN_QUAN_LY_LAB.md).

Code hiện có thể tiếp tục hoàn thiện adapter/contract tests bằng mock, nhưng
không được đánh dấu VM PASS trước khi các bước thật được vận hành và kiểm.
Không có migration hoặc thao tác nào biến hồ sơ MOCK thành nguồn WINRM thật.

## 5. Công việc tuần9 còn mở

Vẫn7 mục: AC03, AC11, chuyên gia AC06, chuyên gia A.8.8/AC13, A.8.8 REWORK,
SoA đợt chính và diễn tập đang hoãn. Zlib1g đã chốt riêng. Nhãn chuyên gia vẫn
0/27 và0/2; không dùng tài khoản/nhãn thử hoặc model/Codex để bù. Không thay đổi
AC03/AC06/AC13, không tự đóng REWORK hoặc ghi quyết định SoA.
