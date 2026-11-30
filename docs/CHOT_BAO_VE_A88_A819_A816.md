# Nhóm 11 · Trang kết quả bảo vệ

[Kịch bản 5 phút](#kịch-bản-5-phút) · [Nhật ký tuần 8](../ke_hoach_nhat_ky_tuan/TUAN_08.md)

| Minh chứng | Kết quả và phạm vi |
| --- | --- |
| **A.8.8 · ReAct qua React** | Lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` đọc nguồn đã lưu, chọn hai phép đọc trực tiếp trên container Debian `08b11382ce92` và xuất báo cáo cùng mã lượt. Hai nguồn LIVE có thời điểm, mã tài sản và SHA-256. Kết luận **Chưa đủ bằng chứng** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Đồ thị **19,360 s**, thao tác Edge sau đăng nhập **22,711 s**. [Báo cáo gốc](a8-results/a88-react-ui-acceptance-2911.json) |
| **A.8.8 · Khắc phục và xác minh** | Lượt `17260523-43c4-4b3b-b8da-63e8c7b780ff` nối báo cáo với phát hiện và đầu việc. Công cụ đo **1.0.0 → 1.1.0** trên cùng đích Linux. Agent ghi `REQUEST_REVIEW`. Người xác minh ghi **Cải thiện một phần** và chuyển sang **REWORK**. [Hồ sơ và ba mã truy vết](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) |
| **A.8.19 · Đối chiếu kỹ thuật** | **3/3** tình huống khớp ở phép kiểm một gói `base-files`. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Tham chiếu dùng `dpkg-query` kết hợp so danh mục. Chưa tổng hợp cấp control. [Báo cáo hai bên](a8-results/a819-debian-comparison-2911/comparison.json) |
| **A.8.19 · ReAct qua React** | Lượt Edge `c35d3acc-e41a-42d8-a960-1ab7d1797073`. Qwen2.5:7b chọn đọc danh mục đã khóa rồi chọn đo `base-files` trực tiếp. Phiên bản `12.4+deb12u15` khớp danh mục. Kết quả chỉ áp dụng cho tiêu chí đại diện của một gói. [Báo cáo và trace](a8-results/a819-react-ui-1130.json) |
| **A.8.16 · Cổng rubric** | Hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng đề xuất thiếu bằng chứng. Rubric xác định hai tiêu chí được thử không đạt. Cổng lưu `RubricConclusionMismatch` và để trống kết luận. [Bảng truy vết](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Chấm chuyên gia · Edge A.8.8** | **0/2 tiêu chí có nhãn hợp lệ**, tỷ lệ để trống. ZIP đã xác minh hash, rubric và hai dòng phiếu trống. `Goi-doi-chieu-A88-cung-tai-san-2911.zip` (file local) |
| **Lịch sử nghiên cứu** | **214/216 lượt trên 108 ca** khớp đáp án thiết kế. **AI tham khảo 4/4** thuộc bộ bốn ca A.8.8 khác, với điều kiện Codex đã xem kết quả máy. [Bảng kết quả lịch sử](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |

## A.8.19 · Bảng đã kiểm với báo cáo gốc

Ba ca dùng cùng bản sao Debian `9ba9bb4b1851`. Hash trạng thái gói và OS giữ nguyên qua lượt đo. Đã đối chiếu hash danh mục đã khóa, mã tài sản, phiên bản thực đo, mã nguồn Agent viện dẫn và kết quả của cả hai bên.

| Tình huống | Phiên bản cài | Phiên bản duyệt | Agent / tham chiếu | Toàn đồ thị | Lệnh đọc qua Docker |
| --- | --- | --- | --- | ---: | ---: |
| Được duyệt | `12.4+deb12u15` | `12.4+deb12u15` | Đạt / Đạt | 7,875 s | 0,109 s |
| Ngoài danh mục | `12.4+deb12u15` | `12.4+deb12u14` | Không đạt / Không đạt | 3,094 s | 0,094 s |
| Thiếu danh mục | `12.4+deb12u15` | Thiếu | Chưa đủ bằng chứng / Chưa đủ bằng chứng | 3,078 s | 0,063 s |

Hai cột thời gian đo các đoạn khác nhau. Báo cáo chỉ trình bày thời gian từng bên trong phạm vi đo tương ứng. [Quy tắc ánh xạ và lệnh chạy lại](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md)

## Kịch bản 5 phút

Mở sẵn đợt ABC Lab giả lập dịch vụ phần mềm quy mô nhỏ. Chuẩn bị nguồn đầu của `iso-demo-inventory` từ Linux lab, báo cáo Edge dự phòng, bảng A.8.19 và bảng truy vết A.8.16. Bấm giờ ở câu mở đầu. Giữ đúng mã lượt của màn hình hoặc tệp đang chiếu. [A.8.8 dự phòng](a8-results/a88-week8-final-ui.json) · [A.8.19](a8-results/a819-week8-final-ui.json) · [A.8.16](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md)

### 0:00–0:30 · Mở ca A.8.8

**Thao tác** — Chỉ tài sản Debian trong đợt lab rồi bấm **Agent đánh giá hồ sơ đã thu**.

**Nói** — “Em sẽ trình bày ba việc. Đầu tiên là Agent thu thêm nguồn cho A.8.8. Tiếp theo là kết quả kiểm kê phần mềm A.8.19. Cuối cùng là một ví dụ hệ thống chặn kết luận sai. Ở ca đầu, em sẽ dùng cùng mã lượt để nối thao tác trên màn hình, dấu vết thu nguồn và báo cáo.”

### 0:30–2:15 · Chỉ vòng lặp ReAct và bằng chứng A.8.8

**Thao tác** — Trong lúc chờ, chỉ mã lượt. Khi có kết quả, bấm **Mở báo cáo lượt này**, bung **Nguồn viện dẫn và dấu vết gọi công cụ**, chỉ `live_package_versions`, `live_os_configuration` và một mã nguồn LIVE. Đối chiếu mã lượt trên báo cáo. Nếu đến **1:20** lượt vẫn chưa xong, chuyển ngay sang báo cáo Edge đã lưu và nêu mã của báo cáo đó.

**Hồ sơ nối tiếp** — Mở [lượt giữ lại](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) và chỉ cùng mã lượt ở báo cáo và phát hiện. Mở biên nhận cùng đầu việc, chỉ phép đo 1.0.0 → 1.1.0, đề xuất `REQUEST_REVIEW` và kết luận **Cải thiện một phần** của người xác minh. Phần chưa đủ là bằng chứng quét định kỳ và hồ sơ vá hệ điều hành.

**Nói** — “LangGraph đọc biên nhận đã lưu trước. Từ quan sát đó, Qwen chọn đo phiên bản gói. Sau khi nhận kết quả, mô hình chọn tiếp phép đọc nhận diện hệ điều hành. Danh sách công cụ được backend giới hạn ở mỗi bước. Hai nguồn LIVE cho biết phiên bản hiện tại và tài sản Debian đã đo. Hồ sơ vẫn thiếu lịch sử quét định kỳ và bằng chứng trước–sau của bản vá hệ điều hành trên VM. Vì vậy báo cáo giữ kết luận chưa đủ bằng chứng.”

**Có thể lược nếu quá giờ** — Thao tác tải lại JSON và phần chỉ thời điểm, SHA-256 của nguồn. Giữ hai tên công cụ và lý do kết luận thiếu bằng chứng.

**Nối sang khắc phục** — Trong báo cáo, chỉ nguồn đo riêng của ứng dụng mẫu và bấm **Tạo nháp khắc phục từ lượt này** hoặc **Mở phát hiện của lượt này**. Chỉ mã phát hiện, đầu việc chờ duyệt và đường **Mở lượt ReAct**. Nếu cần minh họa hành động đã duyệt, mở biên nhận ca cũ và nêu rõ chuyển sang một hồ sơ khác. Với phiên bản còn 1.0.0, giữ việc mở. Với 1.1.0 đúng đích, đề nghị chuyển người xác minh. Lượt nối mới chỉ được nghiệm thu đến nháp chờ duyệt. [Hồ sơ xác minh ca đã duyệt](NGHIEM_THU_REACT_A88_LINUX.md)

### 2:15–3:30 · Nêu kết quả A.8.19 ở cấp gói

**Thao tác** — Chỉ bản đo `base-files`, phiên bản `12.4+deb12u15`, rồi đối chiếu phiên bản trong danh mục đã khóa. Chuyển sang bảng ba tình huống ở trên.

**Nói** — “A.8.19 chạy qua cùng nút đánh giá. Agent đọc danh mục rồi đo trực tiếp phiên bản gói. Ở lượt trên Edge, phiên bản đo khớp phiên bản được duyệt. Trong bộ đối chiếu kỹ thuật riêng, kết quả khớp 3 trên 3 tình huống: phiên bản được duyệt, phiên bản ngoài danh mục và thiếu danh mục. Mẫu số này thuộc một phép kiểm gói. Báo cáo vẫn ghi thiếu bằng chứng ở cấp toàn bộ A.8.19.”

**Có thể lược nếu quá giờ** — Bỏ hai chỉ số phụ báo thiếu đúng 1/1 và báo thiếu nhầm 0/2. Giữ kết quả 3/3 cùng phạm vi một gói.

### 3:30–4:30 · Giải thích cổng rubric ở A.8.16

**Thao tác** — Mở bảng truy vết và chỉ ngưỡng `0`, log `delivery=failed`, rồi chỉ `RubricConclusionMismatch`.

**Nói** — “Đây là hai lượt của cùng một ca. Nguồn cho thấy ngưỡng đang là 0 và sự kiện gửi cảnh báo thất bại. Rubric yêu cầu ngưỡng trong khoảng 1 đến 5 và có log gửi thành công, nên hai tiêu chí được thử đều không đạt. Qwen đề xuất thiếu bằng chứng. Cổng rubric phát hiện đề xuất trái với hai dữ kiện, chặn kết luận và lưu lỗi để người đánh giá truy vết.”

**Có thể lược nếu quá giờ** — Bỏ chi tiết lượt xử lý thứ hai. Giữ dữ kiện, quy tắc và lý do chặn.

### 4:30–5:00 · Chốt số liệu và dừng giờ

**Thao tác** — Quay lại bảng kết quả đầu trang. Dừng đồng hồ sau câu cuối.

**Nói** — “Kết quả lịch sử khớp đáp án thiết kế 214 trên 216 lượt. Đối chiếu kỹ thuật A.8.19 khớp 3 trên 3 ở cấp gói. Hai tiêu chí A.8.8 đang chờ nhãn độc lập nên nhóm để trống tỷ lệ khớp chuyên gia. Em xin hết.”

**Ghi sau khi diễn tập** — Ngày: ______ · Thời lượng nói và thao tác: ______ phút ______ giây · Dùng lượt trực tiếp hay báo cáo đã lưu: ______ · Đoạn đã lược: ______. Thời lượng Edge tự động có biên nhận riêng.

Còn chờ phiếu chấm độc lập, bằng chứng quét định kỳ và hồ sơ vá OS trên VM. Kết quả A.8.19 đã đo kỹ thuật bằng Debian. Lynis/OpenSCAP chưa có lượt đo tương đương.

**Hồi quy 29/11:** Lượt Edge `10feae20-5623-41ce-aa40-a4c2c8f3e55b` thu hai nguồn LIVE, mở và tải báo cáo cùng mã lượt. Đồ thị 19,032 giây, thao tác Edge 20,821 giây. [Báo cáo](a8-results/a88-edge-after-a819-2911.json) · [Biên nhận](a8-results/a88-edge-after-a819-receipt-2911.json)

## Nghiệm thu ngày 30/11

- Lượt A.8.19 thành công từ nút **Agent đánh giá hồ sơ đã thu**. Thu nguồn **0,157 s**, đồ thị **16,984 s**, mở và tải báo cáo **0,459 s**, thao tác Edge sau đăng nhập **18,524 s**. Các khoảng đo lồng nhau. Kịch bản 5 phút gồm cả lời trình bày, thời gian Edge chỉ đo thao tác tự động. [Biên nhận](a8-results/a819-react-ui-receipt-1130.json)
- Lượt đầu chọn công cụ chưa được cấp trong bước hiện hành, dừng an toàn và ghi thiếu bằng chứng. Bản sửa giới hạn hướng dẫn theo bước hiện hành và chuyển thông tin danh mục đã khóa cho Qwen. [Trace lần đầu](a8-results/a819-react-ui-first-attempt-1130.json)
- Hồi quy A.8.8 lần đầu chạy đồng thời với A.8.19. Qwen đề nghị một công cụ ngoài danh sách sau phép đo gói, hệ thống chặn. Khi chạy riêng, lượt `5896c5ac-9896-458b-9aa9-600eb5344ca6` thu đủ hai nguồn LIVE và tải đúng báo cáo. Đồ thị **19,937 s**, Edge sau đăng nhập **21,811 s**. Cả hai lần giữ kết luận **Chưa đủ bằng chứng**. [Lần đầu](a8-results/a88-react-regression-first-attempt-1130.json) · [Lần chạy riêng](a8-results/a88-react-regression-1130.json) · [Biên nhận](a8-results/a88-react-regression-receipt-1130.json)
- Năm test fixture kiểm phiên bản khớp, ngoài danh mục, đề xuất trái rubric, thiếu danh mục và chặn sai đợt/sai tài sản. Toàn bộ pytest chạy với bộ phụ thuộc CI đã có: **578 đạt, 8 bỏ qua** vì phiên này thiếu biến kết nối riêng cho nhóm test PostgreSQL. Hai lượt Edge vẫn dùng FastAPI và PostgreSQL thử thật. Frontend lint và build đạt, build có cảnh báo kích thước bundle.
- Đọc trace theo thứ tự `read_configuration` → `live_a819_package` → đề xuất Qwen → cổng kiểm tra phiên bản và viện dẫn. Hai nguồn trong báo cáo gồm danh mục `WEB-f45da753263383b4e54e4edf2ae1720d` và phép đo `LIVE-A819-32da3e23df428d511dd1`.
- Đợt chạy dùng PostgreSQL thử được dọn sau khi tải báo cáo. Mở JSON đã lưu để trình bày ngoại tuyến. Lệnh dưới đây tự tạo đợt mới và mở Edge khi có Docker lab đúng tài sản, PostgreSQL cục bộ, Ollama Qwen2.5:7b và frontend đã build. Dùng tên đầu ra mới mỗi lần.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --headed --output work/a819-edge-demo-new.json
```

- Chấm chuyên gia của lượt Edge A.8.8 gốc vẫn **0/2**. Người chấm nhận ZIP có đúng ba tệp nguồn, rubric, manifest và phiếu trống. SHA-256 `55d7de1b650e43d09367192db87255fbd1fd1b21bad6d60f32da80d69988e844`. Chỉ gửi ZIP, giữ trang kết quả cho buổi trình bày.
- Hai tiêu chí gốc đều thiếu bằng chứng theo kết luận Agent. Các chỉ số khớp chuyên gia, phát hiện thiếu đúng, báo thiếu nhầm và thời gian người chấm chờ phiếu hợp lệ. Bộ bốn ca A.8.8 trước đó có hồ sơ riêng.
- Mốc trao đổi dùng tin nhắn giảng viên để chốt vòng lặp LangGraph chính, đối chiếu cùng đối tượng và demo 5 phút. Hai bản chép Thoại 045 và chieu281126 giúp xác định phần cần trình bày. Tên thiết bị và mô hình đối chứng trong các đoạn nghe chưa rõ vẫn cần xác nhận.
- Toàn thu kỳ kiểm kê **06/12/2026 lúc 19:15 (UTC+7)** theo phạm vi đã xác nhận. Các lượt ngoài lịch giữ riêng với nguồn cảnh báo mô phỏng. Quản lý lab cung cấp VM, mã bản vá và phiếu duyệt trước khi thử vá OS. Khi đủ bằng chứng, Toàn gửi lại và Tú thẩm định. [Hồ sơ REWORK](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- Phạm vi 56 control dùng ma trận hiện hành. 37 control cần nguồn ngoài preset và A.6.2 cần hồ sơ điều khoản lao động có nội dung đọc được từ chủ hồ sơ nhân sự. Các chủ nguồn theo từng control được liệt kê trong gói yêu cầu. Người phụ trách ghi quyết định áp dụng và thẩm định trước khi duyệt SoA. [Nguồn cần bổ sung](YEU_CAU_NGUON_56_HIEN_HANH.md) · [SoA dự thảo](a8-results/soa56-defense-draft-2911.json)

## Ổn định chọn công cụ và tích hợp tuần 8

Sau khi A.8.8 đã đọc biên nhận và đo phiên bản gói, backend xây dựng danh sách còn lại chỉ có `live_os_configuration`. Mảng `tools` gửi cho Qwen dùng chính danh sách đó. Prompt cũ vẫn mô tả `read_configuration`, công cụ đọc hồ sơ lưu ở giai đoạn trước. Lượt lỗi trả đúng tên công cụ ấy, ngoài phạm vi bước hiện hành. Lượt chạy riêng trả đúng `live_os_configuration`. Trace cũ chỉ lưu tên bị chặn. Danh sách đã gửi được tái dựng từ mã tại commit và các công cụ đã chạy. [Trace bị chặn](a8-results/a88-react-regression-first-attempt-1130.json) · [Trace chạy riêng](a8-results/a88-react-regression-1130.json)

Bản cập nhật chỉ mô tả các công cụ còn được phép. Khi Qwen trả sai schema hoặc tên ngoài danh sách, backend từ chối rồi cho chọn lại một lần ở bước đó nếu còn ngân sách 35 giây của vòng thu nguồn. Trace ghi danh sách gửi, số lần thử, lựa chọn và kết quả. Nếu vẫn sai, lượt thu nguồn dừng và chỉ dùng nguồn hợp lệ đã có. Test có mô phỏng lỗi để kiểm cả phục hồi và dừng.

Hai lượt sau sửa chạy tuần tự qua cùng nút React. Mỗi bước chọn đúng ngay lần đầu, nên lần chọn lại được kiểm bằng fixture. Hai báo cáo tải xuống có cùng mã lượt với phản hồi API. Các mã LIVE được viện dẫn và khớp SHA-256. Trạng thái toàn control của cả hai lượt là **Chưa đủ bằng chứng**.

| Ca | Mã lượt | Nguồn LIVE | Đồ thị | Edge sau đăng nhập |
| --- | --- | ---: | ---: | ---: |
| A.8.8 | `4a7fc9cb-5e43-49b8-ac73-72673d63e96d` | 2 | 18,859 s | 20,864 s |
| A.8.19 | `9a303d5b-e558-4225-b17d-2b75a56fb6d9` | 1 và danh mục đã khóa | 17,453 s | 20,018 s |

[A.8.8 và trace](a8-results/a88-week8-final-ui.json) · [Biên nhận A.8.8](a8-results/a88-week8-final-receipt.json) · [A.8.19 và trace](a8-results/a819-week8-final-ui.json) · [Biên nhận A.8.19](a8-results/a819-week8-final-receipt.json)

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a88-react-only --output work/a88-week8-rerun.json
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --output work/a819-week8-rerun.json
```

**Kiểm thử** — `python -m pytest -q --tb=short` đạt **580**, bỏ qua 8 bài phụ thuộc biến DB ở lượt mặc định. Đã chạy riêng `python -m pytest -q --tb=short tests/test_postgres.py` trên container pgvector dùng một lần, cấu hình ba URL `TEST_*_DATABASE_URL`, chạy `python -m compliance_ai.cli configure-db-roles` và `python -m alembic upgrade head` trước test. **8/8 đạt**, container thử đã được dọn. `npm run lint` và `npm run build` đạt, build báo bundle lớn hơn 500 kB.

**Hai commit gốc** — GitHub `main` được kiểm tra ở `64a5feb`. Dải đến `5d302b4` gồm đúng `11b95bd` và `5d302b4`. `main` cục bộ cũng là tổ tiên của mốc này. Từ một cây làm việc sạch hoặc worktree riêng đang giữ nhánh `main`, dùng `git merge --ff-only 5d302b4` để giữ nguyên đúng hai commit đó. Bản ổn định mới nằm tiếp sau hai commit gốc trên `ToanTuan7`. Để tích hợp cả bản ổn định, dùng `git merge --ff-only ToanTuan7` sau khi kiểm tra đầu nhánh và bảo đảm dải commit đúng với bản bàn giao.

## Nối lượt ReAct với nháp khắc phục A.8.8

### Hồ sơ giữ lại để chuyên viên duyệt

**Kết quả sau xác minh, 30/11 lúc 22:04 (UTC+7).** Trên cùng đầu việc bên dưới, chuyên viên `release_admin` duyệt trên Edge. Công cụ Linux chạy qua API, lưu biên nhận `073681892d3809ed` đo `iso-demo-inventory` từ **1.0.0 lên 1.1.0** cùng đích. SHA-256 của bản gốc nguồn sau `WEB-92942e62584127e6f50cd206ea21c177` là `dc37c5319a056919767c9a118fdd76ce3d9f73086619e3499a6f55c712ad612c`. Khi `a88_operator` gắn nguồn và gửi qua giao diện, rubric ghi `REQUEST_REVIEW`. Tài khoản riêng `a88_verifier` ghi **Cải thiện một phần**, chuyển đầu việc sang **REWORK**. Chỉ phiên bản ứng dụng mẫu được kiểm chứng. Còn thiếu quét lỗ hổng định kỳ và hồ sơ vá hệ điều hành. Chưa có thẩm định hiện hành cấp control.

PDF và Excel sau xác minh được xuất qua API từ đợt lab giả lập. Hai tệp chứa ba mã truy vết, ID người duyệt và người xác minh, nguồn trước–sau, phiên bản, trạng thái và kết quả xác minh. ID người duyệt `c9fc5cca-780a-4b80-90e0-4a375b38818e` và ID người xác minh `1870001f-99f2-408d-9d2d-3b1bcf2f261e` là định danh vai trò thử nghiệm. [PDF trước–sau](a8-results/a88-react-remediation-verified-1130.pdf) · [Excel trước–sau](a8-results/a88-react-remediation-verified-1130.xlsx) · [Biên nhận JSON gốc](a8-results/a88-react-remediation-receipt-1130.json)

Các dòng bên dưới ghi mốc tạo nháp và hướng dẫn tái hiện.

DB thử của lượt bên dưới đã được dọn. Ngày 30/11, nhóm chạy lại qua Edge với FastAPI, PostgreSQL cô lập và Qwen2.5:7b, rồi giữ DB của lượt mới để tiếp tục. [Báo cáo và trace đã lưu](a8-results/a88-react-retained-draft-1130.json)

| Khâu | Kết quả |
| --- | --- |
| Lượt ReAct | `17260523-43c4-4b3b-b8da-63e8c7b780ff` |
| Phát hiện | `fc582718-ac39-4cff-ad04-d0d3242bfc89` |
| Đầu việc | `08fff1c9-7d24-49dd-a9b1-86588b443478` · Chờ duyệt |
| Nguồn ban đầu | `WEB-fc467a7ca6c38a6825d905d522a13f01` · Đo `iso-demo-inventory` 1.0.0 trên Linux lab |
| Đã kiểm qua Edge | Chạy Agent, tải báo cáo, tạo nháp và mở lại đúng báo cáo từ phát hiện sau khi tải lại. Đồ thị 21,672 s, từ bấm đánh giá đến tải JSON 23,448 s. |
| Đã kiểm qua API | Tạo lại trả cùng phát hiện, chặn sai đợt, chặn chạy trước duyệt (HTTP 409), kiểm riêng ba tài khoản và xuất PDF/Excel. Hai tệp đã mở lại và đối chiếu ba mã cùng trạng thái nháp. |
| Đã kiểm bằng fixture | Thiếu phép đo yêu cầu bổ sung, còn 1.0.0 giữ việc mở, nguồn hợp lệ ở 1.1.0 đề nghị chuyên viên xác minh. |
| Còn chờ | Phê duyệt thật, thực thi và đo lại trên đúng đích, gửi xác minh và kết luận của người xác minh. |

Để trình bày trong 5 phút, ở phần A.8.8 đi từ báo cáo sang nháp và chỉ nguồn 1.0.0 cùng vai trò duyệt. Dừng ở trạng thái **Chờ duyệt** của lượt này. Nếu minh họa bước đo 1.1.0, mở [biên nhận của ca đã duyệt riêng](NGHIEM_THU_REACT_A88_LINUX.md) và nêu đó là một hồ sơ khác.

**Tiếp tục trên máy lab.** Mở đường dẫn hồ sơ sau. Khi API thử đã dừng, chạy lệnh mở lại từ thư mục repo.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --resume-a88-draft work/a88-react-handoff-1130.json
```

```text
http://127.0.0.1:57628/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=fc582718-ac39-4cff-ad04-d0d3242bfc89&job=17260523-43c4-4b3b-b8da-63e8c7b780ff
```

Tài khoản chuyên viên `release_admin`, người thực hiện `a88_operator` và người xác minh `a88_verifier` thuộc đợt thử. Từ PowerShell trên máy lab, đúng tài khoản Windows đã tạo hồ sơ, đọc mật khẩu cục bộ bằng lệnh sau. Giao quyền truy cập cho đúng người được phân công.

```powershell
$vault = (Get-Content -Raw 'work/iso_acceptance_602f085ec06d/a88-access.dpapi') | ConvertTo-SecureString
([PSCredential]::new('lab', $vault)).GetNetworkCredential().Password | ConvertFrom-Json
```

1. Đăng nhập bằng tài khoản chuyên viên `release_admin` và mở đúng phát hiện. Trong **Tư vấn & khắc phục**, tìm đầu việc **Cập nhật ứng dụng mẫu Linux theo rubric lab**. Kiểm tra nguồn 1.0.0 và đích Linux, nhập **Ghi chú thao tác / căn cứ xác minh** (ít nhất 10 ký tự), chọn **ABC Lab - operator** (`a88_operator`) ở **Người thực hiện**, chọn **Hạn hoàn thành** rồi bấm **Duyệt và giao thực hiện** ngay dưới các ô này.
2. Sau khi được duyệt, người có quyền chạy **Chạy cập nhật ứng dụng mẫu** trên đúng đích. Đọc hai phép đo trong biên nhận rồi dùng **Lưu biên nhận cập nhật vào nguồn A.8.8** nếu khớp đích và ứng dụng.
3. Người thực hiện mở đầu việc, gắn nguồn đo sau, đánh dấu bước đối chiếu, nhập ghi chú và bấm **Gửi xác minh — chưa kết luận đạt** nếu đủ nguồn.
4. Người xác minh mở **Mở tiêu chí và bằng chứng để thẩm định**, đọc biên nhận rồi ghi kết luận của mình. Chỉ ghi phạm vi phiên bản ứng dụng mẫu nếu đó là phần duy nhất được chứng minh. Sau đó xuất lại PDF và Excel.

Bản PDF và Excel mới nhất của nháp lưu trong `work/iso_acceptance_602f085ec06d/verification-20261130-142504/` với tên `a88-before-after.pdf` và `a88-before-after.xlsx`. Lúc 21:25 ngày 30/11 (UTC+7), API trả hồ sơ phiên bản 1, trạng thái **Chờ duyệt** và chưa có sự kiện phê duyệt, nguồn đo sau hay xác minh. Đã mở lại PDF (3 trang) và Excel (8 trang tính) để đối chiếu ba mã, nguồn 1.0.0 và đề xuất cập nhật. Giá trị 1.1.0 trên hai tệp là phiên bản mà rubric yêu cầu. Trên Edge, đã kiểm tra vị trí nút duyệt, mục **ABC Lab - operator** và hai chiều báo cáo ↔ phát hiện sau khi tải lại.

Hồi quy A.8.19 qua Edge đạt với chế độ tự dọn DB mặc định. Kết quả ở `work/a819-retained-runner-regression-1130.json`. Kiểm tra số dòng các bảng chính cho kết quả trước và sau bằng nhau ở cả hai lượt.

### Lượt thử trước đã dọn DB

**Edge, FastAPI, PostgreSQL thử và Qwen2.5:7b thật** — Qua giao diện, thu phép đo Linux của `iso-demo-inventory`, chạy Agent, mở báo cáo và tạo nháp. Bản thu gói và nhận diện Debian được lưu riêng với phép đo ứng dụng 1.0.0. Báo cáo giữ kết luận **Chưa đủ bằng chứng** cho A.8.8. Luật lab phiên bản `a88-sample-version-v1` lập nháp cập nhật ứng dụng. Bản lưu giữ nguồn đã đọc, hash, đích, phiên bản rubric và viện dẫn của mô hình. [Báo cáo, trace và ba mã truy vết](a8-results/a88-react-remediation-link-1130.json)

| Hạng mục | Định danh hoặc kết quả |
| --- | --- |
| Lượt ReAct | `eda376fd-2f7b-412e-9c7c-39a2d8f89936` |
| Phát hiện | `2ed4402d-c2dc-4bd1-babb-554fb5e73b15` |
| Đầu việc | `4690c51e-73ce-443b-9dfd-a2e47a9af19d` · Chờ duyệt |
| Nguồn ứng dụng mẫu | `WEB-d0d139a6c162f015996e392cbbd2e4f6` · 1.0.0 trên đúng đợt Linux |
| Thời gian đã đo | Đồ thị **23,406 s**, **24,810 s** từ bấm đánh giá đến tải báo cáo JSON. Thời lượng thuyết trình gồm lời nói và thao tác vẫn chờ đo. |

Qua Edge đã mở lại từ hai phía sau khi tải lại. Qua API đã thử lặp thao tác tạo nháp, gắn sai đợt và chạy công cụ khi chưa duyệt. Bấm lặp trả lại cùng phát hiện, sai đợt bị từ chối, và chưa duyệt bị chặn HTTP 409. PDF/Excel ở trạng thái nháp xuất qua API và đã đọc lại các mã. Lần thử đầu đo ở đợt mặc định nên báo cáo của đợt Linux không có nguồn ứng dụng. Lần sau mở đúng đợt rồi khóa giao diện trong lúc chuyển đợt. Runner dọn DB thử, bảng chính giữ nguyên số dòng theo kiểm tra.

Hồi quy A.8.19 qua Edge đạt ở lượt `3cda6659-6da2-4a1b-b21f-0557c37df2e1`. Phép đo gói khớp danh mục, toàn control vẫn thiếu bằng chứng. Lượt kiểm thử mặc định đạt 587 test Python, 8 test PostgreSQL chuyên biệt được bỏ qua vì chưa cấp biến test riêng trong lượt này. Hai lượt Edge dùng PostgreSQL thật. 16 test JavaScript, lint và build đạt.

**Bước còn chờ** — Chuyên viên duyệt trên một đợt lab riêng được giữ để tiếp tục. Sau đó mới chạy công cụ đã duyệt, lưu phép đo lại, gửi xác minh và giao người khác thẩm định. Các trường hợp thiếu phép đo, còn 1.0.0 và đạt 1.1.0 đã có kiểm thử theo rubric. Biên nhận cập nhật và kết luận **Cải thiện một phần / REWORK** của ca cũ vẫn dùng riêng. [Hồ sơ ca đã duyệt](NGHIEM_THU_REACT_A88_LINUX.md)

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a88-react-only --a88-react-remediation --output work/a88-react-remediation-new.json
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --output work/a819-react-regression-new.json
```
