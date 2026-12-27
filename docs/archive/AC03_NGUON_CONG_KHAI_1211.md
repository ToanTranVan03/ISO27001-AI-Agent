# AC03 · đối chiếu nguồn mở và ánh xạ ngày 11/12/2026

**Rà lại 13/12:** hai snapshot khóa vẫn khớp hash; validator trả26 mã/26 tiêu
chí/20 họ, metadata công khai đủ26 mã. Registry mở rộng có56 mã/112 phép so,
catalog UI có113 mô tả; không coi các mẫu số này là xác nhận nội dung chuẩn.
Đã chuẩn bị [phiếu rà56 mã trống](../templates/ac03-control-review.csv) và
[phiếu20 họ trống](../templates/ac03-scenario-review.csv). Người rà ghi phiên bản,
căn cứ quyền sử dụng, vị trí nguồn, danh tính/giờ và nhận định thực tế; không
điền sẵn PASS. Đây chưa phải bản chuyên gia rà hoặc giấy phép ISO.
Luồng `knowledge-ingest --confirm-rights` vẫn cần metadata quyền, phiên bản và
tenant; chỉ hỗ trợ26 mã catalog RAG, không tự nhận mở rộng toàn văn56 mã.

Tác giả tự rà: **Codex**, phiên bản **ac03-public-reference-audit-v1**. [Kết quả máy đọc được theo từng control/tiêu chí/kịch bản](../standards/ac03-public-reference-audit-1211.json). Đây là rà mã tham chiếu và metadata phiên bản; **không phải bản thẩm định chuyên gia hoặc xác nhận tiêu chí tương đương toàn bộ chuẩn ISO**.

## Nguồn điều kiện nghiệm thu

