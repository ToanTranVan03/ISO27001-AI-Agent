# Tuần 9 — Hoàn thiện thẩm định và hồ sơ bảo vệ

- **Thời gian:** 07–13/12/2026. **Cập nhật:** 13/12/2026, giờ Việt Nam.
- **Trạng thái:** đã bàn giao nguyên mẫu lab trên main; còn đầu vào chuyên gia, nguồn ISO, VM và quyết định nghiệp vụ.
- **Checklist:** **11/15 PASS (73,3%)**, không đổi. Chuyên gia AC06 **0/27**, A.8.8 **0/2**; không tính phiếu Codex/model/vai trò thử thành nhãn chuyên gia.
- **Mốc kỹ thuật mới nhất:** `7579d32`; **1.976 Python đạt**, 8 PostgreSQL skip mặc định nhưng chạy riêng **8/8**; JavaScript **44/44**, Edge/Qwen và đa vai trò thử đạt, lint/build/Ruff/mypy đạt. [CI đúng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49115549305): Ubuntu, Windows và integration đều đạt.

## Việc đã làm và kết quả

### 07/12 — Rà hồ sơ và nguồn đợt chính

- Biên nhận và sáu tài liệu `zlib1g` khớp SHA-256; phiên bản đọc lại `1:1.2.13.dfsg-1+deb12u1`, hồ sơ lúc đó Chờ xác minh.
- Kho tiếp nhận có 56 manifest trống. SoA chính: **19/56** control có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu nguồn, **0** thẩm định hiện hành và **0** quyết định áp dụng.
- [Hồ sơ gói](../docs/archive/A88_DOI_CHIEU_DEBIAN_1201.md) · [Nguồn cần bổ sung](../docs/archive/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md).

### 08/12 — Luồng React, benchmark và SoA lab

- **Bàn giao:** cài sạch tải được báo cáo; đào tạo có hỏi bổ sung, chặn hoàn thành sớm và kiểm tra lại **1/3 → 3/3 ý**. Bàn giao laptop và khôi phục lượt gián đoạn có minh chứng.
- **Khắc phục A.8.8:** sau duyệt mô phỏng, **3/3 ca** đo lại được **1.1.0**; ca công cụ báo thành công nhưng vẫn **1.0.0** không được đóng. Ca chính giữ **Cải thiện một phần / REWORK**.
- **M1–M4:** số gốc **120/120 · 72/120 · 72/120 · 100/120**. Sau sửa, M4 hồi quy **120/120**; bộ mới **27/36 → 35/36**, giữ riêng ca H03. Lỗi H03 tái diễn **0/3** và **0/5** ở các nhóm đã thử; không đổi kết quả lịch sử.
- **AC06:** các nhóm đủ ý/thiếu ý/diễn đạt tương đương đạt **2/2** mỗi nhóm; ba câu mới **3/3**, ba cặp cùng nghĩa nhất quán theo đáp án thiết kế.
- **SoA lab:** A.8.13 khôi phục khớp bản sao; A.8.15 phân biệt có/không có sự kiện tại máy thu; A.8.19 phân biệt gói, danh mục và quyền ghi. VERIFY A.8.19 đạt **8/8** tiêu chí hồi quy; bộ mới Qwen gốc **7/10**, VERIFY mới **10/10**. Không thay quyết định đợt chính.
- [Đào tạo](../docs/archive/NGHIEM_THU_DAO_TAO_A63_A68.md) · [Benchmark](../docs/archive/KIEM_CHUNG_M1_M4_TUAN_09.md) · [H03](../docs/archive/KIEM_TRA_TAI_DIEN_H03_91223.md) · [A.8.13](../docs/archive/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md) · [A.8.15](../docs/archive/NGHIEM_THU_NHAT_KY_A815_1201.md) · [A.8.19](../docs/archive/NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md).

### 09/12 — Môi trường, Qwen thật và Docker trên D

