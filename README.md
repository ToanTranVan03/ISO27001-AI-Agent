# HIVEFIVE · AI AGENT ĐÁNH GIÁ TUÂN THỦ ISO/IEC 27001:2022

**Đề tài:** Xây dựng hệ thống AI Agent đánh giá tuân thủ an toàn thông tin theo tiêu chuẩn ISO/IEC 27001:2022.

## Video demo

[Xem video demo có thuyết minh trên YouTube](https://youtu.be/jIyFGoDJbEg) · [Bản dự phòng trên Google Drive](https://drive.google.com/file/d/18v1c_B6pmHSr5DdQAtPMwNYQdbphmwf3/view?usp=sharing)

[Kịch bản 5 phút và hồ sơ bảo vệ](docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

## Phạm vi

Đồ án quản lý **56 control: 8 A.6 con người, 14 A.7 vật lý/phần cứng và 34 A.8 kỹ thuật/phần mềm**. Nhóm **18 A.8** được ưu tiên thực nghiệm sâu theo góp ý giảng viên, không thay thế 38 control còn lại.

Hiện 27 control có kiểm tra lab đại diện; 29 có connector hồ sơ và quy trình thẩm định nhưng chưa có probe chuyên biệt. Live A.8 v2 có 18 probe đại diện: 5 quan sát tài nguyên, 13 phép thử chủ động trên thành phần ứng dụng lab. Các tiêu chí có giới hạn riêng; không coi đã tự động hóa hoặc đáp ứng đầy đủ 56 control. Xem [phạm vi live v2](docs/LIVE_A8_V2.md).

## Chức năng hiện hành

- [Tư vấn và khắc phục](docs/TU_VAN_VA_KHAC_PHUC_ISO.md): bối cảnh ISMS có phiên bản, phát hiện gắn baseline, đề xuất Qwen/thủ công chờ duyệt, giao việc theo vai trò, bằng chứng sau thực hiện, xác minh tách người thực hiện và báo cáo trước–sau. Công việc hoàn tất không tự đổi kết luận control hoặc duyệt SoA; nguồn/phiên bản thay đổi cần rà lại.
- Quản lý phạm vi, tiêu chí, nhân viên, tài khoản, thiết bị và hồ sơ theo đợt đánh giá.
- Thu tài liệu/cấu hình/log, kiểm tra nguồn/hash/phiên bản và chống nhập trùng; chế độ chỉ đánh giá hồ sơ đã thu không dùng preset thay thế.
- Tải nguồn cho 56 control ngay trên web, khai xuất xứ/thời điểm, lưu và tải lại bản gốc có kiểm tra hash; hàng đợi tiếp tục đánh giá nguồn đã nộp cho control chưa có collector riêng. Xem [hướng dẫn thu nguồn web](docs/THU_NGUON_WEB_56.md).
- Agent đánh giá bằng chứng qua LangGraph/Ollama; kiểm tra viện dẫn và kết luận, lưu lỗi, không fallback ngầm.
- Thực nghiệm 18 A.8: 108 ca raw thuộc 6 profile; tách LLM, baseline luật và nguồn nhãn.
- Thu 18 probe live từ container cô lập, có phép thử TCP/TLS, xác thực, crypto, scanner mẫu và rollback; replay raw v2 là nguồn riêng. Rubric mới không thay kết quả/nhãn của các lượt cũ.
- Admin điều phối tạo lượt; assessor chấm mù bằng tài khoản khác. Nhãn được khóa và gắn hash; không xuất answer key đầy đủ cho người chấm.
- Theo dõi công việc dùng chung, thẩm định có danh tính và sinh SoA dự thảo đủ 56 dòng, với bước người phụ trách quyết định tính áp dụng và phê duyệt.
- [Đánh giá nguồn theo lô trên server](docs/DANH_GIA_THEO_LO_TREN_SERVER.md): tiếp tục khi đóng trang, lưu tiến độ PostgreSQL, chặn lô trùng và ghi lý do lỗi/bỏ qua; restart API đánh dấu gián đoạn, không tự chạy lại.
- Thẩm định từng tiêu chí cho 56 control; chốt nguồn trước chạy A.8, sửa phản hồi tối đa một lần và giữ lỗi đầu; tách độ đúng lần đầu/sau sửa và bất đồng từng người chấm.
- Nhập nguồn live vào hồ sơ 56 mà không sao chép kết luận; giữ nguồn lab riêng. Có danh sách thiếu hồ sơ theo vai trò và khai báo hỗ trợ khi chấm để tách nhãn có AI hỗ trợ khỏi đối chiếu độc lập.

Văn phòng, bình luận điều khiển nhân vật, mission/SOC demo, giao diện HTML cũ và các khảo sát tổng hợp không còn nằm trong mã hiện hành. Các đường trang cũ chuyển về ứng dụng React; API demo đã gỡ. Lịch sử phát triển còn trong Git và nhật ký tuần.

## Kiến trúc

```mermaid
flowchart LR
    E[Hồ sơ và cấu hình/log lab] --> C[Collector + nguồn + SHA256]
    C --> A[Agent đánh giá bằng chứng]
    A --> R[Kết luận + viện dẫn + lỗi]
    R --> H[Người đánh giá thẩm định]
    H --> S[SoA dự thảo và phê duyệt]
    R --> B[Bảng đối chiếu từng control]
    T[Nhãn thiết kế tách khỏi Agent] --> B
    U[Nhãn người chấm độc lập] --> B
```

Stack: React/Vite, FastAPI/Pydantic, LangGraph, Ollama Qwen2.5:7b và PostgreSQL. Lượt A.8/settings lưu local trong `data/a8-study`; hiện yêu cầu **một tiến trình Uvicorn**. Chưa có worker/hàng đợi phân tán.

## Cấu trúc thư mục

```text
AI_Agent_ISO27001/
├── agent_core/
│   ├── graph_builder.py       # Đánh giá hồ sơ qua LangGraph
│   ├── a8_assessment.py       # Kết luận từ bằng chứng, guard và SoA A.8
│   ├── a8_benchmark.py        # Đo theo control, tách nguồn nhãn/engine
│   ├── people_assessment.py   # Kiểm tra A.6 đại diện trên hồ sơ lab
│   └── business_events.py     # Thay đổi hồ sơ nghiệp vụ lab
├── backend/
│   ├── main.py               # API chính, healthcheck và giao diện React đã build
│   ├── team_api.py           # Đăng nhập, khách hàng, đợt đánh giá, bằng chứng
│   ├── remediation.py        # Engine vòng đời khắc phục, phân quyền và dashboard
│   ├── remediation_api.py    # API phát hiện, AI tư vấn, giao việc và xác minh
│   ├── governance_api.py     # Sổ rủi ro 5x5 và sổ yêu cầu có nguồn
│   ├── a8_api.py             # Lượt A.8, chấm mù và phê duyệt
│   ├── scope56.py            # Phạm vi và SoA tổng thể 56 control
│   └── company_storage.py    # Kho nhân viên/tài khoản/thiết bị theo đợt
├── evidence_collectors/      # Parser tài liệu, kiểm tra nguồn, connector 56, raw/live A.8
├── frontend-react/src/       # App, Scope56, RemediationWorkspace, ConsultingDashboard, ClientManagement, A8, CompanyInventory, ComplianceDossier
├── lab_company/              # Seed danh bạ/tài sản lab dùng chung
├── lab_a8/                   # Rubric, bộ ca raw, script container và nhãn thiết kế
├── docs/                     # Ma trận, quy trình, báo cáo nghiệm thu và bằng chứng thực nghiệm
├── tests/                    # Kiểm thử chức năng, RBAC, báo cáo và tích hợp hiện hành
├── ke_hoach_nhat_ky_tuan/     # Nhật ký tuần 1–7
├── run_agent_cli.py          # CLI đánh giá A.8 hiện hành
└── CHAY_LOCAL.md             # Hướng dẫn khởi động local
```

## Khởi động

Chuẩn bị `.env`, dependency Python/frontend, Docker Desktop và Ollama theo [CHAY_LOCAL.md](CHAY_LOCAL.md). Tài khoản khởi tạo lấy từ `INITIAL_ADMIN_*`; không đưa mật khẩu/token vào Git.

```powershell
docker compose -f docker-compose.enterprise-lab.yml up -d postgres
docker compose -f docker-compose.a8.yml up -d
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Terminal khác:

```powershell
cd frontend-react
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

- Ứng dụng phát triển: http://127.0.0.1:5173
- Bản build phục vụ bởi FastAPI: http://127.0.0.1:8000
- API: http://127.0.0.1:8000/docs

## Kiểm thử và đo

```powershell
.venv\Scripts\python.exe -m pytest tests -q
node --test tests/*.test.mjs
npm run build --prefix frontend-react
npm run lint --prefix frontend-react
.venv\Scripts\python.exe run_agent_cli.py --help
.venv\Scripts\python.exe run_agent_cli.py --mode rules --transport files --output work/a8-rules-new.json
```

Xuất lượt mới vào `work/` để không ghi đè số đo đã chốt trong `docs/a8-results/`.

Raw v2 trước đây: LLM khớp **206/216 lượt với đáp án nhóm (95,37%)**, gồm lỗi trong mẫu số; không phải độ đúng so với chuyên gia. Bộ hồi quy v3 là ca đã biết, không thay thế kiểm định độc lập. Live chưa có nhãn độc lập; lỗi suy luận A.8.3 được giữ và guard chặn. Xem [kết quả raw v2](docs/a8-results/KET_QUA_RAW_V2.md) và [hiện trạng nghiệm thu](docs/HOAN_THIEN_THEO_GOP_Y_GIANG_VIEN.md).

## Tài liệu sử dụng

- [Hướng dẫn thao tác](HUONG_DAN.md).
- [Ma trận 56 control](docs/MA_TRAN_56_CONTROL.md), [checklist nguồn](docs/CHECKLIST_HO_SO_56.md).
- [Thu hồ sơ, thẩm định và duyệt SoA 56](docs/THU_HO_SO_VA_THAM_DINH_56.md).
- [Bàn giao tuần 5, phân công chấm và các điều kiện còn chờ](docs/NGHIEM_THU_TUAN_05.md).
- [Nguồn live nối hồ sơ 56 và phân loại nhãn](docs/HOAN_THIEN_HO_SO_56.md).
- [Quy trình thực nghiệm A.8](docs/QUY_TRINH_NGHIEM_THU_A8.md).
- [Doanh nghiệp dùng chung](docs/DOANH_NGHIEP_DUNG_CHUNG.md).
- [Dọn mã cũ và phạm vi giữ lại](docs/DON_GON_PROJECT.md).

Hệ thống hỗ trợ thử nghiệm trong lab, chưa chứng nhận ISO. Cần hồ sơ phù hợp, người thật xác nhận rubric, chấm độc lập, quyết định tính áp dụng và duyệt SoA. Nguồn nộp/hash không tự chứng minh nội dung được xác thực; hai tiêu chí đại diện không bao phủ toàn bộ một control.

### Kiểm tra nghiệm thu API bằng ba tài khoản

`run_acceptance_checks.py` kiểm tra đăng nhập, đọc các khu vực và quyền bị chặn; không tạo lượt model, nộp nhãn hay phê duyệt. Admin lấy từ `.env`; cung cấp mật khẩu thành viên qua biến môi trường `ACCEPTANCE_KHOA_PASSWORD` và `ACCEPTANCE_TU_PASSWORD`, không ghi vào Git. Thiếu tài khoản hoặc một bước lỗi thì báo cáo không đạt. Không ghi đè báo cáo cũ.

```powershell
.venv\Scripts\python.exe run_acceptance_checks.py --output work/api-acceptance-new.json
```

Báo cáo là kiểm tra API, không thay nghiệm thu toàn giao diện hoặc đánh giá chuyên môn. Mốc 20/11/2026: [39 bước API bằng ba tài khoản](docs/a8-results/api-acceptance-2026-11-20.json) đạt; `gui_tested=false`.

Nâng cấp tư vấn/khắc phục: [đối chiếu chức năng và giới hạn](docs/DOI_CHIEU_PROMPT_NANG_CAP_2026_11_22.md), gồm sổ rủi ro/yêu cầu có nguồn, giao việc phối hợp, thông báo nội bộ và báo cáo PDF/XLSX trước–sau.

Theo `s.txt`: [quản lý khách hàng/đợt riêng, dashboard vai trò, tư vấn AI và hướng dẫn sử dụng](docs/HOAN_THIEN_THEO_S_TXT_2026_11_22.md). Doanh nghiệp mới bắt đầu rỗng và chỉ đánh giá nguồn nộp; không tự nạp dữ liệu lab.

Nghiệm thu toàn diện cuối cùng: [nghiệm thu theo mục tiêu đề tài](docs/THESIS_FINAL_VALIDATION.md), [báo cáo nghiệm thu kỹ thuật & nghiệp vụ](docs/FINAL_ACCEPTANCE_2026.md) và [kiểm tra tính liên kết & đồng bộ toàn hệ thống](docs/INTEGRATION_AUDIT_2026.md).

### Bộ hồ sơ bảo vệ & nghiệm thu đề tài (`docs/defense/` & `docs/thesis-validation/`)

- [Báo cáo nghiệm thu cuối cùng theo mục tiêu đề tài](docs/THESIS_FINAL_VALIDATION.md)
- [Đánh giá chất lượng kết luận & 10 tình huống AI độc lập](docs/thesis-validation/AI_EVALUATION.md)
- [Kịch bản kiểm thử nghiệm thu theo đề tài](docs/thesis-validation/TEST_CASES.md)
- [Checklist kiểm tra nhanh trước khi demo](docs/thesis-validation/DEMO_CHECKLIST.md)
- [Báo cáo kiến trúc & cơ chế hoạt động hệ thống](docs/defense/ARCHITECTURE_PRESENTATION.md)
- [Bộ test case nghiệm thu kỹ thuật & nghiệp vụ](docs/defense/ACCEPTANCE_TEST_CASES.md)
- [Kịch bản demo 15 phút & bộ dữ liệu demo mẫu](docs/defense/DEMO_SCRIPT_15_MIN.md)
- [Đề cương báo cáo đồ án 6 chương](docs/defense/REPORT_OUTLINE.md)
- [Đề cương 18 slide thuyết trình bảo vệ](docs/defense/SLIDE_OUTLINE.md)
- [Bộ 28 câu hỏi phản biện & câu trả lời mẫu](docs/defense/DEFENSE_QA.md)

Nâng cấp nhiều doanh nghiệp/nhiều kỳ: [kiến trúc, kết quả kiểm thử và giới hạn](docs/THESIS_ENTERPRISE_AI_AGENT_UPGRADE.md), [sinh/nhập dữ liệu mô phỏng](docs/SYNTHETIC_DATA_GUIDE.md). Không cần train lại khi thêm doanh nghiệp; dữ liệu mô phỏng không thay nguồn và nhãn chuyên gia.

- [Luồng nhân viên: đào tạo, NDA, MFA và bàn giao](docs/TICH_HOP_LUONG_NHAN_VIEN_TU_TUAN7.md).
