# Hồ sơ bảo vệ · AI Agent đánh giá tuân thủ ISO/IEC 27001:2022

**Dùng khi trình bày** · [Một trang kết quả A.8](../verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) · [216 lượt trước–sau](../../a8-results/replay-2811-before-after.csv) · [Manifest](../../a8-results/replay-2811-manifest.json) · [Video tuần 7](../../../work/bao-cao-giang-vien-video/Bao-cao-tuan-7-ISO27001.mp4). Video là tư liệu minh họa từ tuần 7. Các mã phát hiện bên dưới lấy từ đúng hai biên nhận Edge của ca thử mới hơn.

**Gửi người chấm** · Chỉ gửi [ZIP chấm mù 4 ca A.8.8](../../../work/Goi-cham-mu-4-ca-A88-2811.zip) và tin nhắn cuối tài liệu này. Mở `Mo-cac-ca-cham.html`, đối chiếu mã ca, hash nguồn và rubric trong `manifest-review.json`, rồi điền `phieu-cham.csv`. Gói bao gồm bốn ca ABC-C01 đến ABC-C04.

**Khi thầy hỏi về “React/ReAct”** · Trên giao diện React, ca khắc phục A.8.8 chọn bước tiếp theo theo rubric và phép đo. Chuyên viên duyệt thực thi và xác minh. Phần thử nghiệm ReAct chạy riêng, cho Qwen yêu cầu một công cụ đọc rồi chọn bước sau khi nhận quan sát. Trình bày kèm minh chứng và giới hạn của hai luồng. [Đối chiếu góp ý và nhật ký chạy](../verification/DOI_CHIEU_REACT_GOP_Y_2811.md)

## Trạng thái bàn giao ngày 29/11