[Đặc tả v1.0 mục 16 AC03](CODEX_BUILD_SPEC.md#16-final-acceptance-checklist-and-traceability) yêu cầu 26 mã ISO/20 họ kịch bản, catalog validation, traceability matrix và **expert review status**. Dòng này đòi ghi trạng thái rà chuyên gia, không viết “phải có chuyên gia đã phê duyệt toàn bộ”. Phase 02 yêu cầu đối chiếu mã với nguồn được phép khi có, đánh dấu chưa xác minh là pending expert review; Phase 08 vẫn chặn tích hợp toàn văn ISO nếu thiếu quyền nguồn. [Checklist nhóm](../ACCEPTANCE.md) hiện giữ cổng nguồn ISO được cấp phép và chuyên gia rà ánh xạ. Không thay lịch sử checklist bằng việc diễn giải lại dòng mục 16.

Không tìm thấy giấy phép/toàn văn ISO được phép nhập trong các thư mục dự án đã kiểm. Kết nối DB chính cấu hình hiện tại không có bảng registry tài liệu/knowledge; kết nối migration riêng chưa cấu hình. Kết quả này chỉ phản ánh phạm vi đã kiểm, không suy rằng không tồn tại tài liệu ở mọi máy hoặc kho khác. Không nhận các tệp có tên ISO hoặc rubric XLSX làm bằng chứng quyền sử dụng.

## Nguồn mới đã thực sự thu và phạm vi dùng

| Nguồn | Phiên bản/hash và căn cứ sử dụng | Đã dùng để làm gì / không chứng minh gì |
| --- | --- | --- |
| [ISO Open Data · iso_deliverables_metadata](https://www.iso.org/open-data.html#iso_deliverables_metadata) | ISO công bố metadata theo [ODC-By v1.0](https://opendatacommons.org/licenses/by/1-0/), giữ attribution và URL giấy phép. Snapshot SHA-256 `fffe9668a8e7722521fd1b0cbfc5672eff173d5dcd92987e4afb8551fb834690`. | Xác nhận định danh/bản phát hành/trạng thái dự án; chỉ xuất trường metadata cần thiết. Không cấp quyền dùng toàn văn ISO cho RAG hoặc thay bản chuẩn. |
| [NIST CSF 2.0 Informative References](https://www.nist.gov/cyberframework/informative-references) | Bản xuất công cụ, SHA-256 `08fbe01569876ea7d98e25e3e71eebce2e2325a7280994b36a36fc8a99f55e7a`; [điều kiện thông tin công khai NIST](https://www.nist.gov/copyrights-disclaimers). | Chỉ lấy mã ISO/CSF, số dòng và dạng tham chiếu. Không sao chép mô tả chuẩn/bên thứ ba. Bản xuất ghi rõ user-generated, không phải ấn phẩm NIST chính thức; NIST không mặc nhiên xác nhận độ đúng của mọi mapping. |
| Rubric của dự án | Hash LF ba cấu hình và từng criterion/scenario nằm trong kết quả. Nội dung do nhóm soạn, `research_rubric`. | Xác định dòng nào đang triển khai; không đổi nhãn thành nguồn ISO chính thức. |

Attribution: phần metadata sử dụng thông tin từ **ISO Open Data / iso_deliverables_metadata**, giấy phép **ODC-By v1.0**; mã tham chiếu lấy từ bản xuất **NIST CSF 2.0 Reference Tool**. Toàn bộ snapshot gốc giữ cục bộ, ngoài Git; bản công khai chỉ chứa metadata chọn lọc, mã, hash và chỉ mục dòng.

## Kết quả chạy trên dữ liệu thực tải về

- **26/26 control**, **26 tiêu chí**, **20 họ kịch bản** có đường liên kết: criterion → mã control → `ISO/IEC 27001:2022` → mã subcategory CSF và số dòng XLSX; **74 dòng tham chiếu** sau khử trùng.
- Parser kiểm đúng phiên bản **2022**, nhận cả dạng `Annex A Controls:` và `Control`; không ghép ngầm bản 2013 hoặc số trùng nhưng khác phiên bản. Tiêu chí sai mã tham chiếu, mã trùng hoặc source hash sai bị chặn.
- Toàn bộ các dòng vẫn có `expert_review=NOT_RECORDED`, rubric vẫn là nghiên cứu và tiếp tục chờ chuyên gia rà. **26/26 là độ phủ mã/đường nguồn, không phải 26 tiêu chí đã được chuyên gia xác nhận nội dung.**
- ISO/IEC 27001:2022 và 27002:2022 có metadata stage `6060`. ISO/IEC 27007:2020 có `9092` = đang xem xét sửa đổi theo [bảng mã giai đoạn ISO](https://www.iso.org/stage-codes.html), **không phải đã rút tiêu chuẩn**. Metadata liên kết tới bản DIS stage `4060`, chưa có ngày xuất bản; giữ nguyên bản tham chiếu 2020 của đặc tả, không tự đổi phiên bản. ID thay thế của 27002 chưa có bản ghi trong snapshot nên trạng thái đó ghi chưa xác minh.
- Không có bản chuyên gia rà mới để nối vào ma trận. Kết quả ghi `PARTIAL_PUBLIC_REFERENCE_AUDIT`, `ac03_full_acceptance_met=false`. Chế độ RAG chuẩn đầy đủ và trạng thái tổng AC03 của checklist vẫn **BLOCKED**.

Từ JSON, tìm `control_id`, rồi xem `criterion_ids`, `scenario_ids`, `public_identifier_references` và `sources`. Chẳng hạn A.6.3 hoặc A.8.19 dẫn tới đúng mã CSF và số dòng nguồn; nội dung ngưỡng trong rubric vẫn cần kiểm chứng riêng, không suy ra từ việc mã xuất hiện trong crosswalk.

## Lệnh tái lập từ gốc repo

Chuẩn bị đúng hai snapshot cục bộ theo URL trong kết quả; `_latest` có thể đổi nên luôn kiểm SHA, không ghi đè bản đã khóa. Không cần Docker, DB, Ollama hoặc `.env` để chạy lệnh này.

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/audit_public_control_references.py --iso-jsonl work/ac-open-audit-1211-iso/iso-deliverables.jsonl --nist-xlsx work/ac-open-audit-1211-iso/nist-csf-references.xlsx --expected-iso-sha256 fffe9668a8e7722521fd1b0cbfc5672eff173d5dcd92987e4afb8551fb834690 --expected-nist-sha256 08fbe01569876ea7d98e25e3e71eebce2e2325a7280994b36a36fc8a99f55e7a --output work/ac03-audit-rerun.json
.\.venv\Scripts\python.exe -X utf8 -m compliance_ai.cli validate-catalog
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_public_control_references.py
```

Lượt thực tế: validator xác nhận 26 mã/26 tiêu chí/20 họ/3 chính sách nghiên cứu; **11/11** test mới đạt, Ruff hai tệp mới đạt. Kiểm cả hash sai, phiên bản sai, thiếu mapping và không tự nhận full PASS. Điều kiện còn thiếu để đóng cổng nhóm là quyền dùng nội dung chuẩn đúng phạm vi và bản rà ngữ nghĩa/ánh xạ chuyên gia được ghi nhận; metadata mở không thay hai điều kiện đó.
