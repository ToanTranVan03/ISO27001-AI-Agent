# Đối chiếu góp ý ngày 28/11 · demo A.8.8 và thử nghiệm ReAct

## Cách hiểu đoạn ghi âm

- **03:31–03:44.** Bản chép nhận dạng chữ “react” cạnh “quyết định”, bản chép khác có “đánh giá hành động”. Hai bản đều nhiễu. Ngữ cảnh gợi ý thầy muốn thấy quyết định và hành động của Agent trong demo.
- **04:03–04:16.** Bản chép có các cụm “React”, “làm xong” và “đánh giá”. Từ đứng cạnh “React” chưa rõ. Diễn giải ReAct là giả thuyết kỹ thuật dùng cho phiên bản thử nghiệm, chờ thầy xác nhận yêu cầu kiến trúc. [Bản chép đối chiếu](../../../work/chieu281126-doi-chieu.txt)

## Đối chiếu hai ảnh

| Ý cần chứng minh | Trạng thái | Minh chứng |
| --- | --- | --- |
| React giao diện và demo trên Edge | Đạt trên lab | [Biên nhận đo 1.1.0](../../../work/a88-thieu-nguon-va-xac-minh-final.json) · [Biên nhận giữ mở](../../../work/a88-thieu-nguon-va-giu-mo-final.json) |
| Cùng mã phát hiện từ nguồn đầu đến quyết định sau đo | Đạt trên hai lượt đã lưu | [Mã phát hiện, nguồn trước–sau và kịch bản](../reports/HO_SO_BAO_VE_A8.md#kịch-bản-demo-6-phút) |
| Đồ thị chung và vòng quan sát | Một phần | Đồ thị chung `PLAN → COLLECT → EVALUATE → VERIFY → REPORT` tại [graph_builder.py](../../../agent_core/graph_builder.py#L224). Vòng chọn công cụ thử nghiệm ở mục dưới. |
| Phát hiện kết luận sai | Đạt trên ca thử | A.8.16 có hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và log chuyển thất bại nhưng chọn Chưa đủ bằng chứng. Rubric đủ căn cứ để xác định hai tiêu chí không đạt. Cổng chặn, để trống kết luận và ghi `RubricConclusionMismatch`. [Truy vết](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| Số liệu có thể truy vết | Đạt cho các tập đã chạy | 214/216 lượt khớp đáp án thiết kế trên 108 ca. Mốc 206/216 thiếu digest model. Luật–pipeline 4/4, Codex–pipeline 4/4 và Codex–luật 4/4 trên bốn ca A.8.8. Codex đã xem kết quả máy trước khi chấm. [Trang số liệu](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| Chấm độc lập và đối chứng | Chờ đầu vào | Chuyên gia 0/4, tỷ lệ để trống. Gửi [ZIP chỉ nguồn và rubric](../../../work/Goi-cham-mu-4-ca-A88-2811.zip) cùng [lời mời chấm](../operation/HUONG_DAN_CHAM_MU_4_CA_A88.md#tin-nhắn-để-gửi). Tên model đối chứng chưa rõ, cần nhóm xác nhận quyền và model. [Lệnh đối chứng](../reports/CHOT_BON_DAU_VAO_BAO_VE_A8.md#2-mô-hình-đối-chiếu) |
| Vá OS/thiết bị | Chờ đầu vào | Cần thầy xác nhận thiết bị, người vận hành cung cấp VM cô lập, mã bản vá, quyền thực hiện và hồ sơ trước–sau. [Kịch bản và tiêu chí nhận](../development/NOP_BANG_CHUNG_BAN_VA_A88.md) |
| Nguồn 56 control và SoA | Một phần | Ảnh chụp đợt chính đã xuất bằng truy vấn chỉ đọc. 37 thiếu nguồn ngoài preset, A.6.2 cần thay nguồn, 56 chờ quyết định áp dụng và 0 thẩm định hiện hành. Ma trận ghi nhóm phụ trách và loại nguồn cần thu. [Ma trận](../../a8-results/matrix56-defense-2911.csv) · [SoA dự thảo](../../a8-results/soa56-defense-draft-2911.json) |

## Vai trò trong demo A.8.8

Trong **Tư vấn & khắc phục → Theo dõi phát hiện này**, dùng mã `639e994f-53a9-4478-a35f-d5cc967bbd66` để chỉ nguồn 1.0.0, đề xuất, phê duyệt, biên nhận và nguồn 1.1.0. Dùng riêng mã `f28194ec-a967-4475-b642-5295053b69d6` cho ca đo lại vẫn 1.0.0. Các mã này thuộc PostgreSQL thử đã dọn, tra trong biên nhận; chạy lại tạo mã mới. Luật lab quyết định đề xuất ban đầu và bước sau đo. Chuyên viên duyệt thực thi và xác minh kết quả. Biên nhận thành công ghi trạng thái thực thi; cùng đích, cùng ứng dụng và nguồn đo hợp lệ mới cho phép gửi xác minh. Nhánh giữ nguyên phiên bản dùng phép đo trong lab và fixture cố ý giữ gói cũ.

## Luồng mô hình chọn bước tiếp theo

Phần dưới ghi kết quả của mốc đầu. [Truy vết và kết quả sau sửa trên bảy ca](../experiments/TRUY_VET_REACT_A88_V2.md)

Runner cục bộ cách ly với API, UI và database. Mục tiêu/tập fixture cố định trong mã và không nhận tham số tenant, host, path nguồn hoặc lệnh. Mô hình yêu cầu đọc nguồn đã lưu, nhận lại quan sát rồi chọn kết luận điều phối có cấu trúc. Schema chặn công cụ ngoài danh sách. Cổng dùng lại rubric A.8.8 để kiểm đúng mã nguồn và quyết định. Tối đa hai lượt gọi, giới hạn 12 giây mỗi lượt và 30 giây mỗi ca, lỗi chuyển rà thủ công. Công cụ đọc fixture và runner không duyệt, tạo việc hoặc cập nhật thiết bị.

```powershell
.venv\Scripts\python.exe run_a88_readonly_react.py work/a88-react-moi.json
.venv\Scripts\python.exe -m pytest -q tests/test_a88_readonly_react.py tests/test_a88_lab_decision.py
```

Biên nhận Edge chứng minh luồng khắc phục theo luật. File thực nghiệm ReAct ghi riêng mô hình, bước chọn công cụ, quan sát được gửi lại, quyết định và lỗi. Dữ liệu quan sát trong runner là fixture, kể cả khi Qwen chạy thật.

| Quan sát trả về từ công cụ | Qwen2.5:7b đề xuất | Quyết định được ghi |
| --- | --- | --- |
| Chưa có phép đo | `COLLECT_EVIDENCE` | Yêu cầu bổ sung nguồn |
| Phiên bản 1.0.0 | `COLLECT_EVIDENCE` với lý do nhầm rằng không có phép đo | Cổng chặn và chuyển `MANUAL_REVIEW`. Luật lab kỳ vọng `KEEP_OPEN`. |
| Phiên bản 1.1.0 | `REQUEST_REVIEW` | Đề nghị chuyên viên xác minh |

Mốc cuối gọi Qwen thật sáu lần trên ba fixture, cả ba lần đầu đều yêu cầu đúng công cụ đọc. Hai quyết định sau đọc được chấp nhận, một bị chặn. Một số lý do do model trả chưa bằng tiếng Việt; nhật ký giữ nội dung model thực trả và có lý do tiếng Việt riêng của luật cho các quyết định được chấp nhận. 11 test Python liên quan đạt, gồm nhánh giữ mở với đầu ra model giả lập và các ca chặn sai thứ tự, sai schema, sai quyết định. Dùng lại biên nhận Edge vì mã React và luồng khắc phục hiện hành không thay đổi. [Lần đầu](../../../work/a88-react-2911.json) · [Lần hai](../../../work/a88-react-2911-stage-prompt.json) · [Lần ba](../../../work/a88-react-2911-fewshot.json) · [Mốc cuối và digest model](../../../work/a88-react-2911-final.json)
