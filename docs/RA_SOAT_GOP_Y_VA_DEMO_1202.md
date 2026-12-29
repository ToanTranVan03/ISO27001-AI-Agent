# Rà soát góp ý giảng viên và kịch bản demo · 02/12/2026

## Cập nhật zlib1g riêng một gói · 13/12, 17:46

[Kế nhiệm đã CLOSED](ZLIB1G_CLOSED_1213.md), truy được tài khoản phê duyệt/thực hiện/verifier, hai nguồn và sáu tham chiếu; reload và PDF/Excel/JSON khớp DB. Đây là minh chứng xử lý có phân vai và đo lại, không gỡ thiếu lịch sử quét/VM của toàn A.8.8 hoặc phiếu chuyên gia. Checklist vẫn11/15; [AC11 còn cả phần code và điều kiện VM](AC11_LO_TRINH_SAU_ZLIB_1213.md). Giữ nguyên các bản chép, góp ý và snapshot cũ dưới đây.

**Rà nguồn và bàn giao lần cuối ngày 11/12:** [Nhận định kỹ thuật Codex, hai phiếu, trạng thái hồ sơ và từng mục AC](RA_SOAT_KY_THUAT_CODEX_1211.md). Đã sửa lệnh nhận phiếu lệ thuộc `work/` bằng runner trong Git; bản sao sạch/Python mới/Edge đã chạy. Codex chấm 27/27 và 2/2; phiếu thử A.8.8 đồng ý 1/2; chuyên gia 0/27 và 0/2. Checklist 11/15, zlib1g Chờ xác minh, SoA dự thảo theo API. Không gửi tài liệu, không diễn tập hay ghi thời lượng Toàn trong lượt này.

## Chốt khả năng bàn giao · 11/12/2026

**Kết luận:** có thể demo và bàn giao nguyên mẫu trên dữ liệu tổng hợp/lab, kèm báo cáo và giới hạn; chưa đủ căn cứ ghi hoàn tất toàn bộ đề tài hay nghiệm thu hệ thống vận hành. Checklist vẫn **11/15 PASS (73,3%)**, AC06/AC13 một phần, AC03/AC11 bị chặn. Chấm AC06 **0/27**, A.8.8 **0/2**; không gộp hai bộ nhãn hoặc lấy điểm lab thay chuyên gia.

Nền rà `b62b7416972fa86abcb88cb41d160a7d16fcafd1`, [CI đúng SHA đạt Ubuntu/Windows/integration](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48455572466). Trước sửa, bộ Python chạy mới đạt **742**, 8 PostgreSQL bỏ qua. Sau bổ sung khôi phục hồ sơ đào tạo: **749 Python đạt, 8 bỏ qua**; DB thử riêng **8/8 đạt**, 9,78 giây; nhóm khôi phục/tiếp nhận/ngữ nghĩa **25/25**. JavaScript 20/20, lint/build dùng lại ở bản `01b90b7` vì giao diện không đổi. Không chạy benchmark hoặc Qwen mới. Biên bản trên máy: `work/readiness-1211/final-pytest.xml`, `postgres/pytest.xml`, `training-edge.json`, `input-audit.json`; PDF/Excel tải mới ở `work/main-a88-1203/readiness-1211/`, mỗi tệp khớp **7/7** trường truy vết/quyết định được kiểm.

### Yêu cầu và đường kiểm chứng

