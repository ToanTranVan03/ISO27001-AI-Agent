# HIVEFIVE · ISO27001-AI-Agent

[Nghiệm thu ABC 20/12: 150 nhân viên, 56 đường đánh giá và giới hạn](docs/archive/verification/ABC_NGHIEM_THU_NGHIEP_VU_1220.md). Dữ liệu mô phỏng; không thay checklist hoặc hồ sơ vận hành.
[Bản chốt ABC: phân tích 56/56, viện dẫn SARIF và lời video](docs/ABC_BAN_GIAO_CUOI_1220.md).

**Cập nhật 13/12, 17:46:** [hành động kế nhiệm zlib1g đã CLOSED](docs/ZLIB1G_CLOSED_1213.md), chỉ một gói Debian lab; không đóng toàn A.8.8, không thay nhãn chuyên gia hoặc checklist **11/15 PASS**. [Phần code và đầu vào còn thiếu của AC11](docs/AC11_LO_TRINH_SAU_ZLIB_1213.md).

**AC11 trước VM (14/12):** đã nối PowerShell Direct cho Hyper-V, mặc định tắt. Kiểm giao thức bằng phản hồi thử và kiểm 12 ca bất thường trên Edge qua WindowsPort giả. Chưa thực thi trên Windows guest. [Kết quả và lệnh chạy lại](docs/AC11_KIEM_THU_TRUOC_VM_1213.md) · [Hướng dẫn/biểu mẫu lab](docs/technical/AC11_HUONG_DAN_QUAN_LY_LAB.md). AC11 vẫn BLOCKED.

**Tên đề tài** — Xây dựng hệ thống AI Agent đánh giá tuân thủ an toàn thông tin theo tiêu chuẩn ISO/IEC 27001:2022.

**Nhóm thực hiện** — Nhóm 11.

[Kiểm định nghiệp vụ 13/12](docs/archive/verification/FINAL_BUSINESS_VALIDATION_1213.md) ·
[Ma trận đủ56 control và giới hạn](docs/verification/FINAL_BUSINESS_56_CONTROL_MATRIX_1213.md).
Đã tích hợp fast-forward bản sửa `9aaf6be` vào `main` ngày 13/12/2026; checklist giữ **11/15 PASS**.

## Video demo