- Khôi phục Python theo lockfile/package nội bộ; sửa runner tạm Windows/Linux và hiển thị tiếng Việt, giữ trace model gốc.
- Qwen thật A.6.1, lượt `2364a196…`: **18,16 giây**, **4 phản hồi Ollama HTTP 200**; JSON tải về khớp mã lượt. Kiểm mốc này: **722 Python**, PostgreSQL riêng **8/8**, JavaScript **20/20**, lint/build và CI đạt.
- Chuyển kho Docker sang `D:\DockerDesktopData\wsl`; kiểm hash VHDX, **7 container / 9 image / 6 volume**, dữ liệu DB/biên nhận và khởi động lại. Chỉ xóa bản dự phòng C sau khi được cho phép.
- Rà đầu vào: hai CSV A.8.8 chỉ là tham khảo; SoA và bốn AC còn mở không đổi. Hoãn diễn tập/bấm giờ theo yêu cầu.
- [Qwen và môi trường](../docs/archive/RA_SOAT_GOP_Y_VA_DEMO_1202.md#cập-nhật-bàn-giao-qwen-thật--09122026) · [Điều kiện nghiệm thu](../docs/ACCEPTANCE.md).

### 10/12 — Phỏng vấn Qwen và nhận phiếu AC06

- React lưu riêng từ khóa, nhận xét Qwen, viện dẫn và thẩm định; trích dẫn sai giữ **HUMAN_REVIEW**.
- Khóa ZIP AC06 v2 **9 câu / 27 ý**, kiểm SHA-256; intake phát hiện thiếu/trùng/sai mã, nhập lại không tăng nhãn và giữ bản gốc.
- Mốc kiểm: **741 Python**, nhóm nhận phiếu **17 bài đạt**, 8 PostgreSQL skip mặc định. Chưa có phiếu thật: AC06 **0/27**, tỷ lệ đồng ý để trống.
- [Luồng phỏng vấn](../docs/archive/NGHIEM_THU_DAO_TAO_A63_A68.md) · [Quy trình nhận phiếu](../docs/archive/CHAM_DOC_LAP_AC06.md).

### 11/12 — Kiểm nghĩa, tích hợp KhoaTuan9 và đối chứng

- **Chấm kỹ thuật:** Codex chấm **27/27 ý AC06**, **2/2 tiêu chí A.8.8** để tham khảo. C06 trích đúng chữ nhưng trái nghĩa giữ HUMAN_REVIEW; ý chưa viện dẫn không suy thành absent. Sáu câu mới có **9/9 ý được kiểm nghĩa hỗ trợ**, cả sáu câu vẫn cần rà.
- **Nhận phiếu:** lab AC06 nhận **27/27**, nhập lại thêm **0**; A.8.8 nhận **2/2 nhãn thử**, cố ý đồng ý **1/2**. Runner chạy được từ source sạch.
- **A.8.13:** ca khôi phục khớp **22 byte** và ca sai khác có mã bản sao riêng; tách hash dữ liệu với hash biên nhận. Docker **4/4** và Edge đạt, truy từ SoA lab về đúng cặp tệp.
- **KhoaTuan9 → main:** tích hợp chọn lọc minh bạch ReAct, lọc chỉ thị giả nhiều dòng, sinh SoA 56 control mô phỏng, fixture A.8.8, preflight VMware/WinRM và kiểm hash bản lưu. Không lấy kết luận zlib CLOSED hoặc số liệu thiếu artifact làm kết quả chính thức.
- **ReAct:** hai lượt `21fe76c8…` / `2f5af8fe…` cùng SHA `d907ca3`: mặc định đọc **3/3** trước VERIFY; lượt có hướng dẫn dừng sớm đọc **1 trước + 1 sau VERIFY**, có nguồn mới nhưng vẫn Chưa đủ bằng chứng.
- **Đối chứng:** GNU Find/Agent khớp **2/2** trạng thái quyền ghi trên cùng tài sản/tài khoản, chỉ trong thư mục đã thử. Model thứ hai `gpt-6.2-astra` chấm mù từ ZIP khóa: AC06 khớp từ khóa **27/27**, Qwen **18/19** ý so được; tám ý chưa viện dẫn giữ riêng. A.8.8 khớp Qwen đầu **1/2**, sau VERIFY **2/2**. Không thay nhãn chuyên gia hoặc tự gọi model cao cấp hơn.
- **Chốt mốc `19b9415`:** **854 Python**, nhóm liên quan **61/61**, CI đạt. Bản lưu sáu trang/17 payload khớp hash; video dự phòng **4 phút 54,36 giây**. Mẫu rà 16 yêu cầu: 12 đầy đủ, ba một phần, một chưa đạt; không quy thành điểm môn học.
- [Tích hợp nhánh](../docs/archive/TICH_HOP_KHOA_TUAN9.md) · [Hai trace](../docs/defense/a88-react-archive.html) · [GNU Find](../docs/archive/DOI_CHIEU_QUYEN_GHI_LINUX_1211.md) · [Chấm mù model](../docs/archive/DOI_CHIEU_MODEL_CHAM_MU_1211.md) · [Bắt đầu bảo vệ](../docs/defense/start.html).

### 12/12 — Mở rộng nguồn 56 mã và QA

- **Nguồn/Agent:** reader giữ tọa độ và hash, ghép nguồn theo người/tài sản; 56 mã có adapter trong các cấu trúc hỗ trợ, **113 tiêu chí catalog / 112 checks trường**. Đây không phải 56 probe hay kiểm toán toàn văn ISO.
- **Thực chạy:** smoke **55/56**, giữ bốn lượt degraded; nhân sự lần đầu **18/21** qua mapper, **19/21** nếu chỉ so nhãn. A.6.8 kiểm mới **3/3**; A.7 ngoài A.7.2 **39/39**; A.8 ngoài A.8.13 **99/99**, 295 HTTP 200, một degraded. Kiểm mới A.8.19/A.8.21 **6/6**, A.6.2 sau sửa **3/3**. Không đổi các kết quả lần đầu.
- **Ba chu trình lab:** A.6.3 bổ sung chứng từ **47 → 50** hồ sơ, có đề DOCX và 150 dòng bài làm; A.7.2 kiểm quyền/nhật ký; A.8.13 khôi phục bytes khớp hash. Đến xác minh thử CLOSED và SoA truy nguồn; vẫn chỉ **18 control có probe đại diện**.
- **Sản phẩm:** OCR cục bộ giữ trang/vị trí/confidence; mapping bảng ngoài mẫu có người xác nhận; dashboard tám trạng thái, nguồn cũ cần đánh giá lại, kiểm màn hình 390/768/1366. Source sạch chạy Qwen thật, tải JSON; hai retry chỉ lưu một lượt. Mốc `a8a179c`: **1.363 Python**, PostgreSQL riêng **8/8**, JavaScript **36/36**, sáu nhóm Edge đạt.
- **AC06:** kiểm 10 nhóm tình huống, 30 câu cơ bản và 21 câu sai/mâu thuẫn, hỏi bổ sung tối đa ba lượt; chưa thay phiếu chuyên gia.
- **Thu nguồn:** giữ bộ v2 **43/45**; hồi quy sau index/guard **45/45**, nhận thiếu đúng **30/30**. Bộ mới tám ca × hai lượt trước/sau cùng **16/16**; model call **48 → 27**, trung vị **9,182150 → 4,546240 giây**. Adapter bộ nhớ, chưa đo I/O lab hoặc chứng minh vượt baseline tuyến tính.
- **QA nền `4dafa36`:** **1.375 Python**, PostgreSQL riêng **8/8**, JavaScript **36/36**, lint/build/Ruff/mypy đạt. Edge kiểm **56/56 đường hồ sơ, 112 lượt đánh giá**; **116/116** thao tác API bảo vệ từ chối danh tính sai, chín đường công khai đúng thiết kế. Kiểm mất model, API gián đoạn, reload/retry, nộp trùng/lô lỗi và báo cáo. Kiểm kê 125 route, 51 component, 219 khai báo nút; chưa kiểm mọi tổ hợp nút × vai trò.
- [Bản đồ 56 mã](../docs/CONTROL_56_DELIVERY_1212.md) · [Ba chu trình](../docs/archive/OPERATIONAL_SOURCE_LOOPS_1212.md) · [Bàn giao sản phẩm](../docs/archive/BAN_GIAO_SAN_PHAM_1212.md) · [AC06](../docs/archive/AC06_10_NHOM_TINH_HUONG.md) · [Thực nghiệm](../docs/EXPERIMENT.md) · [QA](../docs/archive/QA_PRE_DEFENSE_FINAL.md).

### 13/12 — Bàn giao chính thức và xử lý zlib1g

- **Sau tổng kiểm định:** tìm đúng DB thử của demo cũ (dữ liệu còn, server57631 đã tắt); sửa đường khởi động8002 và tạo lượt lab mới, giữ8001/DB chính. Sửa planner không ẩn nguồn ứng dụng chưa đọc; runner dùng bản lưu/hash trong repo, giữ nhãn mô phỏng và log thất bại. Edge/Qwen `9fbc6952…`: **3 HTTP200,3,547 giây**; duyệt/giao bằng vai trò thử, cập nhật **1.0.0→1.1.0**, đo lại, nộp nguồn và xác minh **REWORK**. JSON/PDF4 trang/Excel11 sheet khớp; reload và tải bản gốc đúng hash. Kiểm **1.976 Python, PG riêng8/8, JavaScript44/44**, lint/build/Ruff/mypy và manifest đạt. Bổ sung hướng dẫn5/10 phút, dự phòng và giới hạn học thuật; chưa bấm giờ Toàn, không đổi11/15 hoặc hồ sơ zlib1g CLOSED. [Bàn giao và bằng chứng](../docs/archive/BAN_GIAO_BAO_VE_1213.md).
- **Chốt bàn giao buổi tối:** 5 commit riêng từ `53a83bc` đến `7579d32`, CI từng SHA đều đạt. Giữ nhãn nguồn đầu mô phỏng, log lần lỗi và biên nhận lịch sử; chỉ công bố con trỏ demo khi lượt thử đạt. Hướng dẫn ghi rõ container/image được phép, phân biệt AI với luật và giới hạn đối chứng; không tuyên bố ReAct hơn tuyến tính hoặc 56 control đã được kiểm toán đầy đủ. [Trace/hash kết quả](../docs/a8-results/a88-defense-recovery-1213.json). Chuẩn bị [nhật ký tuần 10](TUAN_10.md), chưa ghi kết quả tương lai.

- **QA/source:** chốt `511f9c4` với 21 tệp, manifest và CI đạt; **53 nhóm: 49 PASS, 1 PARTIAL, 3 BLOCKED**. Mốc kiểm 1.378 Python, PostgreSQL riêng 8/8, JavaScript 36/36. Fast-forward main, giữ nhánh QA, không đổi checklist.
- **Sửa nghiệp vụ:** xử lý biên nhận mâu thuẫn A.6.5, thời điểm sàng lọc A.6.1 và ngữ cảnh phỏng vấn nhiều lượt; sửa kiểm checkpoint đúng VM/GUID, chuẩn bị Excel trống từ ZIP khóa. Script ngoài **3/8 → 8/8**, luật hồ sơ **392/392**, ràng buộc **448/448**; sáu ca HR, 18 báo cáo và 18 HTTP 200. Kiểm mốc sửa **1.886 Python**, PostgreSQL **8/8**, JavaScript **36/36**; tích hợp đủ 10 commit đến `9aaf6be`, chốt main `2af3393`.
- **Khảo sát chỉ đọc:** chín thư mục backup/patch có **98 tệp / 1,704699 MB**; chưa thấy phụ thuộc trong phạm vi rà, không xóa gì. Máy Windows 10 Pro, i5-14400F, RAM 16 GB, có Hyper-V/WSL2/Docker nhưng thiếu quyền/VM phù hợp; chỉ lập phương án AC11, không cài hoặc đổi host. Checkpoint mock không thay thực thi LAB/khôi phục thật.
- **Hồ sơ cũ/kế nhiệm:** bổ sung rà rubric/snapshot, kế nhiệm chống trùng, phạm vi xác minh riêng một gói và kiểm bản gốc khi nộp lại. Giữ lịch sử/nguồn cũ; xác minh hành động không tự đổi A.8.8 hoặc SoA.
- **Đa vai trò thử:** trên DB cô lập đã duyệt, giao, nộp lại nguồn, xác minh và đóng CLOSED; người thực hiện/thành viên không được giao bị chặn tự xác minh. **1/1 Edge đạt**, PDF/Excel khớp mã hồ sơ, hành động, nguồn và trạng thái. DB thử đã dọn; không tính thành quyết định của người thật.
- **Nút duyệt:** đọc DOM/state, không tái hiện kế nhiệm tự stale. Khi điền đủ người thực hiện, hạn và ghi chú, nút bật; chưa đủ căn cứ xác định trường thiếu trong tab cũ. Bổ sung lý do tiếng Việt cạnh nút bị khóa và tên truy cập rõ ràng cho ô chọn người. Kiểm **128 tổ hợp guard** không đổi cổng bảo vệ; commit `2be4099`, CI đạt.
- **Zlib1g thật:** Tú trả hồ sơ **13:59:39**; lập đúng một kế nhiệm. Hệ thống ghi nhận Toàn duyệt **14:31:18**, giao Toàn, hạn **16/12**, không có Tú trong người phối hợp. Codex thao tác theo ủy quyền: bắt đầu, kiểm sáu tài liệu/hash, nộp lại **hai nguồn**, hoàn thành **3/3** bước và gửi xác minh lúc **14:45:46**. Sau khi gửi, kế nhiệm ở **AWAITING_VERIFICATION**, token khớp snapshot; kết quả xác minh được bổ sung bên dưới. Không nâng lại gói; phiên bản đối chiếu **`1:1.2.13.dfsg-1` → `1:1.2.13.dfsg-1+deb12u1`** trên cùng container `08b11382ce92`.
- **Phạm vi/thời hạn:** biên nhận thực hiện là lịch sử 01/12; bản đọc độc lập mới lúc **12:48:31 ngày 13/12**, SHA-256 và năm JSON Pointer khớp hợp đồng. Tuổi đo đã duyệt **86.400 giây**, hết hạn khoảng **12:48:31 ngày 14/12**, khác hạn công việc 16/12; không sửa ngày/hash để kéo dài. Chỉ một gói trên container lab, không đóng toàn A.8.8.
- **Chốt zlib1g lúc 17:46:** tài khoản Tú lưu `accepted` lúc **17:45:58**, đóng **CLOSED lúc 17:46:44**. Đã kiểm chỉ đọc API/PostgreSQL/Edge sau reload; **hai nguồn + sáu tham chiếu, 8/8 hash khớp**, scope/thời gian và PDF/Excel/JSON đúng bản ghi. Bộ minh chứng riêng giữ trong `work/`; Git chỉ có tóm tắt phù hợp. Đây là danh tính tài khoản hệ thống, không thay nhãn chuyên gia. **Hoàn tất mục xác minh zlib1g; còn 7 việc**, không đóng toàn A.8.8/REWORK hoặc nâng AC. [Kết quả và phạm vi](../docs/archive/ZLIB1G_CLOSED_1213.md).
- **AC11 trước VM:** nối contract LAB, gate/hash/expiry, ledger PostgreSQL, React, đo lại/xác minh/phục hồi và PDF/Excel/JSON qua transport giả. Edge đo **900→300→900 giây**, hai yêu cầu đồng thời chỉ một EXECUTE;4 route chặn401, sai đợt403. Adapter Windows typed tắt mặc định,6/6 test port giả; chưa kết nối Windows. Python **1.954 đạt/8 PGskip**, PG riêng **8/8**, JavaScript **43/43**,392 luật/448 ràng buộc/8 độc lập và lint/build/Ruff/mypy đạt. Hai hồ sơ zlib1g giữ nguyên. **AC11 vẫn BLOCKED**, checklist11/15 và còn7 việc; [biên bản](../docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md), [điều kiện lab](../docs/archive/AC11_HUONG_DAN_QUAN_LY_LAB.md).
- **AC11 registry v2:** bỏ gắn cứng MockTransport trong API; đã nối WindowsTransport qua WindowsPort giả, khóa cấu hình phía server và profile cùng VM/GUID/SID/checkpoint. Edge kiểm ca đạt và **12/12 ca lỗi**; hồ sơ cũ vẫn xuất khi driver tắt, không đổi hash. **1.971 Python/8 PGskip**, PG riêng **8/8**, JavaScript **44/44**, nhóm AC11+export **66/66**, lint/build/Ruff/mypy và archive đạt. Chỉ tài khoản/nguồn thử, không dùng credential Windows thật, không sửa vận hành/zlib1g. AC11 vẫn BLOCKED, **11/15 PASS và7 việc**; còn concrete WinRM/Hyper-V port và nghiệm thu VM thật. [Chi tiết v2](../docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md).
- **Kiểm cuối và dừng bài:** **1.915 Python**, 8 PostgreSQL skip mặc định nhưng riêng **8/8**, JavaScript **40/40**, Edge khắc phục **1/1**, lint/build/Ruff/mypy và CI đạt. PDF/Excel gửi xác minh khớp PostgreSQL. Đã dừng API 8000/8001, Ollama, hai container và cửa sổ tự động hóa theo yêu cầu; giữ dữ liệu và kết quả lịch sử. Sau đó đã mở lại cổng8001, DB/lab/Ollama theo yêu cầu; ứng dụng đang chạy khi kiểm CLOSED.
- [QA chính thức](../docs/qa-pre-defense-final/README.md) · [Nghiệp vụ](../docs/archive/FINAL_BUSINESS_VALIDATION_1213.md) · [Ma trận 56 mã](../docs/archive/FINAL_BUSINESS_56_CONTROL_MATRIX_1213.md) · [Kế nhiệm/phạm vi và nút duyệt](../docs/archive/REMEDIATION_REVISION_1213.md) · [Gói và biên nhận](../docs/archive/A88_DOI_CHIEU_DEBIAN_1201.md).

## Theo dõi công việc tuần 9

### Đã chốt kỹ thuật

- [x] Adapter nguồn/báo cáo cho 56 mã trong phạm vi cấu trúc nghiên cứu được hỗ trợ; Qwen và Edge theo các nhóm đã nghiệm thu.
- [x] Ba chu trình khắc phục A.6.3/A.7.2/A.8.13 bằng vai trò thử, giữ riêng đợt chính.
- [x] OCR, mapping, dashboard, nguồn cũ và cài/chạy từ source sạch.
- [x] Hồi quy guard thu nguồn, chốt QA và tích hợp main; giữ giới hạn phép thử.
- [x] Sửa nghiệp vụ HR/phỏng vấn, chuẩn bị phiếu Excel và kiểm hồi quy.
- [x] Quy trình kế nhiệm/phạm vi riêng; nghiệm thu đa vai trò và hiển thị lý do khóa nút.
- [x] Khảo sát backup/AC11 chỉ đọc; chưa xóa dữ liệu hoặc thực thi VM.
- [x] **AC11 trước VM:** registry/WindowsTransport qua port giả, kiểm lỗi và xuất báo cáo; hoàn thành phần thử đã nêu, không thay mục nghiệm thu VM thật bên dưới. [Minh chứng](../docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md).
- [x] **Demo A.8.8 sau kiểm định:** khôi phục đường mở ổn định, sửa lựa chọn công cụ đọc nguồn, nghiệm thu Qwen và duyệt–đo lại–xác minh thử trên DB cô lập. [Kết quả](../docs/a8-results/a88-defense-recovery-1213.json).
- [x] **Bàn giao bảo vệ:** hướng dẫn khởi động, vai trò, kịch bản5/10 phút, dự phòng và bộ xuất kiểm hash; commit/push và CI đạt. Không tính là Toàn đã diễn tập. [Hướng dẫn](../docs/archive/BAN_GIAO_BAO_VE_1213.md).

- [x] **Zlib1g:** đã đối chiếu tài khoản verifier ghi nhận accepted/CLOSED và xuất bộ minh chứng riêng; chỉ một gói lab, không phải nhãn chuyên gia. [Nghiệm thu](../docs/archive/ZLIB1G_CLOSED_1213.md).

### Còn 7 việc — không đánh dấu bằng kết quả mô phỏng

- [ ] **AC03:** cần quyền nội dung ISO và bản rà ánh xạ có phiên bản; metadata/rubric nghiên cứu chưa thay thế. [Hồ sơ nguồn](../docs/archive/AC03_NGUON_CONG_KHAI_1211.md).
- [ ] **AC11:** đã nối registry/WindowsTransport qua port giả trong luồng chính, kiểm12 ca lỗi và xuất báo cáo; còn concrete port Windows, VM/snapshot/allowlist/quyền/phê duyệt và nghiệm thu thực thi thật. [Đặc tả](../docs/archive/CODEX_BUILD_SPEC.md#11-hybrid-lab-setup-and-demonstration) · [Kết quả mới và điều kiện](../docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md).
- [ ] **AC06:** luồng phỏng vấn/Qwen/intake có sẵn; chuyên gia vẫn **0/27**, tỷ lệ đồng ý để trống. [Nhận phiếu](../docs/archive/CHAM_DOC_LAP_AC06.md).
- [ ] **AC13/A.8.8 độc lập:** gói khóa/phiếu trống/intake đã kiểm; chuyên gia thật **0/2**, hai phiếu cũ chỉ tham khảo. [Quy trình](../docs/archive/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md).
- [ ] **A.8.8 REWORK:** cần chính sách/lịch sử quét đúng phạm vi và hồ sơ vá trên cùng VM được cấp quyền; bản kiểm kê 06/12 chỉ là gói Debian lab với cảnh báo mô phỏng. [Nguồn còn thiếu](../docs/archive/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md).
- [ ] **SoA chính:** vẫn **19/56** có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu; **0** thẩm định hiện hành và **0** quyết định áp dụng. Cần hồ sơ vận hành A.6.2/A.8.13/A.8.15/A.8.19 và quyết định đúng vai trò. [Đầu vào](../docs/archive/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md).
- [ ] **Diễn tập:** tiếp tục hoãn bấm giờ lời nói và thao tác của Toàn; giữ video dự phòng, không tự điền thời lượng. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút).

## Đồng bộ GitHub

Mỗi ngày một dòng, giờ Việt Nam; khung buổi tóm tắt nhiều lượt, không phải thời gian làm liên tục. Phiếu cá nhân, thông tin đăng nhập, JSON/log vận hành và artifact trong `work/` giữ cục bộ. [GitHub Activity](https://github.com/ToanTranVan03/ISO27001-AI-Agent/activity).

| Ngày | Khung giờ / buổi | Nhánh | Nội dung đồng bộ |
| --- | --- | --- | --- |
| 08/12 | 08h–12h; 19h–22h | main | Cài sạch/CI, React, khắc phục, benchmark và SoA lab. [Mã](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/9c68acc...61f690d) · [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48075556195) |
| 09/12 | 20h–23h | main | Môi trường, runner, Qwen thật và hồ sơ bảo vệ. [Mã](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/00df53b...7f84ca4) · [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48336222556) |
| 10/12 | Trong ngày | main | Phỏng vấn Qwen, gói AC06 v2 và nhận phiếu; chưa đủ căn cứ chốt giờ push. |
| 11/12 | Sáng–trưa; chiều–tối | main; KhoaTuan9 | Main: kiểm nghĩa/nhận phiếu, A.8.13, tích hợp chọn lọc nhánh Khoa, ReAct và đối chứng. Lượt Khoa ghi theo thông tin Toàn, chưa xác minh giờ/tài khoản. [Mã main](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/2d94963...19b9415) · [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48800922996) |
| 12/12 | 08h–22h; Khoa 12h58 | main; KhoaTuan9 | Main: nguồn 56 mã, OCR/mapping, ba chu trình, cài sạch và guard. Event ghi `Gera-YCYC` push KhoaTuan9 `42aad77` lúc 12h58; không đồng nghĩa toàn nhánh đã merge. [Mã main](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/9f12b9f...4dafa36) · [CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48990975827) · [Mã Khoa](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/42aad773246cf60b68c9a9cbcf04c5965e020a76) |
| 13/12 | Trong ngày; bổ sung buổi tối | main; qa/pre-defense-final; fix/final-business-validation | Gộp QA/nghiệp vụ, chốt zlib1g CLOSED, AC11 trước VM và demo Qwen; bổ sung bàn giao, nhật ký9/10. Giữ nhánh cũ; dữ liệu riêng không lên Git. [Mã demo](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/00d7213...7579d32) · [CI demo đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49115549305) · [Lịch sử main](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commits/main) |