| Căn cứ yêu cầu | Đã quan sát / mở bằng chứng | Giới hạn còn lại |
| --- | --- | --- |
| Nhóm 11: ReAct trong LangGraph chính, đọc thêm khi thiếu | [Hai trace](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút), React → FastAPI → graph → chọn công cụ → quan sát → VERIFY. Mặc định hết 3/3 lượt trước VERIFY; lượt có hướng dẫn dừng sớm còn ngân sách, thu thêm một lần sau VERIFY. Báo cáo hiển thị tên công cụ, nguồn, kết quả và lý do dừng. | Chỉ ca dừng sớm đã quan sát được nhánh sau VERIFY; không nói mọi lượt đều quay lại. |
| Thoại 045 01:46–03:59; ví dụ PCCC 04:23–06:23: phát hiện rồi khắc phục và đo lại | Edge cổng 57631 mở lại cùng lượt `17260523…`, phát hiện `fc582718…`, đầu việc `08fff1c9…`. Biên nhận 1.0.0 → 1.1.0 cùng Linux, Agent REQUEST_REVIEW, người khác xác minh Cải thiện một phần / REWORK. [Hồ sơ](CHOT_BAO_VE_A88_A819_A816.md) | Thiếu lịch sử quét đúng phạm vi và hồ sơ vá OS trên VM; phiên bản ứng dụng mẫu không chứng minh hai tiêu chí này. Zlib1g là đầu việc riêng, vẫn chờ Tú. |
| Bản chép 28/11 02:19–03:01: biết Agent sai, ai kiểm định | [A.8.19](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md): 8/8 hồi quy; bộ mới Qwen 7/10, VERIFY mới 10/10. [A.8.16](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md): hai lượt cùng một ca bị chặn. [M4](DOI_CHIEU_M4_TRUOC_SAU_91216.md): hồi quy 100→120/120; bộ mới 27→35/36. | Đây là đáp án thiết kế và đối chiếu kỹ thuật, chưa thay nhãn chuyên gia. 214/216 thuộc bộ lịch sử trên 108 ca, không cộng vào mẫu số mới. |
| Đặc tả AC06/AC07: con người, hỏi thêm, bài học/retest và tài sản | [AC06](NGHIEM_THU_DAO_TAO_A63_A68.md): cùng hồ sơ, 6/6 + 3/3 + 3/3 theo nhãn thiết kế; từ khóa gợi ý và Qwen nhận xét tách biệt, trích sai giữ HUMAN_REVIEW. [Laptop](NGHIEM_THU_BAN_GIAO_A65.md): đúng người/thiết bị, tách ghi nhận khỏi xác minh; nguồn, PDF/Excel. | Đều là actor/dữ liệu mô phỏng. Chưa có nhãn ngữ nghĩa chuyên gia cho AC06; không tự xác nhận học/nhận laptop thay nhân viên thật. |
| Đặc tả/luồng hồ sơ: nguồn → thẩm định → quyết định → SoA | [A.8.13](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md), [A.8.15](archive/verification/NGHIEM_THU_NHAT_KY_A815_1201.md), [A.8.19](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md) đã chạy qua SoA lab và truy lại nguồn. | Đợt chính giữ 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu nguồn, 0 thẩm định hiện hành, 0 quyết định áp dụng; 56 manifest tiếp nhận trống. Chưa có bộ sao lưu–khôi phục vận hành mới cho A.8.13. |
| Bàn giao tái lập, giao diện rõ vai trò và báo cáo | [README](../README.md#cài-từ-bản-clone-mới), CI, [khôi phục lượt gián đoạn](IMPLEMENTATION_STATUS.md#tuần-9--08122026), actor/laptop/JSON/PDF/Excel đã có. Lượt này thêm `--resume-training` để mở lại hồ sơ đã giữ sau dừng dịch vụ; không tạo DB, seed, sửa phản hồi hay gọi Qwen. | Phải cài phụ thuộc và bật Docker; model thật cần Ollama. Tệp `work/`, DPAPI và dữ liệu cá nhân không đi theo clone. |
| Nhóm 11: demo trong 5 phút | Video dự phòng có thuyết minh 294,36 giây và kịch bản đã lưu. | Hoãn diễn tập/đồng hồ/thời lượng Toàn theo yêu cầu. Tên thiết bị, OS, model đối chứng cụ thể vẫn chờ thầy xác nhận. |

Nguồn rà lần này là `CODEX_BUILD_SPEC.md` v1.0, AGENTS, các bảng nghiệm thu và nhật ký hiện có; không tìm thấy tệp đề cương riêng trong danh sách tệp dự án đã kiểm. Đã đọc lại bản chép `work/giang-vien-045.txt` và `work/chieu281126-doi-chieu-chot-0142986.txt`; không khẳng định nghe lại bản âm thanh gốc trong lượt này. Tin nhắn Nhóm 11 dùng nội dung đã lưu trong cuộc trao đổi và bảng nguồn phía dưới. PCCC là ví dụ giải thích; việc chọn A.8.8/A.8.19/A.8.16 là cách triển khai, không phải yêu cầu nguyên văn phải dùng đúng ba ca. Đặc tả nghiên cứu có 26 mã/20 họ kịch bản; giao diện quản lý 56 control là phạm vi hồ sơ bổ sung, không đồng nghĩa đã kiểm chứng đủ 56.

AC03 vẫn chưa có nguồn ISO kèm quyền và bản rà ánh xạ chuyên gia. AC11 chỉ có cấu hình mẫu đang tắt, kiểm trả BLOCKED, chưa kết nối/thực thi; thiếu VM, snapshot, allowlist và phê duyệt. Giữ điều kiện PASS hiện hành; không nâng trạng thái chỉ vì sửa cách mở lại hồ sơ. Không có đầu vào mới để tính mức đồng ý chuyên gia hoặc đóng REWORK/SoA.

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

Nền `main` tại `00df53bf9a7d1a4cc96cd85b09d9e680458b9190`. Các thay đổi của lượt này là tài liệu ghi kết quả tái kiểm. Nhật ký riêng và các minh chứng gốc giữ trên máy. Các lệnh chạy từ gốc repository bằng `.venv/Scripts/python.exe`, Python 3.12.1. README đã có đủ bước cài lockfile và package nội bộ, nên phục hồi môi trường bằng các bước hiện có.

### Kết quả vừa chạy

| Phép kiểm | Kết quả mới | Lệnh hoặc minh chứng trên máy kiểm thử |
| --- | --- | --- |
| Phụ thuộc | Cài theo lock thành công, SQLAlchemy 2.1.9, PyJWT 2.15.1 và `compliance_ai` import được. `pip check` đạt. | `python -m pip install -r requirements.txt`, `python -m pip install --no-deps -e .`; log `work/restore-env-1209-install.log` và `work/restore-env-1209-editable.log`. |
| Python mặc định | **720 đạt, 8 bỏ qua, 0 lỗi**, 18,35 giây. Đây là lần chạy mới, cùng số đạt với mốc đã lưu. | `python -X utf8 -m pytest -q --junitxml=work/1209-python.xml`; log `work/1209-python.log`. |
| PostgreSQL | **8/8 đạt**, 0 bỏ qua, 0 lỗi, 10,46 giây. DB thử riêng được dọn. | `python scripts/check_disposable.py postgres --output work/1209-postgres`; `run.log` và `pytest.xml` trong thư mục đó. |
| Frontend | **16/16 JavaScript**, lint và build đạt. Build còn cảnh báo kích thước chunk trên 500 kB. | `npm.cmd --prefix frontend-react run lint`, `run test:unit`, `run build`. |
| Edge từ đầu | Đăng nhập → nộp nguồn tổng hợp A.6.1 → chạy đánh giá → đọc bản gốc → tải và đọc JSON. API thật, model `MOCK_TEST_ONLY`, DB đã dọn. | `python scripts/check_disposable.py demo --headed --output work/1209-edge-demo` với `ISO_PLAYWRIGHT_CHANNEL=msedge`. Báo cáo `work/1209-edge-demo/browser/clean-demo.json`, mã lượt `ffb7e16f-c2bb-46d1-a0a4-371320d449fa`. |
| Hồ sơ A.8.8 đã lưu | Edge mở đúng ReAct → phát hiện → phê duyệt → biên nhận 1.0.0 → 1.1.0 cùng đích Linux → `REQUEST_REVIEW` → **Cải thiện một phần / REWORK**. Giữ thông báo lượt cũ chưa lưu bản chụp nguồn. | `work/1209-a88-edge-check.json`. PDF/Excel tải mới ở `work/main-a88-1203/final-files-1209/`. Kiểm đọc hai tệp đạt 10/10 trường trong mỗi tệp, lưu `work/1209-export-check.json`. |
| T01/T02 và dự phòng | Edge đọc đúng hai thời điểm đo quanh `expires_at`. Video mở được, thời lượng **294,36 giây**. Sáu tài liệu zlib1g tải được và hash khớp. | `work/1209-demo-check/summary.json`, `t01-t02.png`, `zlib.png`. Thời lượng Toàn tự diễn tập tiếp tục chờ Toàn đo. |

### Đầu vào và phạm vi còn chờ

| Hồ sơ | Kết quả đọc lại | Một hành động cần thực hiện |
| --- | --- | --- |
| Chấm độc lập A.8.8 | ZIP `work/Goi-cham-mu-A88-a8cb2edc-1201.zip` khớp SHA-256 `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae`. Hai CSV hiện có bị sàng lọc loại ở cả hai dòng do điều kiện chưa xem kết quả. Giữ **0/2** nhãn, tỷ lệ và thời lượng chuyên gia trống. | Toàn giao ZIP cho người có chuyên môn chưa xem kết quả lượt `a8cb2edc…`, nhận phiếu hai tiêu chí về `work/a88-cham-doc-lap-a8cb2edc/phieu-da-dien/`. [Quy trình](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md). |
| zlib1g | API/DB ghi `AWAITING_VERIFICATION`, 0 kết luận xác minh và 6 tài liệu tham chiếu. Biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` khớp SHA-256 `e6e07a23e973e0d49a45c22bd405ee366655b0f96362982cee7ead160dd56f67`. Cùng container `08b11382ce92`, phiên bản đã đo trong biên nhận `1:1.2.13.dfsg-1 → 1:1.2.13.dfsg-1+deb12u1`. | Tú mở đầu việc `1a57e315-eeb9-42e9-84ce-4a7dc021420c`, đọc **Bằng chứng sau khắc phục**, **Tài liệu tham chiếu**, rồi tự ghi kết luận bằng tài khoản của mình. [Mở hồ sơ](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707). |
| SoA đợt chính | Hàm API có kiểm thành viên và truy vấn chỉ đọc xác nhận **19/56** có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu nguồn, **0** thẩm định hiện hành, **0** quyết định áp dụng, vẫn dự thảo. 56 manifest chưa khai báo nguồn. Nguồn A.8.13/A.8.15/A.8.19 hiện vẫn thuộc lab hoặc mô phỏng. | Ưu tiên IT vận hành nộp một gói log sao lưu và biên bản thử khôi phục cùng hệ thống, mã bản sao và kỳ, kèm căn cứ RPO/RTO. Nộp ở **Tổng quan 56 control → A.8.13 → Đọc tiêu chí & bổ sung bằng chứng**, hoặc kho nội bộ `data/evidence-packages/7f7c009b-bdcd-5b33-934e-15251ad2c976/A.8.13/`. [Đầu mối các nguồn còn lại](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md). |
| A.8.8 REWORK | Giữ kết luận của ca ứng dụng mẫu. Kiểm kê 06/12 có giá trị trong phạm vi gói Debian lab với cảnh báo mô phỏng. Chưa có nguồn mới đủ để gửi xác minh lại. | IT/ATTT cung cấp chính sách tần suất và báo cáo quét gốc qua các kỳ cùng tài sản, phạm vi. Quản lý lab cung cấp VM, quyền, mã bản vá, phiếu duyệt và bộ nguồn trước–áp dụng–sau. [Bộ tiếp nhận](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md). |
| AC03 | CLI xác thực 26 mã, 26 tiêu chí, 20 họ kịch bản, 3 chính sách mẫu. Kho hiện tại chưa có bảng nguồn RAG `app_data.document_chunks`; chế độ vẫn là rubric nghiên cứu. Chưa nhận nguồn ISO kèm quyền sử dụng hoặc xác nhận rà ánh xạ mới. | Nhà trường/nhóm cung cấp bản nguồn được phép dùng và căn cứ quyền. Chuyên gia rà [ma trận](archive/development/CONTROL_TRACEABILITY.md) và ghi nhận các ánh xạ chấp nhận hoặc cần sửa. |
| AC11 | `lab-check --config configs/lab.example.yaml --read-only` trả `BLOCKED`, `connected=false`, `executed=false`. Cấu hình mẫu đang tắt. Kiểm tra Hyper-V bị từ chối quyền đọc VM. | Quản lý lab cấp VM Windows cô lập, snapshot, allowlist, tài khoản giới hạn và duyệt đúng thao tác/đích có phương án phục hồi. Tên thiết bị, OS và model đối chứng cụ thể tiếp tục chờ giảng viên xác nhận. |

### Dùng trong bài bảo vệ

Giữ [đường demo 5 phút hiện có](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút). A.8.8 trình bày công cụ và nguồn LIVE, ai duyệt, cùng đích trước–sau, `REQUEST_REVIEW` và kết luận của người xác minh. Hai trace thu nguồn thể hiện lượt mặc định dùng hết 3/3 lần đọc trước VERIFY, lượt có hướng dẫn dừng sớm thu thêm sau VERIFY. Phần này dùng các lượt Qwen thật đã lưu; lượt Edge từ đầu ngày 09/12 dùng model thử để kiểm luồng ứng dụng.

Đối chiếu A.8.19 giữ riêng **8/8** hồi quy, **Qwen 7/10 → VERIFY mới 10/10** trên năm ca mới. A.8.16 là hai lượt của cùng một ca bị chặn. M4 giữ riêng **100/120 → 120/120** hồi quy trên 20 doanh nghiệp tổng hợp, **27/36 → 35/36** bộ mới và lỗi H03 tái diễn **0/3**, **0/5** ở các nhóm bất lợi đã thử. Các số này dùng đáp án thiết kế. Nhãn chuyên gia A.8.8 lấy từ phiếu độc lập hợp lệ.

Các minh chứng mở thêm gồm [đào tạo AC06](NGHIEM_THU_DAO_TAO_A63_A68.md) với **6/6** câu hồi quy, **3/3** câu mới, **3/3** cặp cùng nghĩa; [A.8.13](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md) và [A.8.15](archive/verification/NGHIEM_THU_NHAT_KY_A815_1201.md) trên lab đến SoA; [khôi phục lượt gián đoạn và bàn giao laptop](IMPLEMENTATION_STATUS.md#tuần-9--08122026). Dùng lại kết quả đã lưu của các ca đó.

Checklist giữ **11/15 PASS = 73,3%**, **2 IN_PROGRESS**, **2 BLOCKED**. Chưa quy đổi thành số ngày vượt tiến độ vì chưa có đường cơ sở được duyệt gắn các mốc đã hoàn tất với ngày kế hoạch. [AC01–AC15](ACCEPTANCE.md). Log, phiếu gốc, tài khoản và dữ liệu vận hành giữ cục bộ.

Mốc đối chiếu `24c59d0` trên `Tuan8-thu-nguon-1201`, cùng mốc `origin/main` khi bắt đầu. Khi bắt đầu chốt, worktree `main-tuan8-1201` có 15 tệp đã sửa và 2 tệp mới. Phần truy vết và tài liệu do Codex cập nhật được tách khỏi chỉnh sửa nhật ký có sẵn.

## Nguồn và cách hiểu

| Nguồn | Ý cần đối chiếu |
| --- | --- |
| Thoại 045 · 01:46–03:59 | Hỏi sau khi phát hiện ứng dụng chưa cập nhật, Agent kiểm tra và đề xuất xử lý thế nào. Nếu thiếu căn cứ, hệ thống cần phân biệt trạng thái thiếu bằng chứng với trạng thái chưa đạt. |
| Thoại 045 · 04:23–06:23 | Ví dụ PCCC minh họa việc xử lý từng điểm thiếu và đưa ra minh chứng trước–sau. Nội dung demo của nhóm vẫn nằm trong phạm vi kiểm soát ISO của đồ án. |
| Thoại 045 · 07:09–09:33 | Hỏi công cụ nào làm, người xem có hiểu vai trò trên giao diện, và xử lý các thiết bị/hệ điều hành khác nhau ra sao. Tên thiết bị trong bản chép còn nhiễu. Cần xác nhận đích, phép kiểm và quyền với giảng viên. |
| Báo cáo 28/11 · 00:54–03:08 | Hỏi cách đo lại, phát hiện kết luận sai và ai xác minh. Yêu cầu có căn cứ đối chiếu từ chuyên gia hoặc đối chứng phù hợp. Phiên bản mô hình đối chứng còn chưa nghe rõ. |
| Báo cáo 28/11 · 03:16–05:46 | Ưu tiên demo hoạt động, thấy được quyết định và hành động. Bản chép ở đoạn phạm vi doanh nghiệp và từ nghe như “React” chưa rõ. Tin nhắn mới xác định rõ là vòng lặp ReAct trong LangGraph chính. |
| Tin nhắn trực tiếp cho Nhóm 11 | Công nhận ca Linux có phê duyệt và biên nhận. Yêu cầu đưa ReAct vào đồ thị chính để chọn công cụ và quay lại thu khi thiếu. Đối chiếu trên cùng đối tượng, báo mức khớp, số control đúng/sai, tỷ lệ báo thiếu đúng lúc và thời gian. Thu gọn demo còn 5 phút, chia commit theo việc, nhật ký nêu việc và kết quả. |
| Prompt triển khai của Toàn | Hai phép đọc khác loại, chọn ca A.8.8/A.8.19/A.8.16, phương án MFA/bàn giao, SoA và VM là cách triển khai hoặc bổ sung bằng chứng. Mốc demo 7–10 phút trong prompt cũ được thay bằng 5 phút theo tin nhắn mới. Lynis/OpenSCAP chỉ có ý nghĩa khi phép kiểm cùng tài sản, phạm vi và hiện trạng. |

Đã đọc bản chép `giang-vien-045.txt` và `chieu281126-tai-doi-chieu-1201.txt` trong thư mục `work` của cây dự án gốc, tin nhắn trong cuộc trao đổi và các prompt đã lưu. Đã mở lại `chieu281126.m4a` và chép cục bộ ba đoạn 00:54–01:27, 02:19–02:59 và 03:16–04:27. Đoạn 03:53–04:02 dùng 3B/1,5B để minh họa thay mô hình. Các mức tham số trong bản chép chưa xác định được tên hay phiên bản model đối chứng. Bản chép lại lưu ở `work/chieu281126-doi-chieu-1202.txt`. Thoại 045 dùng bản chép lưu tại máy vì chưa tìm thấy tệp âm thanh gốc. Các mốc trên là tóm ý theo bản chép, tên thiết bị và mô hình giữ ở trạng thái cần xác nhận.

## Rà lại trên bản bàn giao hiện tại

Ngày 02/12/2026, worktree `main-tuan8-1201` ở `ac674fc` khi bắt đầu kiểm. Đã đọc lại bản chép Thoại 045 và chép cục bộ từ tệp gốc `chieu281126.m4a` ở 00:55–01:26, 02:19–02:59 và 03:16–04:26. Đoạn 02:19–02:59 nhấn mạnh đối chiếu và người kiểm định. Đoạn 03:16–04:26 ưu tiên demo có hành động và mô tả cách đối chiếu. Các mức tham số nghe được là ví dụ. Tên thiết bị và model đối chứng cụ thể vẫn cần giảng viên xác nhận. Dùng tin nhắn Nhóm 11 cho bốn yêu cầu đã rõ gồm ReAct trong đồ thị chính, đối chiếu trên cùng đối tượng, demo 5 phút và chia việc khi commit.

### Đồ thị trong mã hiện hành

Luồng ban đầu đi qua `PLAN → COLLECT → EVALUATE → VERIFY → REPORT`. Nhánh ReAct hiện được chọn khi đã bật ReAct, có mã đợt và yêu cầu dùng nguồn của hồ sơ. LangGraph nhận quan sát rồi quay lại quyết định có đọc tiếp hay đánh giá.

```mermaid
flowchart LR
    P["PLAN"] -->|Đủ điều kiện ReAct| D["REACT_DECIDE"]
    P -->|Luồng thu thường| C["COLLECT"]
    D -->|Chọn công cụ| O["REACT_OBSERVE"]
    O -->|Quan sát trả về| D
    D -->|Dừng thu| E["EVALUATE"]
    C --> E
    E --> V["VERIFY"]
    V --> R["REPORT"]
```

Lượt A.8.8 đã khóa đọc hồ sơ, kiểm phiên bản gói rồi đọc cấu hình Debian. Lượt A.8.19 đọc danh mục và đo `base-files`. Hành động thay đổi tài sản đi qua luồng khắc phục có người duyệt. [Trace A.8.8](a8-results/a88-criterion-edge-1201.json) · [Trace A.8.19](a8-results/a819-react-ui-1130.json)

### Bốn chỉ số giảng viên yêu cầu

| Chỉ số | Kết quả có thể báo từ nguồn đã kiểm |
| --- | --- |
| Khớp với chuyên gia | A.8.8 lượt `a8cb2edc…` có **0/2 tiêu chí có nhãn hợp lệ**. Để trống số khớp và tỷ lệ. Hai CSV tìm thấy là fixture. |
| Đúng và sai | A.8.19 khớp **3/3 tình huống** ở phép kiểm một gói `base-files` trên cùng tài sản và snapshot. Số control đúng/sai còn thiếu mẫu số ở cấp control. |
| Báo thiếu bằng chứng | A.8.19 báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**, cùng phạm vi một gói. A.8.8 còn chờ các mẫu số từ chuyên gia. |
| Thời gian | A.8.19 ghi **7,875 / 0,109 s**, **3,094 / 0,094 s**, **3,078 / 0,063 s** theo từng cặp Agent / lệnh tham chiếu. Phạm vi đo của đồ thị và lệnh khác nhau. Thời gian A.8.8 của chuyên gia và thời lượng diễn tập đủ bài còn trống. |

Giữ **214/216 lượt trên 108 ca** ở mốc khớp đáp án thiết kế. Dùng hai lượt của cùng ca A.8.16 để giải thích cổng rubric đã chặn mô hình khi đề xuất thiếu bằng chứng dù nguồn đủ để kết luận tiêu chí không đạt. [Ca A.8.16](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) · [Bảng kỹ thuật A.8.19](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [Cách kiểm phiếu A.8.8](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)

### Việc cần làm để chốt nghiệm thu

| Ưu tiên | Người phụ trách và kết quả cần có |
| --- | --- |
| P0 · Chấm độc lập | Toàn chuyển riêng ZIP đã kiểm cho người có chuyên môn chưa xem kết quả. Nhận CSV có kết luận, viện dẫn, lý do và thời gian. Người điều phối xác minh điều kiện chấm trước khi đưa vào mẫu số. [Gói và hướng dẫn](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| P0 · Demo và xác minh đã có nguồn | Toàn tập toàn bộ lời nói và thao tác trong 5 phút. Người có quyền mở đầu việc `1a57e315…`, đối chiếu biên nhận rồi ghi kết luận `zlib1g`. API lúc 10:27 còn Chờ xác minh. Ca ứng dụng mẫu `08fff1c9…` giữ Cải thiện một phần / REWORK. [Lệnh và tệp dự phòng](CHOT_BAO_VE_A88_A819_A816.md#lệnh-mở-demo) |
| P0 · Nguồn đợt chính | Nhân sự/ATTT thay nguồn A.6.2. IT vận hành, SOC và IT quản trị phần mềm cung cấp lần lượt hồ sơ khôi phục, log nhận và danh mục/phạm vi quyền/hồ sơ thay đổi. Người đánh giá thẩm định. Người phụ trách ISMS chốt rubric và quyết định áp dụng. API kiểm lúc 10:27 ghi **19/56** có nguồn ngoài preset, **18/56** qua kiểm tra khả năng đọc, **0** thẩm định hiện hành và **0** quyết định áp dụng. Kho 56 manifest chưa có tệp mới, SoA là bản dự thảo. [Ma trận nguồn](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) |
| P1 · Mở rộng minh chứng | Toàn thu A.8.8 đúng kỳ trong lịch thử. Lúc rà sáng 02/12 kỳ 13:00 chưa đến. Quản lý lab cung cấp VM được cấp quyền, mã bản vá, phiếu duyệt và checkpoint. Phiên hiện tại vẫn nhận Access denied khi liệt kê Hyper-V. Giảng viên xác nhận thiết bị, OS, phép kiểm và nếu cần, model đối chứng cụ thể. [Lịch và yêu cầu VM](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md) |

Đã rà API chỉ đọc, đối chiếu lại báo cáo khóa A.8.19 và tính số nhãn A.8.8 bằng trình đối chiếu hiện có. Biên bản cục bộ ở `work/ra-soat-dau-vao-gop-y-1202.json`. Ba nhóm test giao chấm, lịch thu và quyết định sau đo lại đạt **27/27**.

## Yêu cầu, kết quả và điều kiện để hoàn tất

| Yêu cầu | Hiện trạng và bằng chứng | Đầu vào hoặc tiêu chí hoàn tất |
| --- | --- | --- |
| Agent tự chọn công cụ và thu bổ sung | **Đã chạy xác minh** với React → POST việc đánh giá → FastAPI → `agent_core/graph_builder.py` → công cụ đọc giới hạn theo control và đích → lưu báo cáo. A.8.8 có kiểm kê và đọc cấu hình Debian. A.8.19 đọc phiên bản một gói. [Trace và báo cáo](CHOT_BAO_VE_A88_A819_A816.md) | Mỗi thiết bị mới cần định danh, nguồn quan sát, rubric và công cụ đọc phù hợp. |
| Khắc phục sau phát hiện, có nguồn đầu, duyệt và đo lại | **Đã chạy xác minh trong lab.** A.8.8 chuyển từ baseline đã khóa sang nháp. Tư vấn duyệt, công cụ cập nhật `iso-demo-inventory` 1.0.0 → 1.1.0 trên đích lab, người thực hiện gắn nguồn sau, Agent đề nghị `REQUEST_REVIEW`. Người xác minh ghi **Cải thiện một phần / REWORK**. [Biên nhận và lịch sử](CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) | Tiêu chí quét định kỳ cần các lượt đủ kỳ. Tiêu chí vá OS cần VM được cấp phép, bản vá, phiếu duyệt, trước–sau cùng đích. |
| Tách vai trò, thao tác lỗi và báo thành công nhưng vẫn chưa đạt | **Đã triển khai và có kiểm thử.** `backend/remediation_api.py` ràng buộc thành viên, đích, trạng thái và mốc nguồn. `backend/remediation.py` chặn người thực hiện tự xác minh, đòi thẩm định hiện hành và viện dẫn nguồn sau khi kết luận đạt. Ở bản này, nguồn sau có đúng nhãn phiên bản vẫn phải khớp hash gói đã duyệt và trạng thái biên nhận. Giao diện hiển thị riêng kết quả thực thi, đo lại và người xác minh. | Khi dùng với tài sản thật, cần người đủ quyền duyệt thao tác và một người khác thẩm định trên bằng chứng hợp lệ. |
| MFA và bàn giao thiết bị | **MFA lab đã chạy xác minh**, dùng chính sách mô phỏng với phép đăng nhập loopback thật, tài khoản cố định và nguồn trước–sau. **A.6.5 mô phỏng đã nghiệm thu**, có người nhận việc, mã laptop, biên nhận và xác minh riêng. [MFA](archive/reports/DEMO_MFA_LAB.md) · [Bàn giao](NGHIEM_THU_BAN_GIAO_A65.md) | MFA doanh nghiệp cần bộ tích hợp IAM, tài khoản lab và quyền đã duyệt. Bàn giao thật cần biên nhận tài sản và người giữ kho cùng người xác minh có thẩm quyền. |
| Nhiều thiết bị và hệ điều hành | **Đã làm một phần.** Công cụ ứng dụng mẫu có đích Windows cục bộ và Linux Docker, mỗi đích đo lại bằng nguồn phù hợp. Mẫu cập nhật gói `zlib1g` là thao tác riêng trên Debian lab, có phép đo trước–sau và chờ xác minh nghiệp vụ theo lần kiểm 01/12. [Biên nhận Debian](A88_DOI_CHIEU_DEBIAN_1201.md#biên-nhận-nâng-một-gói-đã-duyệt-ngày-0112) | Chưa đủ điều kiện kiểm chứng VM vá OS, server/router/switch cụ thể hoặc IAM doanh nghiệp. Cần xác nhận danh mục mục tiêu và quyền thực hiện. |
| Đối chiếu mức đúng và giải thích sai | **Đã làm một phần.** A.8.19 khớp 3/3 trong phép kiểm một gói với `dpkg-query` và danh mục, thiếu đúng 1/1, thiếu nhầm 0/2. A.8.16 có hai lượt của cùng một ca bị chặn bởi `RubricConclusionMismatch`. Lịch sử 214/216 trên 108 ca có đáp án thiết kế, AI 4/4 là đối chiếu tham khảo. [Đối chiếu kỹ thuật](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [Ca bị chặn](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) | Gói 2 tiêu chí mới có 0/2 nhãn chuyên gia hợp lệ, gói bốn ca có 0/4. Chờ phiếu đúng hash/rubric và chưa xem kết quả. Chỉ tính số control đúng/sai khi đủ tiêu chí và so thời gian khi cùng phạm vi. |
| Báo cáo trước–sau và SoA | **Đã xuất kiểm chứng.** Báo cáo có biên nhận, nguồn và người xác minh. Excel thêm sheet **Dấu vết Agent** khi hồ sơ có quyết định đã lưu. SoA 56 dòng còn ở bản dự thảo. [SoA thử](NGHIEM_THU_SOA_BA_CONTROL_1201.md) | Đợt chính cần bổ sung 37 control thiếu nguồn ngoài preset, thay nguồn A.6.2, chốt quyết định áp dụng và thẩm định hiện hành. |
| Báo cáo phải truy ngược đến đúng người, hành động và nguồn | **Đã chạy xác minh trên Edge.** PDF/Excel mới có người duyệt, người được giao, người gửi, công cụ, người chạy, kết quả và giờ đo và người xác minh theo đúng mã đầu việc. Lịch sử lưu ID và SHA-256 các nguồn đã gắn tại từng lần xác minh mới. Nguồn được viện dẫn khi kết luận đạt có trường riêng. | Hồ sơ giữ lại từ tháng 11 ghi rõ lượt cũ chưa lưu bản chụp nguồn. Mã nguồn gắn với `REQUEST_REVIEW` vẫn truy về được bằng biên nhận cũ. Kiểm thử lượt mới chứng minh các lần thẩm định lại giữ đúng bộ nguồn của từng lần. |
| Demo 5 phút, nhật ký và quản lý thay đổi | **Đã cập nhật và đo thao tác.** Edge mở đúng mã lượt, tải báo cáo, kiểm nguồn và quay về cùng lượt. Ngày 02/12 vẫn một hàng trong tuần 8. | Toàn cần bấm giờ từ lời mở đầu đến lời kết để xác nhận tổng thời lượng. Phần cập nhật này được chốt cục bộ, tách khỏi chỉnh sửa nhật ký có sẵn. |

### Hai ca A.8.8 có trạng thái riêng

| Ca | Dữ liệu kiểm lại | Trạng thái và bước còn chờ |
| --- | --- | --- |
| Ứng dụng mẫu, cổng 57628, đầu việc `08fff1c9…` | React mở báo cáo ReAct `17260523…` rồi sang phát hiện `fc582718…`. Biên nhận cùng đích Linux đo `1.0.0 → 1.1.0`, nguồn `WEB-92942e62584127e6f50cd206ea21c177` tải từ API và khớp SHA-256. Báo cáo mới khớp ID người duyệt, người làm/gửi, công cụ, giờ đo và người xác minh riêng. | `REQUEST_REVIEW` là đề nghị của Agent. Lịch sử người xác minh trên tài khoản thử ghi **Cải thiện một phần / REWORK** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS. |
| Gói `zlib1g:amd64`, đầu việc `1a57e315…` của hồ sơ cổng 8000 | Đọc chỉ đọc từ PostgreSQL lúc **09:29 ngày 02/12 (UTC+7)**, dùng lại lần đo bằng `dpkg-query` trên đúng container `08b11382ce92`. Phiên bản cài vẫn `1:1.2.13.dfsg-1+deb12u1`, lịch sử giữ biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` và thao tác gửi lúc 19:55:44 ngày 01/12. | **Chờ xác minh**, lịch sử xác minh rỗng. Người xác minh độc lập cần kiểm biên nhận, gói và đích, rồi tự ghi kết luận. |

### Đối chiếu kỹ thuật và nguồn đang chờ

- Đã mở lại hai báo cáo gốc A.8.19. `asset_id` và hash chính sách hai bên cùng giá trị, snapshot `/var/lib/dpkg/status` và `/etc/os-release` giữ nguyên. Kết luận khớp **3/3** cặp ở phép kiểm `base-files`, báo thiếu đúng **1/1** và báo thiếu nhầm **0/2**, không có bất đồng cấp gói. Agent chạy cả đồ thị, tham chiếu chỉ chạy `dpkg-query` qua Docker. Ba cặp thời gian giữ riêng **7,875 / 0,109 s**, **3,094 / 0,094 s**, **3,078 / 0,063 s**. Chưa đủ mẫu số cấp control. [Hai báo cáo gốc](a8-results/a819-debian-comparison-2911/comparison.json)
- A.8.16 là **hai lượt của cùng một ca**. Qwen đọc được `threshold=0` và `delivery=failed` nhưng đề xuất Chưa đủ bằng chứng, trong khi rubric có đủ dữ kiện xác định hai tiêu chí không đạt. Cổng `RubricConclusionMismatch` giữ lỗi và kết luận trống. Mốc 214/216 là số khớp đáp án thiết kế trên 108 ca. [Ca bị chặn và bảng 216 lượt](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md)
- Đã kiểm lại hash ZIP lượt `a8cb2edc…`, thư mục chỉ có phiếu AI tham khảo hoặc phiếu thử, **0/2 nhãn độc lập**. Tỷ lệ khớp chuyên gia để trống. Toàn chuyển riêng ZIP cho người có chuyên môn chưa xem kết quả, dùng nhận phiếu để kiểm mã lượt, rubric, hash nguồn, căn cứ và thời gian rồi mới tính. [Quy trình nhận phiếu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- DB đợt chính có **19** control có nguồn ngoài preset, còn **37/56** thiếu. Kho có 56 manifest và **0** có nguồn khai báo. Không có bản ghi quyết định áp dụng, thẩm định hoặc duyệt SoA trong hồ sơ đợt chính. Nhân sự/ATTT cung cấp bản A.6.2 đọc được, có điều khoản, hiệu lực, phạm vi và căn cứ ký. IT vận hành, SOC và IT quản trị phần mềm cung cấp lần lượt hồ sơ khôi phục A.8.13, log nhận A.8.15 và danh mục/phiếu thay đổi A.8.19. Người đánh giá kiểm hash, đối tượng, kỳ và phạm vi, sau đó thẩm định trên nguồn hiện hành. Rà lúc 09:29, chưa có nguồn mới để nộp. [Ma trận và yêu cầu nguồn](archive/development/PHIEU_THU_NGUON_38_2911.md)
- Quản lý lab cung cấp mã VM, quyền đọc, mã vá, phiếu duyệt và checkpoint để đối chiếu trước–sau trên cùng VM. Quản trị IAM cung cấp đích thử và quyền thay đổi chính sách để đọc lại cả ca có và thiếu MFA. Giảng viên xác nhận tên thiết bị, hệ điều hành, phép kiểm và tên/phiên bản model đối chứng. Lynis/OpenSCAP cần phép kiểm tương đương và cùng phạm vi trước khi đưa vào bảng.

## Kiểm chứng ngày 03/12

Lần kiểm demo đầu ngày dùng mốc `4e7fb74`, chứa `c615c85`. Kết quả bàn giao được đưa theo từng tệp vào thư mục dự án gốc `D:/AI_Agent_ISO27001`, nhánh `main` tại `800beb5`. Dùng cách hiểu và các đoạn ghi âm đã trích ở phần nguồn.

| Góp ý | Kết quả vừa kiểm | Đầu vào còn chờ |
| --- | --- | --- |
| Biết Agent đúng hay sai | Tính lại A.8.19 từ JSON gốc. Hai bên cùng `asset_id`, cùng hash danh mục ở từng tình huống và snapshot giữ nguyên. Agent khớp **3/3** cho một gói, báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. A.8.16 có hai lượt `@3` và `@7` của cùng ca: đầu vào đủ để xác định hai tiêu chí không đạt, cả hai đề xuất thiếu bằng chứng bị chặn và hồ sơ để trống kết luận. Bảng CSV có **214/216 lượt khớp đáp án thiết kế trên 108 ca**. [Đường dẫn từ kết luận đến số đo](CHOT_BAO_VE_A88_A819_A816.md#a819--bảng-đã-kiểm-với-báo-cáo-gốc) · [Trace gốc A.8.16](a8-results/a816-truy-vet-2911-excerpt.json) · [Bảng 216 lượt](a8-results/replay-2811-before-after.csv) | Người có chuyên môn nộp phiếu cho lượt `a8cb2edc…`. Đã kiểm SHA-256 ZIP bằng `prepare_a88_criterion_handoff.py check`, tìm thấy hai phiếu fixture của lượt này. **0/2 nhãn hợp lệ**, tỷ lệ khớp chuyên gia để trống. [Hướng dẫn và tên gói](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| Demo có hành động, đo lại và vai trò rõ | Edge mở đúng lượt `17260523…` trên cổng 57629, mở trace ba công cụ, đối chiếu phê duyệt và biên nhận cùng đích Linux `1.0.0 → 1.1.0`, rồi quay lại đúng báo cáo. UI/API ghi `REQUEST_REVIEW` và người xác minh độc lập đã ghi **Cải thiện một phần / REWORK**. Đã tải lại PDF/Excel. [Kịch bản 5 phút và bản dự phòng](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) | Toàn bấm giờ toàn bài gồm lời nói và thao tác. Giảng viên xác nhận thiết bị và model đối chứng nếu có yêu cầu cụ thể. |
| Hoàn tất ca nâng một gói đã có biên nhận | Cổng 8000 mở đúng đầu việc `1a57e315…`. API cho thấy chưa có bản ghi xác minh. Bản gốc tải lại khớp biên nhận lưu `WEB-c754c18490a80adb7a2b717223c674bf` và SHA-256 `e6e07a23e973e0d49a45c22bd405ee366655b0f96362982cee7ead160dd56f67`. Biên nhận ghi `1:1.2.13.dfsg-1 → 1:1.2.13.dfsg-1+deb12u1`. Lệnh `dpkg-query` đọc lại đúng bản sau trên container `08b11382ce92`. [Đầu việc zlib1g](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707) · [Biên nhận và bản xuất đang dùng](A88_DOI_CHIEU_DEBIAN_1201.md#biên-nhận-nâng-một-gói-đã-duyệt-ngày-0112) | **Chờ xác minh**. Người có quyền đọc biên nhận và lưu kết luận về đúng gói. |
| Đủ nguồn để chốt SoA | API đợt chính xác nhận **19/56** có nguồn ngoài preset, **18/56** có nguồn qua kiểm tra đọc, **37/56** thiếu nguồn ngoài preset, **0** thẩm định hiện hành, **0** quyết định áp dụng. **56 dòng còn chặn**, SoA `DRAFT_NOT_APPROVED`. Điểm chênh là A.6.2: nguồn cũ `bc.docx` chỉ còn **1 ký tự chữ hoặc số**, thấp hơn ngưỡng 20, trạng thái bản gốc `not_verifiable`. Tải bản gốc trả **HTTP 404** và chưa tìm thấy tệp khi rà kho cục bộ, nên chưa có căn cứ xác định lỗi trích xuất hay lỗi tài liệu. 56 manifest tiếp nhận đều rỗng, ngoài manifest chỉ có hướng dẫn `_REQUIRED.md`. [Ma trận](archive/development/PHIEU_THU_NGUON_38_2911.md) · [Bàn giao từng chủ nguồn](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) | Nhân sự/ATTT cung cấp hợp đồng hoặc phụ lục đã ký, được phép dùng, đọc được điều khoản ATTT, ngày hiệu lực và phạm vi. IT vận hành cung cấp log sao lưu và biên bản khôi phục cùng hệ thống A.8.13. SOC cung cấp cấu hình và log máy thu đã nhận sự kiện A.8.15. IT quản trị phần mềm cung cấp danh mục còn hiệu lực, quyền và hồ sơ thay đổi A.8.19. Người được phân công thẩm định và người phụ trách ISMS ghi quyết định áp dụng. |
| Quét theo kỳ và hồ sơ vá OS | `a88_daily_inventory status` lúc **08:40 ngày 03/12 (UTC+7)** ghi kỳ **02/12 đã lỡ** và kỳ **03/12 chưa tới cửa sổ 12:45–13:15**. Bản ngày 01/12 là kiểm kê gói ngoài lịch, dùng cảnh báo mô phỏng. [Lịch, lệnh và bảng theo dõi](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#chuỗi-kiểm-kê-hằng-ngày-trong-lab) | Toàn thu đúng cửa sổ trên cùng tài sản. Ca vá OS chờ quản lý lab cấp VM, quyền, mã bản vá và phiếu duyệt. |

Bản ghi kiểm buổi sáng nằm trong `work/main-tuan8-1201/work/` và `work/demo-clean-7584861/work/` tính từ thư mục dự án gốc. Kiểm chứng dùng API, Edge và lệnh đọc phiên bản gói trên lab.

### Truy nguyên A.6.2 và lịch thu từ main

- Truy vấn PostgreSQL chỉ đọc cho đúng đợt chính, control A.6.2 và mã `c6e06211-2486-492e-82a4-8673bbe80d45` xác nhận tên nguồn là `bc.docx`. Cơ sở dữ liệu lưu đúng **một ký tự trích xuất** và SHA-256 `59af226edcad36cca001b8bc4796ac5468c8580ce2e02a51d2dca166400cb856`. Dạng bản ghi này dùng tên tệp đơn. Luồng tải bản gốc hiện hành chỉ phục vụ nguồn `upload-source://` có bản nhị phân đã lưu. API trả 404 khi truy vấn bản ghi cũ bằng tài khoản có quyền. Thư mục bản gốc của đúng đợt không có tệp `<SHA-256>.bin`. Đối chiếu 12 tệp ứng viên trong `data`, `work` và Downloads không thấy hash khớp. Thiếu tệp để xác định một ký tự là nội dung thật hay giới hạn trích xuất đã xảy ra; giữ nguyên bản ghi và bộ kiểm đọc.
- Nhân sự/ATTT cần bản hợp đồng hoặc phụ lục đã ký, được phép dùng, có điều khoản ATTT, ngày hiệu lực và phạm vi áp dụng. Nếu tài liệu là ảnh quét, cần bản OCR đọc được đã đối chiếu với bản ký. Nộp nguồn thay thế vào đúng A.6.2 của đợt chính để người đánh giá đối chiếu và thẩm định. [Phiếu thu nguồn](archive/development/PHIEU_THU_NGUON_38_2911.md)
- `status` trên `main` đọc và kiểm SHA-256 bản ngoài lịch 01/12 đã chuyển về `work/a88-daily-1201`. Kỳ 02/12 đã lỡ; kỳ 03/12 chưa có JSON đúng kỳ lúc kiểm. Windows Task Scheduler xác nhận tác vụ một lần `ISO27001-A88-Inventory-20261203` ở trạng thái `Ready` cho **13:00 ngày 03/12 (UTC+7)**. [Lệnh thu và vị trí kết quả](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#chuỗi-kiểm-kê-hằng-ngày-trong-lab)
- Kiểm thử trên `main`: **41 bài tập trung đạt**; suite Python với dependency sẵn tại `work/ci-deps` đạt **663 bài**, bỏ qua **8 bài PostgreSQL** cần DSN thử riêng. Các số liệu kiểm thử Edge và PostgreSQL của bản mã 02/12 được giữ theo mốc trong từng mục.

### Nghiệm thu A.8.8 trực tiếp từ main

Nghiệm thu tại `D:/AI_Agent_ISO27001`, HEAD `800beb5`, cùng phần sửa truy vết chưa commit đã lấy theo tệp từ `4350b0f`. Hai cây dùng cùng Python, cấu hình dự án và dependency hiện có tại `work/ci-deps`. Các lệnh đếm test đặt `src` của từng cây trước dependency trong `PYTHONPATH` để tránh nhầm nguồn import.

| Cây mã | `pytest --collect-only -q` | Chạy mặc định |
| --- | ---: | --- |
| `main` trước sửa | 671 | 663 đạt, 8 test PostgreSQL chờ DSN |
| Worktree demo `4e7fb74` | 692 | 684 đạt ở mốc nghiệm thu, 8 test PostgreSQL chờ DSN |
| `main` với sửa truy vết A.8.8 | 681 | 673 đạt, 8 test PostgreSQL chờ DSN |

Chênh 21 node test ban đầu gồm 10 test Debian Tracker, 1 test thời lượng phiếu chấm, 5 tổ hợp biên nhận/phiên bản/SHA-256 và 5 test lưu nguồn hoặc xuất báo cáo. Test hàng ngày A.8.8 đã được pytest thu trong `main` dù tệp còn chưa được Git theo dõi. Bản sửa lấy 10 test thuộc guard và truy vết, cùng code cần cho chúng. Còn 11 test của Tracker và phiếu chấm nằm ngoài lần nghiệm thu lúc đó. Danh sách thu thập và log chạy được lưu cục bộ trong `work/`. [Kết quả kiểm hai phần tiếp theo](#tái-kiểm-tracker-và-thời-lượng-phiếu-trên-main)

- **Hồ sơ ReAct đã lưu**. FastAPI chạy từ thư mục gốc và Edge kiểm SHA-256 của bundle đang phục vụ khớp `frontend-react/dist` của chính thư mục đó. Mở đúng lượt `17260523…`, lần duyệt, biên nhận Linux **1.0.0 → 1.1.0**, nguồn đo sau, `REQUEST_REVIEW` và kết luận **Cải thiện một phần / REWORK**. Bản cũ thiếu thông báo về bộ nguồn lịch sử và mã quyết định trong PDF. Bản đã sửa hiển thị lượt cũ chưa lưu bản chụp nguồn. [Mở lại báo cáo trên Edge](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff)
- **Ba lượt Edge trên DB thử**. Qwen2.5:7b ở lượt mới `f533fed7-b0d3-4423-bcbc-fde9f6cdf818` đã chạy ba lần gọi công cụ, thu hai nguồn mới và tạo nháp chờ duyệt. API trả 409 khi chạy trước duyệt. Lượt cập nhật hợp lệ đo được **1.1.0**, gửi xác minh và lưu **REWORK** theo kịch bản thử. Lượt công cụ báo thành công nhưng đo lại vẫn **1.0.0** giữ `KEEP_OPEN` và `IN_PROGRESS`, nút gửi bị khóa và API trả 409. Cả hai ca khắc phục giữ kết quả qua khởi động lại backend. Ba DB tạm đã được dọn.
- **Sai SHA-256**. Pytest kiểm biên nhận có phiên bản 1.1.0 nhưng SHA-256 khác gói đã duyệt nhận `CHECK_CONFLICT`. Bộ năm tổ hợp biên nhận/phiên bản/hash đều đạt.
- **Báo cáo đã mở và đối chiếu**. PDF và Excel của Edge khớp mã đầu việc, quyết định sau đo lại, ID người thực hiện/người duyệt/người gửi và kết luận. Bản xuất DB thử mới khớp ID và SHA-256 theo **3 lần xác minh đã ghi** (1 A.8.8 và 2 MFA). Bản xuất hồ sơ cũ ghi rõ chưa lưu bản chụp nguồn. Thư mục kiểm `work/main-a88-1203/final-files` và `work/main-a88-1203/isolated-verified`. `export-verification.json` lưu hash của hai cặp tệp.
- **PostgreSQL**. Dùng container `pgvector/pgvector:pg16` dùng một lần, dữ liệu tmpfs, cổng loopback, DB `compliance_ai_test`. Chạy `python -m compliance_ai.cli configure-db-roles`, `python -m alembic upgrade head`, rồi `python -m pytest -q tests/test_postgres.py` với ba DSN thử. **8/8 đạt** trên bản đã sửa; log `work/main-a88-1203/postgres-final.log`. Frontend lint và build đạt; bundle vẫn có cảnh báo kích thước.
- **Đầu vào đang chờ**. Tác vụ `ISO27001-A88-Inventory-20261203` sẵn sàng ở thư mục gốc cho 13:00 (UTC+7); chưa có JSON của kỳ 03/12 khi rà. A.6.2 chờ tài liệu hợp lệ như mục trên.

### Tái kiểm Tracker và thời lượng phiếu trên main

Đã bổ sung 10 bài Debian Tracker và 1 bài thời lượng phiếu cùng mã triển khai. Chạy lại từ gốc dự án với các tệp đã khóa. Tracker trên Debian Bookworm ghép được **105/105** dòng nhị phân sang gói nguồn. Đối chiếu từng dòng với báo cáo 01/12 ghi **0 dòng khác** và giữ **53** dòng khớp quy tắc ở cấp gói nguồn, **49** không thấy cảnh báo áp dụng trong snapshot, **3** thiếu dữ kiện Bookworm. [Lệnh và SHA-256 báo cáo](A88_DOI_CHIEU_DEBIAN_1201.md#tái-chạy-trên-main-ngày-0312)

Phiếu thử hai khoảng chồng nhau ghi 180 giây mỗi tiêu chí và 240 giây cả phiếu. Hồ sơ thật `a8cb2edc…` giữ **0/2 nhãn chuyên gia**, thời lượng và tỷ lệ khớp để trống. Kỳ 03/12 đã có tác vụ lúc 13:00 (UTC+7); chưa có bản thu đúng kỳ khi kiểm. [Cách sàng lọc phiếu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#tiếp-nhận-dành-cho-điều-phối-viên)

**30 bài tập trung và 684 bài Python đạt**, 8 bỏ qua ở lượt mặc định do cần DSN PostgreSQL thử riêng. Giữ minh chứng 8/8 PostgreSQL và Edge ở lần nghiệm thu trước. Log cục bộ ở `work/a88-kiem-thu-doi-chieu-1203/`.

### Kiểm tra đường dẫn bàn giao trên main

Đã chạy nguyên khối PowerShell trong hướng dẫn Debian từ thư mục gốc. Cả 10 tệp khóa khớp SHA-256; 105 dòng khớp báo cáo gốc, phân nhóm 53/49/3. Bản chạy kiểm lưu ở `work/a88-debian-tracker-1201/doi-chieu-20261203-094835.json`, SHA-256 `c807cdd9302db26598019d0c09485be6a465751db7b85b7b137bbae9b29f5f8d`. [Vị trí từng đầu vào và lệnh](A88_DOI_CHIEU_DEBIAN_1201.md#chạy-lại-với-đúng-bộ-dữ-liệu-đã-khóa)

Đã thay cổng và lệnh cũ của worktree phụ trong hướng dẫn mở demo. Chạy khối lệnh từ gốc ở cổng thử 57633, API trả 200, bundle trùng SHA-256 với bản build gốc và biên nhận ban đầu giữ nguyên. Phiên trình bày ở cổng 57631 vẫn trả 200. PDF/Excel dự phòng khớp từng byte với tệp lưu trong Git. Biên nhận của `zlib1g` tải lại khớp hash nguồn, đã lưu ở `work/a88-debian-tracker-1201/zlib-approved-execution-1201/`. Đầu việc vẫn chờ xác minh. [Cách mở demo](CHOT_BAO_VE_A88_A819_A816.md#lệnh-mở-demo)

Chạy mới 684 bài Python đạt (8 bài PostgreSQL cần DSN được bỏ qua ở lượt mặc định), kiểm lại fixture 180/180 và 240 giây và ZIP chấm. Kết quả 8/8 PostgreSQL và 3/3 Edge dùng lại lần nghiệm thu trước. Hồ sơ chuyên gia vẫn 0/2; không có thời lượng chuyên gia. Tác vụ kiểm kê đã đặt lúc 13:00 ngày 03/12 theo giờ Việt Nam, chưa tới kỳ lúc rà.

## Demo 5 phút trên hồ sơ A.8.8 đã giữ

[Mở báo cáo demo trên máy](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff). Đã kiểm lại đường đi hai chiều trên Edge và đối chiếu nguồn sau `WEB-92942e62584127e6f50cd206ea21c177`, biên nhận và lịch sử xác minh với hồ sơ đã giữ. Kết quả kiểm chỉ đọc lưu tại `work/a88-defense-edge-1202.json`.

| Thời gian | Thao tác và lời trình bày |
| --- | --- |
| 0:00–0:30 | Mở báo cáo A.8.8 của lượt `17260523…` từ trang bảo vệ. Chỉ đúng đợt, tài sản lab, nguồn trước và phiên bản 1.0.0 trong khi rubric lab yêu cầu 1.1.0. |
| 0:30–2:15 | Mở nhật ký ReAct, chỉ công cụ Agent chọn và nguồn mới khi cần thu thêm. Chuyển **Mở phát hiện của lượt này** để thấy tiêu chí và nháp cập nhật. |
| Trong cùng phần | Trong **Tư vấn & khắc phục**, mở đầu việc `08fff1c9…`. Chỉ người duyệt, người thực hiện, phiên bản sau 1.1.0, nguồn/hash và đề nghị `REQUEST_REVIEW`. Mở **Lịch sử xác minh**, giải thích còn thiếu quét định kỳ và vá OS nên giữ **Cải thiện một phần / REWORK**. |
| 2:15–3:30 | Dùng A.8.19 để giải thích 3/3 cho một gói, đi từ kết luận đến nguồn và phép đo tham chiếu. |
| 3:30–4:30 | Dùng A.8.16 để chỉ hai lượt của cùng ca và lý do cổng rubric chặn đề xuất sai. |
| 4:30–5:00 | Nêu phạm vi, số phiếu chuyên gia còn chờ và dừng đồng hồ. [Lời thoại và các bước bấm](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) |

Lời nói và thao tác thực tế sau diễn tập: _____ phút _____ giây. Có thể lược thao tác tải tệp nếu quá giờ và dùng bản đã mở sẵn. [Cách mở lại hồ sơ, PDF/Excel dự phòng](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

Lượt đo bổ sung trên Edge với hồ sơ đã lưu mất **2,506 giây** từ bấm mở báo cáo đến quay lại đúng báo cáo. Trong đó **1,466 giây** là tải PDF và Excel. Đồng hồ loại đăng nhập, lời nói và thời gian chạy mô hình. Mốc **23,448 giây** của lượt chạy có đánh giá giữ riêng. Bản PDF 4 trang và Excel tải lại được lưu trong `work/a88-exports-recheck-1202/`. Biên bản đo và đối chiếu vai trò ở `work/a88-trace-edge-1202.json`.

## Kiểm chứng ngày 02/12

Các lần chạy dùng tài khoản thử, FastAPI thật và PostgreSQL riêng. Runner đã dọn DB thử, các số đếm theo dõi ở đợt chính giữ nguyên. Một số bước chuẩn bị và kiểm quyền chạy qua API trong bài Edge.

| Lượt | Kết quả đã quan sát | Tệp cục bộ trong `work/` |
| --- | --- | --- |
| React → Qwen → LangGraph → báo cáo → nháp | Đạt. Lượt `87efb1c3…` chọn đọc hồ sơ và hai phép đọc trực tiếp. Xuất PDF/Excel, tạo nháp `7a5255e1…` và API chặn chạy trước duyệt với HTTP 409. Kết luận A.8.8 vẫn thiếu bằng chứng. | `a88-react-review-1202.json` và `iso_acceptance_2790d657ddb5/a88-react-remediation-link.json` |
| MFA loopback và ứng dụng mẫu Windows | Đạt. MFA thiếu mã trả 200 trước và 403 sau, có mã hợp lệ trả 200. Qwen tạo một nháp, ca thực thi sử dụng kế hoạch riêng đã duyệt bằng vai trò thử. Chặn chạy trước duyệt, chạy sai vai trò và tự xác minh. Ứng dụng mẫu Windows đo 1.0.0 → 1.1.0. | `mfa-review-1202.json` |
| Khắc phục ứng dụng mẫu trên Linux | Đạt. Sau duyệt, đo 1.0.0 → 1.1.0, lưu nguồn, Agent đề nghị `REQUEST_REVIEW`, tài khoản khác xác minh một phần rồi trả `REWORK`. Mở đọc PDF và Excel tải từ Edge. Sheet **Dấu vết Agent** có hai dòng `PROPOSE_UPDATE` và `REQUEST_REVIEW`. | `linux-remediation-final-1202.json` và các báo cáo tải từ Edge trong thư mục `browser-results/` của lượt |
| Công cụ báo thành công, ứng dụng vẫn 1.0.0 | Fixture không thay ứng dụng trong Linux lab. Công cụ báo `SUCCEEDED`, đọc lại `VERIFIED_NOT_MET`, Agent giữ `KEEP_OPEN`. Nút gửi bị khóa và API trả 409. Lần đầu bài Edge đọc trước khi API lưu xong nguồn, lần chạy lại đợi phản hồi gắn nguồn và đạt. PDF và Excel khớp căn cứ của Agent. | `linux-remediation-noop-final-1202.json` |
| Bàn giao thiết bị | Đạt trên dữ liệu mô phỏng. Vai trò người giao, người nhận và người xác minh riêng. Chặn sai mã tài sản, kiểm biên nhận và báo cáo. | `handover-review-1202.json` |
| Công cụ báo lỗi | Pytest tiêm lỗi vào adapter cập nhật và MFA. Biên nhận giữ lỗi và quy tắc xác minh chặn kết luận đạt. Kịch bản này chạy ở lớp kiểm thử tự động. | `tests/test_software_update_demo.py` và `tests/test_mfa_remediation_demo.py` ở gốc dự án |

`pytest -q --tb=short` đạt **682 bài**, 8 bài chuyên biệt cần DSN riêng. Chạy bù `tests/test_postgres.py` trên container pgvector tạm, cấu hình vai trò tách biệt và migration đầu nhánh, **8/8 bài đạt**. Frontend lint và build đạt, build cảnh báo kích thước bundle.

### Rà lại sau khi bổ sung truy vết

- Lượt Edge trên DB thử `linux-trace-review-1202.json` lưu một bộ nguồn ID/SHA-256 theo lần xác minh A.8.8. Ca MFA có hai lần xác minh, lần bổ sung giữ được bộ nguồn cũ và lưu mã viện dẫn của lần đạt riêng.
- `linux-trace-noop-1202.json` xác nhận lại trạng thái `KEEP_OPEN`, phép đo 1.0.0, nút gửi bị khóa và backend trả 409 nếu gọi gửi trực tiếp. Bài `test_a88_lab_decision.py` kiểm phiên bản đúng nhưng SHA-256 sai, thiếu hash gói đã duyệt hoặc biên nhận không đạt. Tất cả đều bị chặn chuyển xác minh.
- PDF/Excel tải lại từ hồ sơ demo cũ khớp trình tự và mã vai trò, công cụ, giờ đo, mã nguồn và hash. **43 bài hồi quy tập trung** và **684 bài Python toàn bộ** đạt. Lần toàn bộ bỏ qua 8 bài PostgreSQL chuyên biệt vì không cấu hình DSN trong lần đó. Dùng kết quả 8/8 trên DB thử ở lượt trước trong ngày và hai lượt Edge/FastAPI có DB thật ở lượt này. Frontend lint/build đạt.

### Chốt truy vết và rà đầu vào ngày 02/12

- **8/8 bài PostgreSQL đạt** trên bản mã `4350b0f`, chạy container pgvector tạm, ba vai trò riêng và `alembic upgrade head`. Lệnh kiểm `python -m pytest -q tests/test_postgres.py` dùng ba DSN `TEST_*_DATABASE_URL` cùng trỏ tới DB thử. Nhật ký tại `work/postgres-trace-release-1202.log`. Bộ mặc định đạt **684** bài, 8 bài cần DSN được tính riêng. Frontend lint/build đạt, build còn cảnh báo kích thước bundle.
- PDF ghi mã đầu việc kể cả khi hồ sơ chưa có lượt ReAct, và ghi mã quyết định cạnh diễn giải sau đo lại. Lượt demo đã giữ vẫn **Cải thiện một phần / REWORK**, hiển thị **Lượt cũ chưa lưu bản chụp nguồn**. Link demo đã mở trên Edge; PDF/Excel dự phòng đã đọc và đối chiếu mã lượt, phát hiện, đầu việc và kết luận. Bản tải lại để kiểm truy vết lưu tại `work/a88-exports-closeout-1202/`.
- Hai lượt Edge/FastAPI trên DB thử đạt. Đã mở PDF và Excel, đối chiếu với trạng thái màn hình và báo cáo JSON, gồm riêng người duyệt, người làm, người gửi, người xác minh, phép đo, kết luận và năm lần xác minh có ID/SHA-256 theo từng lần. Ca báo thành công mà đo lại còn 1.0.0 giữ `KEEP_OPEN`, khóa gửi trên Edge và trả 409 qua API. Ca đo đúng 1.1.0 nhưng SHA-256 sai bị chặn trong pytest; tệp tải từ Edge vẫn lưu rõ phép đo và quyết định. Kết quả ở `work/linux-trace-release-checked-1202.json`, `work/linux-trace-release-checked-noop-1202.json` và `work/a88-pdf-xlsx-comparison-1202.json`.
- Kỳ **02/12 lúc 13:00 (giờ Việt Nam)** chưa đến cửa sổ thu **12:45–13:15** khi kiểm. Trình theo dõi giữ bốn kỳ 02–05/12 và lượt 01/12 ngoài lịch. Kỳ 06/12 lúc 19:15 theo lịch riêng. [Lệnh và lịch kiểm kê](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#chuỗi-kiểm-kê-hằng-ngày-trong-lab)
- Hộp tiếp nhận chưa có nguồn mới cho A.6.2, A.8.13, A.8.15 và A.8.19. Chấm độc lập lượt `a8cb2edc…` giữ **0/2**, tỷ lệ để trống. Ca `zlib1g` còn **Chờ xác minh** nên tiếp tục dùng báo cáo đã có. [Nguồn và thao tác còn chờ](#đối-chiếu-kỹ-thuật-và-nguồn-đang-chờ)

## Đối chiếu và chốt bước tiếp theo ngày 04/12

Đối chiếu `main` tại `17e02b7` và minh chứng đã lưu. Thoại 045 dùng bản chép cục bộ vì chưa tìm thấy tệp ghi âm gốc. Đoạn **01:46–03:59** hỏi Agent làm gì khi phát hiện phần mềm chưa cập nhật. Ví dụ PCCC ở **04:23–06:23** minh họa quy trình khắc phục và báo cáo trước–sau. Đoạn **07:34–09:02** hỏi về công cụ, giao diện và các thiết bị khác nhau. Tên thiết bị trong bản chép chưa rõ. Tệp gốc `chieu281126.m4a` được chép lại cục bộ ở **00:54–01:27** về đo lại và nhận ra sai, **02:19–03:01** về chỉ số và người kiểm định, **03:32–04:27** về ReAct và demo có hành động. Các cỡ mô hình nghe được là ví dụ. Tên và phiên bản model đối chứng vẫn cần xác nhận. Tin nhắn Nhóm 11 chốt yêu cầu vòng lặp ReAct trong LangGraph chính, phép đối chiếu cùng đối tượng, chỉ số có mẫu số và demo 5 phút.

| Yêu cầu cần trả lời khi bảo vệ | Bằng chứng và kết quả đã kiểm | Điều kiện còn thiếu |
| --- | --- | --- |
| Agent tự chọn công cụ và xử lý sau phát hiện | Edge mở cùng lượt A.8.8 qua báo cáo ReAct, phát hiện, đầu việc và lịch sử. ReAct chọn đọc nguồn đã có, đo gói và đọc cấu hình Debian. Sau phê duyệt, công cụ cập nhật ứng dụng mẫu **1.0.0 → 1.1.0** trên cùng đích. Người xác minh ghi **Cải thiện một phần / REWORK** vì hồ sơ chỉ chứng minh phiên bản ứng dụng mẫu. [Kịch bản và biên nhận](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) | IT/SOC cung cấp lịch sử quét định kỳ. Quản lý lab cấp VM, mã bản vá, phiếu duyệt và bộ nguồn trước–thực thi–sau trên cùng VM. |
| Biết Agent đúng hay sai và đo thời gian | Tính lại từ JSON gốc A.8.19, cả hai bên dùng cùng tài sản, danh mục và snapshot. **3/3** tình huống khớp, báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Thời gian của toàn đồ thị và lệnh đọc được ghi riêng. A.8.16 có hai lượt của cùng một ca bị chặn vì đề xuất trái rubric. [Báo cáo A.8.19](a8-results/a819-debian-comparison-2911/comparison.json) · [Trace A.8.16](a8-results/a816-truy-vet-2911-excerpt.json) | Gói A.8.8 có **0/2** nhãn chuyên gia hợp lệ. Cần phiếu đúng lượt, nguồn và rubric từ người chấm chưa xem kết quả Agent. Các ô khớp chuyên gia và thời lượng chấm để trống. [Giao chấm](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| Số control theo benchmark thiết kế | Nhóm 216 lượt theo `control_id`. Một lượt khớp khi `after` bằng `reference` và `after_error` rỗng. **17/18 mã có đủ 12/12 lượt khớp**. A.8.16 có **10/12**, hai lượt còn lại bị cổng chặn và có kết luận trống. Tổng **214/216 lượt trên 108 ca thiết kế**. [CSV gốc](a8-results/replay-2811-before-after.csv) | Muốn tính số control đúng/sai theo chuyên gia cần nhãn hợp lệ và đủ các tiêu chí bắt buộc của từng control. |
| Demo 5 phút và chốt hồ sơ vận hành | Đã kiểm lại trên Edge và có bộ PDF/Excel dự phòng. **49 bài hồi quy tập trung đạt**, gồm vòng lặp thu nguồn, lịch kiểm kê, đối chiếu phiếu, quyết định sau đo lại và xuất báo cáo. | Toàn bấm giờ cả lời nói và thao tác. Ưu tiên Nhân sự/ATTT thay A.6.2, IT vận hành bổ sung A.8.13, SOC bổ sung A.8.15 và IT quản trị phần mềm bổ sung A.8.19. Sau khi có nguồn, người đánh giá thẩm định và người phụ trách ISMS ghi quyết định áp dụng. [Bàn giao nguồn](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md#yêu-cầu-nguồn-ưu-tiên-ngày-0112) |

### Chốt việc còn lại trên bản 0142986

Rà ngày **04/12/2026** trên `main`. Đọc lại bản chép Thoại 045, đối chiếu bản chép bổ sung cục bộ từ `chieu281126.m4a`, tin nhắn Nhóm 11 và các prompt của Toàn. Thoại 045 đặt trọng tâm vào hành động sau phát hiện (01:46–03:59), ví dụ PCCC để giải thích minh chứng trước–sau (04:23–06:23) và giao diện dễ hiểu cùng các môi trường khác nhau (07:09–09:33). Bản 28/11 đặt câu hỏi về đo lại và phát hiện sai (00:54–01:28), chỉ số và người kiểm định (02:19–03:04), ReAct và demo có hành động (03:32–04:30). Tin nhắn của thầy chốt đồ thị chính, đối chiếu cùng đối tượng và giới hạn 5 phút. Các ca cụ thể, SoA, MFA và bàn giao là cách triển khai trong prompt của Toàn. Tên thiết bị, hệ điều hành và model đối chứng nghe chưa rõ. [Tóm tắt nguồn góp ý](#nguồn-và-cách-hiểu)

| Việc | Mốc đã kiểm | Người xử lý và điều kiện hoàn tất |
| --- | --- | --- |
| Demo và khả năng truy vết | LangGraph chính có vòng `REACT_DECIDE → REACT_OBSERVE → REACT_DECIDE`. Edge mở được cùng lượt A.8.8 từ dấu vết công cụ qua phê duyệt, biên nhận **1.0.0 → 1.1.0**, `REQUEST_REVIEW` và **Cải thiện một phần / REWORK**. Commit bàn giao chứa phần **Tài liệu tham chiếu** đã nghiệm thu. | **Toàn** diễn tập đủ lời nói và thao tác rồi ghi thời lượng và đoạn vướng. Chỉ rút đoạn gây chậm nếu vượt 5 phút. [Kịch bản và bản dự phòng](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) |
| Đánh giá mức đúng theo chuyên gia | Tính lại báo cáo gốc xác nhận A.8.19 **3/3** tình huống trên cùng tài sản và một gói `base-files`, báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Thời gian toàn đồ thị và lệnh `dpkg-query` đo ở hai phạm vi khác nhau. A.8.16 có **hai lượt của cùng một ca** bị chặn vì kết luận trái rubric. **214/216** lượt trên **108** ca và **17/18** mã khớp toàn bộ lượt là đối chiếu với đáp án thiết kế. ZIP chấm mù khớp hash, chưa có phiếu thật và vẫn **0/2**. | **Toàn** gửi riêng ZIP đã khóa của lượt `a8cb2edc…` cho người có chuyên môn chưa xem kết quả Agent. **Người chấm** trả hai kết luận, nguồn viện dẫn, lý do và xác nhận điều kiện chấm. Sau khi kiểm phiếu, nhóm báo mức khớp cấp tiêu chí. Số control đúng/sai theo chuyên gia cần đủ tiêu chí bắt buộc của từng control. [Giao chấm](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| Xác minh `zlib1g` | API cổng 8000 ghi **Chờ xác minh**, **6 tài liệu tham chiếu** và **0 kết luận**. Biên nhận gốc tải được và vẫn ở bộ bằng chứng đã gửi. | **Lê Đoàn Văn Tú** đọc biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` và lưu kết luận xác minh cho đầu việc cập nhật một gói trên container lab bằng tài khoản của mình. [Đầu việc zlib1g](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707) |
| Đóng các điều kiện còn thiếu của A.8.8 | API xác nhận hồ sơ ứng dụng mẫu giữ **REWORK**. Chuỗi thử có bản thu đúng kỳ 04/12, các kỳ 02–03/12 đã lỡ. Bản 04/12 là kiểm kê gói trên container lab với cảnh báo mô phỏng. Tác vụ 05/12 **13:00** (UTC+7) đã `Ready`. Kiểm `Get-VM` cho VM thử vẫn bị từ chối quyền. | **Toàn** kiểm JSON và SHA-256 sau kỳ 05/12, theo dõi kỳ riêng 06/12 **19:15** (UTC+7). **IT/SOC** cung cấp lịch sử quét đúng tài sản và chính sách. **Quản lý lab** xác nhận VM, quyền truy cập, bản vá và phiếu duyệt, rồi thu bộ trước–áp dụng–sau trên cùng VM. [Lịch thu và hồ sơ VM](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md) |
| Nguồn vận hành và SoA | API trả **19/56** có nguồn ngoài preset, **18/56** qua kiểm tra khả năng đọc, **37/56** thiếu nguồn ngoài preset. **56 manifest tiếp nhận trống**, **0** thẩm định hiện hành, **0** quyết định áp dụng. SoA đang dự thảo. | **Nhân sự/ATTT** thay nguồn A.6.2 bằng bản hợp đồng/phụ lục đã ký và được phép dùng. **IT vận hành** nộp sao lưu và khôi phục A.8.13. **SOC** nộp bằng chứng máy thu nhận log A.8.15. **IT quản trị phần mềm** nộp danh mục, phạm vi quyền và hồ sơ thay đổi A.8.19. Người đánh giá thẩm định nguồn, người phụ trách ISMS ghi quyết định áp dụng. [Bàn giao từng chủ nguồn](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md#yêu-cầu-nguồn-ưu-tiên-ngày-0112) |

Thực hiện song song ba việc trước buổi bảo vệ: Toàn bấm giờ, Toàn gửi gói chấm cho người phù hợp và Tú xác minh `zlib1g`. Theo dõi nguồn vận hành và ca VM theo lịch riêng. Chỉ thêm một thiết bị, Lynis/OpenSCAP hoặc mô hình đối chứng khi xác định được phép kiểm tương đương trên cùng đích và có quyền dùng nguồn. Bản rà API và bản chép kiểm lại nằm trong `work/` của thư mục gốc. Dùng lại kết quả nghiệm thu **685 bài Python, 8/8 bài PostgreSQL trên DB thử và ca Edge đạt**.

### Lệnh tái hiện từ thư mục gốc

Mở PowerShell ở thư mục `D:/AI_Agent_ISO27001`. Docker lab, PostgreSQL và Ollama cục bộ cần đang chạy. Runner đọc `.env` của thư mục gốc và tạo DB thử cho mỗi ca. Dùng tên mới cho tệp kết quả.

```powershell
npm.cmd --prefix frontend-react run build
$env:OLLAMA_HOST = 'http://127.0.0.1:11434'
$env:OLLAMA_MODEL = 'qwen2.5:7b'
$suffix = Get-Date -Format yyyyMMdd-HHmmss
& .\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --a88-react-only --a88-react-remediation --output "work/a88-run-$suffix.json"
$env:ISO_TEST_LINUX_LAB = '1'
& .\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --remediation --remediation-only --output "work/linux-run-$suffix.json"
$env:ISO_TEST_A88_NOOP = '1'
& .\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --remediation --remediation-only --output "work/linux-noop-$suffix.json"
Remove-Item Env:ISO_TEST_A88_NOOP, Env:ISO_TEST_LINUX_LAB
```