**4 phút 54 giây, có thuyết minh.** [Xem trên YouTube](https://youtu.be/jIyFGoDJbEg) · [Bản dự phòng trên Google Drive](https://drive.google.com/file/d/18v1c_B6pmHSr5DdQAtPMwNYQdbphmwf3/view?usp=sharing) · [Kịch bản 5 phút và hồ sơ bảo vệ](docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

Video trình bày cách Agent chọn công cụ, thu thêm bằng chứng và đề nghị khắc phục. Người xem có thể lần từ kết luận về báo cáo, nguồn và biên nhận trước–sau.

[Bắt đầu bảo vệ và mở minh chứng ngoại tuyến](docs/defense/start.html). Sau khi clone, chạy từ gốc repo để mở trang trên Edge; các bản lưu T01/T02, C06, A.8.13 và PDF/Excel không cần API hoặc dữ liệu `work/` cũ:

```powershell
Start-Process msedge.exe (Resolve-Path 'docs/defense/start.html').Path
```

Demo A.8.8 hiện hành: `powershell -NoProfile -File scripts/Start-Defense.ps1 -Create` lần đầu;
không `-Create` để mở lại DB thử cổng8002. [Hướng dẫn 5/10 phút và dự phòng](docs/BAN_GIAO_BAO_VE_1213.md).
Không dùng cổng tạm57631 hoặc chép hồ sơ cũ vào DB vận hành. Các bản ngoại tuyến không tạo quyết định mới.


## Mục tiêu và phạm vi

**Tuần 11:** [ReAct ba nhóm nguồn, A.6.3 và kết quả đối chứng](docs/REACT_MULTITOOL_1223.md).
Bộ mới khớp nhãn thiết kế 20/20 ở cả ba cấu hình; chưa cho thấy ReAct vượt baseline.
Độ phủ 113/113 là tích lũy báo cáo mẫu, không phải tỷ lệ tuân thủ hoặc điểm chuyên gia.

Hệ thống hỗ trợ người đánh giá thu thập bằng chứng, kiểm tra tiêu chí, theo dõi khắc phục và lập bản tuyên bố áp dụng dự thảo (SoA). Phạm vi quản lý gồm **56 control**, chia thành 8 control về con người (A.6), 14 về vật lý (A.7) và 34 về công nghệ (A.8). Các lượt demo kiểm chứng những tiêu chí đại diện trên lab cô lập. [Ma trận 56 control](docs/MA_TRAN_56_CONTROL.md)

**Bổ sung 12/12:** cả 56 mã có bộ luật đối chiếu hồ sơ có cấu trúc, kết quả từng
tiêu chí và truy nguồn trong LangGraph/React. Đây là rubric nghiên cứu bán tự động,
không phải 56 probe thiết bị hoặc xác nhận hoàn thành toàn bộ nội dung ISO.
[Hợp đồng dữ liệu, cách dùng và giới hạn](docs/CONTROL_RECORD_RULES_56.md).

**Nguồn gốc theo đối tượng:**56 adapter đọc/ghép hồ sơ trong phạm vi113 tiêu chí
catalog nghiên cứu, không cần nhập sẵn `facts`/`record_rows`. Đã thử Qwen thật
theo nhóm, tải PDF/Excel và ba chu trình khắc phục trên đợt cô lập.
[Mở bản đồ56 mã, kết quả và đường demo](docs/defense/control-records-56.html).
Qwen chọn công cụ; các nhãn hồ sơ mới do bộ luật và VERIFY kiểm, không phải
đã kiểm định đầy đủ mọi kết luận ISO. Checklist vẫn11/15 PASS.
[Bảng trước–sau đủ 56 mã và các phần còn thiếu](docs/CONTROL_56_DELIVERY_1212.md).
[Mở bản trình bày trên Edge](docs/defense/control-records-56.html).

## Chức năng chính

- **Đối chiếu nguồn gốc theo đối tượng.** [Hồ sơ tám control con người](docs/evidence/PEOPLE_RAW_SOURCE_1212.md), [đào tạo 50 nhân viên](docs/evidence/A63_RAW_SOURCE_ACCEPTANCE_1212.md), [quyền ra vào và khôi phục dữ liệu](docs/evidence/OPERATIONAL_SOURCE_LOOPS_1212.md). Các ca thử giữ rõ phạm vi hồ sơ tổng hợp/lab, không xác nhận chữ ký hoặc hành vi ngoài thực tế.

- **Quản lý hồ sơ theo đợt đánh giá.** Theo dõi doanh nghiệp, tiêu chí và tài sản theo phạm vi từng đợt. Lưu nguồn gốc, phiên bản và SHA-256 của bằng chứng để truy lại khi thẩm định.
- **Thu và đánh giá bằng chứng bằng ReAct.** Trong LangGraph, Agent chọn công cụ đọc được backend cho phép. Với A.8.8, Agent có thể đọc thêm một lần sau VERIFY nếu kết quả vẫn thiếu bằng chứng, còn ngân sách và có công cụ phù hợp. Báo cáo hiển thị công cụ, thời điểm, mã nguồn và căn cứ kết luận.
- **Khắc phục có phê duyệt và đo lại.** Chuyên viên duyệt đầu việc, người thực hiện hoặc công cụ lab làm theo kế hoạch. Người xác minh khác người thực hiện sẽ đối chiếu bằng chứng sau thay đổi. Báo cáo trước–sau truy được về cùng hồ sơ.
- **Thẩm định và xuất SoA.** Người đánh giá ghi kết quả từng tiêu chí. Người phụ trách xác định tính áp dụng và kế hoạch xử lý. Hệ thống xuất bản SoA dự thảo 56 dòng theo trạng thái hồ sơ.

## Kiến trúc

```mermaid
flowchart LR
    UI["React / Vite"] --> API["FastAPI"]
    API --> G["LangGraph"]
    G <--> M["Ollama / Qwen2.5:7b"]
    G <--> E["Bộ thu bằng chứng lab"]
    API --> D[("PostgreSQL")]
```

Mã giao diện ở `frontend-react/`, API ở `backend/`, luồng Agent ở `agent_core/` và bộ thu ở `evidence_collectors/`. Kiểm thử nằm trong `tests/` và `frontend-react/tests/`.

## Kết quả kiểm chứng

[Báo cáo kết quả thực nghiệm · mở trên Edge](docs/defense/experiment-results.html) · [Bản Markdown gốc](docs/EXPERIMENT.md). Báo cáo tổng hợp ba câu hỏi bảo vệ, mẫu số, kết luận và đường tới trace/nguồn/biên nhận; giữ riêng nhãn chuyên gia và kết quả lab.

**Trạng thái bàn giao 11/12:** nguyên mẫu đã chạy demo trên lab, checklist **11/15 PASS**. [Bản rà yêu cầu và các điều kiện còn thiếu](docs/RA_SOAT_GOP_Y_VA_DEMO_1202.md#chốt-khả-năng-bàn-giao--11122026) · [AC01–AC15](docs/ACCEPTANCE.md). Danh mục nghiên cứu 26 mã/20 họ kịch bản trong đặc tả được theo dõi riêng với giao diện quản lý 56 control. Chưa tuyên bố đã kiểm đủ 56 control hoặc hoàn tất kiểm định độc lập.

| Minh chứng | Kết quả |
| --- | --- |
| A.8.8 · Thu bổ sung | Lượt mặc định dùng đủ **3/3 lần đọc trước VERIFY**. Lượt thử có hướng dẫn dừng sớm đọc thêm phiên bản gói Debian sau VERIFY và vẫn kết luận **Chưa đủ bằng chứng**. |
| A.8.8 · Khắc phục | Ứng dụng mẫu được cập nhật từ **1.0.0 lên 1.1.0** trên cùng đích Linux. Agent đề nghị chuyển xác minh. Người xác minh ghi **Cải thiện một phần**, đưa đầu việc về **REWORK** vì còn thiếu lịch sử quét định kỳ và hồ sơ vá hệ điều hành trên VM. |
| A.8.19 · Đối chiếu kỹ thuật | **3/3 tình huống khớp** khi kiểm một gói Debian trên cùng tài sản bằng `dpkg-query` và danh mục đã chốt. |
| A.8.16 · Kiểm tra kết luận | Rubric chặn hai lượt của cùng một ca khi mô hình kết luận trái dữ kiện. |

Bộ lịch sử có **214/216 lượt khớp đáp án thiết kế** trên 108 ca. Chấm độc lập A.8.8 có **0/2 tiêu chí có nhãn hợp lệ**, tỷ lệ khớp chuyên gia để trống. SoA của đợt chính vẫn ở trạng thái dự thảo. [Báo cáo, minh chứng và các đầu vào còn chờ](docs/CHOT_BAO_VE_A88_A819_A816.md)

## Cài từ bản clone mới

**Hoàn thiện sản phẩm 12/12:** [OCR, ánh xạ bảng, UI và bàn giao sạch](docs/archive/reports/BAN_GIAO_SAN_PHAM_1212.md).
Giữ riêng danh mục nghiên cứu26 mã với độ phủ bộ luật hồ sơ56 mã; chưa thay
11/15 PASS bằng số lượng test hoặc số control có nguồn mô phỏng.

Mỗi lần build tạo `frontend-react/dist/source-manifest.json`. Runner demo kiểm
hash source trước khi chạy; nếu source đổi, build lại để tránh mở bundle cũ.
Build giữ asset hash cũ để tab đang mở không mất tệp trên Windows.

**OCR tùy chọn:** ảnh PNG/JPEG và PDF scan đọc cục bộ bằng Tesseract tiếng Việt/Anh.
Sau khi Docker chạy, build `docker build -f docker/ocr.Dockerfile -t
iso-evidence-ocr:1 .`; kiểm bằng `python scripts/check_ocr.py --output work/ocr-moi`.
Trong bước nộp nguồn, mở **Kiểm tra trước** và đối chiếu văn bản với bản gốc;
trang không rõ không tự được dùng để kết luận. Không cần OCR để mở tài liệu có
chữ. [Cách cài, bằng chứng và giới hạn](docs/archive/development/OCR_LOCAL_1212.md).

Chuẩn bị Python 3.11 trở lên, Node.js 24, Microsoft Edge và Docker Desktop ở chế độ Linux containers. Mở Docker Desktop và kiểm tra daemon bằng `docker info --format '{{.OSType}}'`. Kết quả cần là `linux`. Lần đầu cần tải phụ thuộc Python, npm và ảnh `pgvector/pgvector:pg16` nếu máy chưa có. Chạy các lệnh từ thư mục gốc repo trong PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
npm.cmd --prefix frontend-react ci
npm.cmd --prefix frontend-react run build
```

`requirements.txt` dùng các phiên bản trong `requirements.lock` và bổ sung bộ đọc, xuất bằng chứng cùng client Ollama. `requirements-dev.txt` dùng cùng bộ phiên bản để chạy test và CI.

[Báo cáo tuần 10 và giới hạn nghiệm thu](docs/TONG_KIEM_DINH_TUAN_10.html) · [Nhật ký](ke_hoach_nhat_ky_tuan/TUAN_10.md)

### Kiểm tra đa vai trò trên DB dùng một lần

Sau khi build, mở Docker Desktop, dùng Edge và chạy từ gốc repo. Luồng tư vấn có bước dùng Ollama cục bộ nên chuẩn bị model theo cấu hình dự án. Chỉ dùng dữ liệu thử.

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py roles --output "work/roles-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Chế độ `roles` kiểm nguồn và SoA, doanh nghiệp, nhân viên, khắc phục và quản trị qua trình duyệt cùng API. Chế độ `handover` vẫn dùng riêng cho bàn giao tài sản. Đọc `acceptance.json` trong thư mục kết quả để xác nhận đúng lượt và phạm vi.

### Kiểm lại bộ luật hồ sơ 56 control

Sau khi cài phụ thuộc, chạy từ gốc repo với một thư mục đầu ra chưa tồn tại:

```powershell
.\.venv\Scripts\python.exe scripts/check_control_record_matrix.py --output work/kiem-luat-56
Start-Process msedge.exe (Resolve-Path work/kiem-luat-56/index.html).Path
```

Runner khóa đầu vào/đáp án thử trước khi chạy 392 tình huống cho 56 mã; xuất JSON,
CSV và HTML. Đây là kiểm thử kỹ thuật với dữ liệu tổng hợp, không phải điểm chuyên gia.
Để kiểm thêm HTTP → LangGraph → PostgreSQL và React → thẩm định thử → SoA dự thảo,
bật Docker, cài bộ dev/Playwright như phần kiểm thử rồi chạy:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --output work/kiem-luong-56
```

Lệnh này tạo và dọn PostgreSQL riêng, không cần DB, `.env` hoặc biên nhận của máy
trình bày. Kết quả ở `work/kiem-luong-56/browser/`; selector mặc định MOCK_TEST_ONLY.
Thêm `--real-model qwen2.5:7b` khi đã bật Ollama cục bộ và có model. Khi đó Qwen
chọn công cụ đọc; kết luận trường hồ sơ vẫn do luật xác định. Log HTTP model riêng
không biến thành nhãn chuyên gia. Không dùng lệnh này để ghi quyết định đợt chính.

### Demo tổng hợp có thể chạy lại

Có thể dùng Chromium thay Edge bằng cách chạy `npm.cmd --prefix frontend-react exec -- playwright install chromium` một lần và bỏ dòng đặt kênh Edge dưới đây.

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py demo --headed --output work/demo-sach
Get-Content work/demo-sach/browser/clean-demo.json -Raw -Encoding utf8 | ConvertFrom-Json | Select-Object job_id, control_id, conclusion, evidence_ids
```

Runner tạo PostgreSQL tạm trên loopback, tự đăng nhập, nộp một nguồn tổng hợp A.6.1, chạy Agent, kiểm bằng chứng và tải JSON. Cổng thử và tài khoản dùng trong phiên do runner tạo, DB được dọn khi kết thúc. Lượt mặc định gắn nhãn `MOCK_TEST_ONLY`. Dùng một thư mục đầu ra mới cho mỗi lần chạy.

Trên Windows, runner đặt thư mục tạm của tiến trình con, gồm profile Edge, ở `<thư mục đầu ra>/tmp`. Chọn đầu ra trên ổ còn dung lượng để Edge tạo được profile khi ổ chứa thư mục tạm mặc định bị đầy. Linux dùng thư mục tạm hệ thống để đường dẫn Unix socket của Chromium đủ ngắn. Log và báo cáo giữ trong thư mục của từng lượt.

Để chạy mô hình thật, cài và mở Ollama, tải mô hình bằng `ollama pull qwen2.5:7b` rồi kiểm tra bằng `ollama list`. Chạy lệnh demo với `--real-model qwen2.5:7b --output work/demo-qwen` và mở `work/demo-qwen/browser/clean-demo.json`.

### Thử nhận phiếu từ bản clone mới

Sau các bước cài Python ở trên, chạy từ gốc repo:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/check_intake.py --output work/intake-portable
```

Mở `work/intake-portable/index.html`: chọn dòng C06 của AC06 hoặc dòng bất đồng vá OS của A.8.8, mở căn cứ rồi tải lại trang. Lệnh tự tạo phiếu thử, nguồn, rubric, snapshot mô phỏng và bảng JSON/HTML; không cần DB, Docker, Ollama, `.env` hay dữ liệu `work/` cũ. AC06 nhận 27 dòng, nhập lại thêm 0; A.8.8 nhận 2 dòng, cố ý đồng ý 1/2. Tất cả mang nhãn **MOCK_TEST_ONLY**, chuyên gia luôn 0. Đây là thử luồng phần mềm; không thay kết quả Qwen, phiếu Codex hoặc hai ZIP chấm mù đã khóa. Chọn thư mục đầu ra mới cho mỗi lượt. [Phạm vi và nghiệm thu từ bản sạch](docs/NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md).

### Mở ứng dụng để tự thao tác

Sau khi cấu hình DB bên dưới, có thể dùng launcher Windows thay lệnh Uvicorn:

```powershell
powershell -NoProfile -File scripts/Start-Local.ps1 -CheckOnly
powershell -NoProfile -File scripts/Start-Local.ps1
```

Launcher kiểm bundle/source, DB và model cục bộ; cần thì build lại giao diện.
Không tự tạo `.env`, tải model hoặc tắt process đang chiếm cổng. Cổng8000 đã
chạy thì dùng ứng dụng hiện có; chỉ chọn `-Port` khác khi muốn một API riêng.
Ctrl+C dừng API do lệnh này mở. Demo DB dùng một lần dùng lệnh ở mục phía trên.

Sao chép `.env.example` thành `.env` nếu chưa có. Đặt mật khẩu PostgreSQL và mật khẩu quản trị riêng, chỉnh `DATABASE_URL` khớp với `POSTGRES_PORT` và giữ Ollama trên máy cục bộ. Cài mô hình theo `OLLAMA_MODEL` trước khi chạy đánh giá thật. [Cấu hình và cách khởi động](CHAY_LOCAL.md)

```powershell
docker compose -f docker-compose.enterprise-lab.yml up -d --wait postgres
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Mở [ứng dụng](http://127.0.0.1:8000) và dùng tài khoản `INITIAL_ADMIN_*`. Chọn **Tổng quan 56 control → A.6.1 → Bổ sung**, nộp tệp TXT tổng hợp có xuất xứ, rồi chọn **Agent đánh giá hồ sơ đã thu → Mở báo cáo lượt này → Tải báo cáo lượt JSON**. Chỉ khởi động thêm Docker lab A.8 khi làm các phép đo lab đã cấu hình. [API Docs](http://127.0.0.1:8000/docs)

## Kiểm thử

Phần tích hợp chọn lọc từ KhoaTuan9: [cách mở trace, sinh gói 56 control mô phỏng, fixture A.8.8 và preflight VM](docs/TICH_HOP_KHOA_TUAN9.md). Kiểm bản lưu bảo vệ từ gốc bằng `python scripts/verify_defense_archives.py`; không cần Docker/Ollama và không chạy đồng hồ.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend-react run lint
npm.cmd --prefix frontend-react run test:unit
npm.cmd --prefix frontend-react run build
.\.venv\Scripts\python.exe scripts/check_disposable.py postgres --output work/test-postgres
```

Build frontend trước pytest vì bộ kiểm tra có ca mở trang React do FastAPI phục vụ. Lượt pytest mặc định bỏ qua các bài PostgreSQL chuyên biệt khi thiếu DSN. Lệnh `postgres` tạo DB riêng và yêu cầu đúng tám bài đạt, với 0 bỏ qua. [Bảng nghiệm thu AC01–AC15](docs/ACCEPTANCE.md)

[Phỏng vấn AC06 đủ 10 nhóm tình huống: lệnh chạy và báo cáo Qwen](docs/AC06_10_NHOM_TINH_HUONG.md). Bộ nhãn chuyên gia và trạng thái PASS được theo dõi riêng.

## Tài liệu

- [Hướng dẫn sử dụng](HUONG_DAN.md) · [Tư vấn và khắc phục](docs/archive/development/TU_VAN_VA_KHAC_PHUC_ISO.md)
- [Thu hồ sơ, thẩm định và duyệt SoA](docs/archive/development/THU_HO_SO_VA_THAM_DINH_56.md) · [Hồ sơ giao chấm độc lập A.8.8](docs/verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- [Nhật ký các tuần](ke_hoach_nhat_ky_tuan/README.md) · [Nhật ký tuần 8](ke_hoach_nhat_ky_tuan/TUAN_08.md)