| Hạng mục | Minh chứng đã có và việc còn chờ |
| --- | --- |
| Chấm độc lập | Gói nguồn đã kiểm đủ bốn ca. **0/4** có nhãn hợp lệ, tỷ lệ để trống. Điều phối viên gửi ZIP trước khi người chấm xem kết quả và xác nhận tư cách, mức hỗ trợ, hash và viện dẫn khi nhận lại. [Gói chấm và điều kiện](CHOT_BON_DAU_VAO_BAO_VE_A8.md#1-chấm-độc-lập) |
| Xác minh A.8.8 | Công cụ ghi ứng dụng mẫu 1.0.0 → 1.1.0. ReAct chọn `REQUEST_REVIEW`. Lê Đoàn Văn Tú xác minh **Cải thiện một phần**, còn thiếu hồ sơ quét lỗ hổng định kỳ và vá hệ điều hành. [Đầu việc, biên nhận và báo cáo trước–sau](../verification/NGHIEM_THU_REACT_A88_LINUX.md#bàn-giao-xác-minh-nghiệp-vụ) |
| Model đối chứng | Runner có sẵn. Nhóm hoặc giảng viên cần xác nhận tên/tag và quyền dùng bốn nguồn đã khóa. Sau đó ghi digest và so từng ca. [Lệnh](CHOT_BON_DAU_VAO_BAO_VE_A8.md#2-mô-hình-đối-chiếu) |
| Ca vá hệ điều hành | Chờ xác định thiết bị, mã bản vá, VM cô lập và quyền thực thi. Người vận hành bàn giao nguồn trước, biên nhận và phép đo mới sau; chuyên viên kiểm theo cùng đối tượng. [Checklist](../development/NOP_BANG_CHUNG_BAN_VA_A88.md) |
| Phạm vi 56 control | Rà trực tiếp đợt chính. 37 thiếu nguồn, A.6.2 cần thay, 56 dòng chờ quyết định áp dụng và chưa thẩm định hiện hành. Người phụ trách thu theo từng dòng rồi tái đánh giá trên nguồn mới và trình duyệt SoA. [Ma trận và phiếu thu](../development/PHIEU_THU_NGUON_38_2911.md) |

Số liệu bảo vệ giữ ba nhóm riêng. **214/216 lượt trên 108 ca** khớp đáp án thiết kế. **Luật–Qwen 4/4, Codex–luật 4/4 và Codex–Qwen 4/4** trên bốn ca A.8.8. Codex đã xem kết quả máy và được ghi nhận là đối chiếu AI tham khảo. Chỉ số chấm độc lập vẫn để trống. [Bảng từng ca và lỗi A.8.16](../verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md)

Đồ thị đánh giá chung chạy tuần tự. Khi trình bày cần phân biệt luồng đó với ReAct chỉ đọc qua CLI của A.8.8. Ví dụ bổ sung có thể mở [MFA A.8.5](DEMO_MFA_LAB.md) hoặc [bàn giao laptop A.6.5](../../NGHIEM_THU_BAN_GIAO_A65.md).

## Kịch bản demo 6 phút

Dùng đợt **ABC Linux Lab – ReAct A88 acceptance 2911**, mã `781f9732-aab8-46ec-9399-d2f51d201d9e`. Mở [phát hiện A.8.8](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e) rồi vào **Tư vấn & khắc phục** và tìm đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d`.

| Thời gian | Màn hình, vai trò và thao tác |
| --- | --- |
| 0:00–0:45 | **Trần Văn Toàn · chuyên viên tư vấn**. Chỉ mã phát hiện, nguồn ban đầu `WEB-5db99a2b419b66f9970136c434415a03`, ứng dụng `iso-demo-inventory` phiên bản 1.0.0 và rubric lab yêu cầu 1.1.0. |
| 0:45–2:15 | **Toàn · người duyệt và thực hiện trong lab**. Mở lịch sử duyệt và [biên nhận đã lưu](../../../work/a88-approved-receipt-2911.json). Chỉ `binding.environment_id`, `before.version`, `after.version` và trạng thái chạy. Cùng đích Linux, phiên bản 1.0.0 → 1.1.0. |
| 2:15–3:15 | **CLI · nhật ký lần chạy thật đã lưu**. Mở [phép đo 1.0.0](../../../work/a88-react-v3-live-2911.json) và [phép đo 1.1.0](../../../work/a88-approved-after-2911.json). Chỉ `display_explanation`, `model_proposal` và `decision`: lần dưới ngưỡng chọn `KEEP_OPEN`, lần dùng biên nhận sau chọn `REQUEST_REVIEW`. CLI chỉ đọc và đề xuất. |
| 3:15–4:30 | **Lê Đoàn Văn Tú · người xác minh**. Chỉ lịch sử xác minh hoặc mở [PDF](../../../work/a88-bao-cao-sau-xac-minh-2911.pdf) và [Excel](../../../work/a88-bao-cao-sau-xac-minh-2911.xlsx). Nguồn sau `WEB-2c408716b50408e37e611a04b666634a`. Tú ghi **Cải thiện một phần**. Đầu việc về **REWORK** vì còn thiếu hồ sơ quét định kỳ và vá OS. |
| 4:30–5:20 | Mở [truy vết A.8.16](../verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md). Chỉ hai lượt 03 và 07 của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng kết luận thiếu bằng chứng. Cổng ghi `RubricConclusionMismatch` và để trống kết luận. |
| 5:20–6:00 | Mở [một trang trình bày](TOM_TAT_BAO_VE_A88_REWORK.md). Đọc riêng ba nhóm số liệu và hai đầu vào còn chờ. |

[Hai nhánh kiểm thử Edge đã lưu](../verification/NGHIEM_THU_LIEN_KET_BAN_THU_A8.md) dùng khi được hỏi về nguồn thiếu hoặc phiên bản đo lại vẫn 1.0.0. Các ca Edge dùng mã phát hiện riêng.

### Khởi động và phương án dự phòng

Từ thư mục gốc, nếu API trên cổng 8001 chưa chạy, mở Docker Desktop rồi chạy các lệnh dưới đây. Dùng cấu hình kết nối PostgreSQL hiện có trong `.env`. [Hướng dẫn môi trường](../../../CHAY_LOCAL.md).

```powershell
docker compose -f docker-compose.enterprise-lab.yml up -d postgres
docker compose -f docker-compose.a8.yml up -d
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Nếu thiếu Docker, Ollama hoặc quyền vào màn hình, trình bày theo thứ tự từ tệp đã lưu: **biên nhận JSON → hai nhật ký CLI → PDF/Excel → truy vết A.8.16 → trang tóm tắt**. Mở sẵn các tệp trong các tab. Nhánh dự phòng dùng số liệu từ lần chạy gốc và có thể trình bày khi API tắt.

## Chuẩn bị chạy lại

- Chuẩn bị [môi trường cục bộ](../../../CHAY_LOCAL.md), PostgreSQL, Docker Desktop với ảnh Linux lab đã có, Ollama cục bộ có `qwen2.5:7b`, Edge và dependency frontend. Runner tạo `release_admin` cho chuyên viên và `remediation_operator` cho người thực hiện. Tài khoản bổ sung `remediation_helper` dùng kiểm quyền. Mật khẩu thử do runner sinh. Database và các tài khoản này được dọn sau mỗi lượt, nên UUID lưu ở trên dùng để tra **biên nhận**, còn lượt chạy mới có UUID mới.
- Từ thư mục gốc, dùng lệnh dưới đây để thấy Edge thao tác. Hai lượt có mã phát hiện riêng. Trong mỗi lượt, giữ cùng mã từ nguồn đầu đến quyết định sau đo. Chỉ chạy trên lab cô lập.

```powershell
npm --prefix frontend-react run build
$env:ISO_TEST_LINUX_LAB='1'
Remove-Item Env:ISO_TEST_A88_NOOP -ErrorAction SilentlyContinue
$run="from dotenv import load_dotenv; load_dotenv('.env'); from run_isolated_acceptance import main; main()"
.venv\Scripts\python.exe -c $run --execute --headed --remediation --remediation-only --output work/a88-bao-ve-xac-minh-moi.json
$env:ISO_TEST_A88_NOOP='1'
.venv\Scripts\python.exe -c $run --execute --headed --remediation --remediation-only --output work/a88-bao-ve-giu-mo-moi.json
Remove-Item Env:ISO_TEST_A88_NOOP
```

Đợt này kiểm lại đường dẫn, nội dung các biên nhận, tính toàn vẹn gói chấm và tham số runner. Ba tình huống A.8.8 và kiểm thử nộp nhãn được trích từ biên nhận Edge/API đã lưu. [Biên nhận nộp nhãn thử](../../../work/a8-cham-mu-nop-2911.json)

## Khi nhận phiếu chấm

Lần rà gần nhất chỉ tìm thấy hai bản phiếu mẫu còn trống. Cả bốn ca ABC-C01 đến ABC-C04 vẫn chờ bản nộp có kết luận, viện dẫn và lý do. Đã đối chiếu mã ca, hash nguồn và rubric của bốn kết quả máy lưu từ trước. [Bảng điều phối chờ phiếu](../../../work/doi-chieu-a88-cho-phieu.csv) chứa kết quả máy và dùng sau khi khóa nhãn.

1. Lưu nguyên phiếu và xác nhận người chấm đủ chuyên môn, tự chấm và chưa xem kết quả trước khi nộp. Chạy lệnh kiểm phiếu bên dưới. Chỉ đối chiếu khi đủ bốn mã ca, đúng hash gói, hợp lệ về kết luận, nguồn viện dẫn và căn cứ.
2. Giữ bản gốc riêng. Nối từng mã ca với hai kết quả trong [báo cáo luật](../../../work/a8-doi-chieu-guard-2811/candidate-rules.json) và [báo cáo pipeline](../../../work/a8-doi-chieu-guard-2811/candidate-llm.json), kiểm hash nguồn từng ca và rubric trong ZIP trước khi tính số khớp. Lưu bảng mới riêng theo ngày. Với ca bất đồng, lưu căn cứ nguyên văn trong phạm vi được phép.
3. Điền riêng số khớp của luật và pipeline trên số ca có nhãn hợp lệ. Hiện có **0/4 nhãn hợp lệ**, **4 ca chờ**, ô tỷ lệ độc lập để trống.

```powershell
.venv\Scripts\python.exe prepare_a8_blind_handoff.py validate-return work/a8-giao-cham-final-2811/candidate-blind.json "duong-dan\phieu-da-dien.csv"
```

## Tin nhắn mời chấm

> Em gửi thầy/anh chị gói chấm độc lập gồm 4 ca A.8.8 trên dữ liệu lab giả lập. Nhờ thầy/anh chị mở trang HTML trong gói, đọc nguồn và rubric từng ca rồi điền kết luận, tên nguồn viện dẫn và căn cứ vào phiếu CSV. Mong thầy/anh chị gửi lại cả bốn ca trước khi xem kết quả hệ thống để nhóm đối chiếu. Em cảm ơn ạ.
