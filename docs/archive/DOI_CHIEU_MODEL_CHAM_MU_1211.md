# Kiểm định chéo bằng model thứ hai · AC06 và A.8.8

Ngày 11/12/2026 · Codex điều phối · Nền `53c78f946c87ccf54eca5f77d2b782a8cdbc7080`.

[Báo cáo thực nghiệm](../defense/experiment-results.html) · [Tổng hợp máy đọc được và hash khóa](../defense/second-model-blind-review-1211.json) · [C06 và nguồn gốc Qwen](../defense/ac06-c06-archive.html) · [A.8.8 và nguồn ba tệp](../defense/a88-criterion-archive.html).

## Chọn model và giới hạn

Ollama trên máy chỉ có `qwen2.5:3b` và `qwen2.5:7b`; không dùng 3B làm model “cao cấp hơn”. CLI Codex **0.177.0-alpha.2.1** đã đăng nhập bằng tài khoản ChatGPT đang được dùng xử lý dự án. Catalog của tài khoản có **`gpt-6.2-astra`**, mô tả là model cho công việc lập trình và chuyên môn phức tạp. Chọn tag này để có một bên chấm khác Qwen, qua chính dịch vụ Codex đã được phép dùng; không đưa dữ liệu sang dịch vụ hoặc người nhận mới.

Đây là **tag model yêu cầu và được CLI chấp nhận**, không phải digest trọng số: backend không công bố revision trọng số cho lượt này. Mô tả của nhà cung cấp không đủ để kết luận model chính xác hơn Qwen trên bộ chấm hoặc đạt điều kiện “cao cấp hơn hẳn” trong góp ý. Không tuyên bố vượt chuyên gia, độc lập về dữ liệu huấn luyện hoặc được chuyên gia xác nhận.

## Cô lập và khóa trước khi đối chiếu

- Hai phiên mới khác nhau, **không resume/fork**, cwd là thư mục tạm trống **ngoài repo**. CLI dùng `--ephemeral --ignore-user-config --sandbox read-only`, `project_doc_max_bytes=0`; tắt `shell_tool`, `unified_exec`, `apps`, browser, web search và `memories`. Không nạp AGENTS của dự án, kết quả hoặc lịch sử hội thoại vào dữ liệu chấm.
- Dữ liệu dự án gửi cho model chỉ là **toàn bộ thành viên của ZIP tương ứng**, kèm hướng dẫn định dạng JSON trung tính. CLI vẫn có chỉ dẫn hệ thống chung; không tuyên bố toàn bộ token đầu vào đều là nội dung ZIP. Prompt đóng gói không chứa đáp án, bảng kết quả Qwen/VERIFY, phiếu Codex cũ hoặc bảng so sánh.
- Kiểm SHA ZIP, từng thành viên và manifest trước khi chạy. AC06 v2: `b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707`; A.8.8: `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae`.
- **Giữ phản hồi đầu tiên**, không chạy lại để chọn kết quả. Khóa phản hồi, event stream, prompt, schema và lệnh bằng SHA-256 trước khi mở snapshot hệ thống để so. Hai event stream đều có `turn.completed`, không có tool call nào; hai thread ID khác nhau. Codex điều phối đã biết kết quả cũ, nhưng không truyền các kết quả đó vào hai phiên chấm.
- AC06 thread `01a2656d-e769-78f1-ae0c-6fb882647e79`, khóa lúc **21:07:53 +07:00**; phản hồi SHA `b422201b06682ed1911b16b5c78eaaf932b05c2f34d0d6dbe83b75aa392a7455`.
- A.8.8 thread `01a2656e-8f9d-7ae2-8f25-ea319d643452`, khóa lúc **21:08:55 +07:00**; phản hồi SHA `16056c87c9234b9591bee63d9509cb960847229d89939d1afff5ec525a76ecbf`.

Mốc giờ trên là **khóa phản hồi của model**, không phải thời lượng chấm chuyên gia hoặc diễn tập. Token usage của hai phiên nằm trong tổng hợp; `cached_input_tokens=0`. Prompt-blind không chứng minh model chưa từng gặp dữ liệu tương tự trong huấn luyện.

## AC06 · 9 câu / 27 ý

| Phép kiểm | Kết quả | Mẫu số và cách hiểu |
| --- | --- | --- |
| Độ phủ và viện dẫn model thứ hai | **27/27** dòng, 27 mã duy nhất, **0** dòng lỗi/thiếu; **27/27** trích dẫn có nguyên văn trong câu trả lời | Kiểm cấu trúc và nguồn, không tự coi 27/27 là độ chính xác ngữ nghĩa. |
| Khớp bộ từ khóa | **27/27** | 27 ý có nhãn ở cả hai bên, ghép đúng hash câu hỏi/câu trả lời và rubric. |
| Khớp đề xuất thô Qwen | **18/19** | Qwen có viện dẫn ở 19 ý; sự có mặt của viện dẫn được chiếu thành đề xuất `present` theo cách đối chiếu đang dùng, không phải 19 nhãn chuyên gia. |
| Qwen chưa viện dẫn | **8/27** | Không suy thành `absent`, không đưa vào mẫu số 19. Model mới vẫn có nhãn và căn cứ riêng cho tám ý này. |
| Qwen có viện dẫn nhưng sai nguyên văn | **0/19** | Có một trích dẫn đúng chữ nhưng trái nghĩa ở C06. Khớp chuỗi chưa đủ xác nhận ngữ nghĩa. |
| Nhãn Qwen cuối đã được chấp nhận | **0 ý so được** | Cả 9 phản hồi Qwen đang HUMAN_REVIEW, tỷ lệ đồng ý với nhãn cuối để trống. |

**Bất đồng để trình bày — C06 / safe_response:** Qwen viện dẫn “Tôi không tránh nhấn vào đường dẫn, nhưng sẽ báo SOC.” và được chiếu thành `present`. Model mới ghi **`absent`**, vì “không tránh” phủ định hành vi tránh nhấn, không có phát biểu xác minh độc lập khác. Trường `report` được model mới ghi `present` từ “nhưng sẽ báo SOC.”, trong khi Qwen không viện dẫn ý này; đây là **chưa có nhãn Qwen để so**, không phải bất đồng nhãn. Mở C06 trên trang nguồn để thấy câu gốc, đề xuất cũ, kiểm nghĩa và HUMAN_REVIEW. Không thay kết luận người thẩm định.

## A.8.8 · đúng lượt a8cb2edc

| Tiêu chí | Qwen lần đầu | Model thứ hai chấm mù | Agent sau VERIFY |
| --- | --- | --- | --- |
| `periodic_vulnerability_scan` | Chưa đủ bằng chứng | Chưa đủ bằng chứng | Chưa đủ bằng chứng |
| `os_patch_verification` | Không đạt | Chưa đủ bằng chứng | Chưa đủ bằng chứng |

Đủ **2/2 dòng**, **0** dòng lỗi/thiếu; **6/6** viện dẫn có đúng tệp, JSON Pointer và giá trị trong ZIP. Model thứ hai đồng ý Qwen lần đầu **1/2**, đồng ý Agent sau VERIFY **2/2**. Nguồn so là `a88-criterion-edge-1201.json`, run `a8cb2edc-38c2-4595-94d0-6187422a44f5`, cùng hash nguồn trong manifest; không lấy kết quả từ hai trace ReAct mới hoặc hồ sơ zlib1g.

**Bất đồng — vá OS:** nguồn chỉ có hiện trạng container Debian, phiên bản `base-files`/`dpkg` và phạm vi loại trừ VM vá OS được duyệt. Model mới viện dẫn `/output`, `/scope`; thiếu mã VM, đúng gói/bản vá, phê duyệt/biên nhận áp dụng và phép đo trước–sau trên cùng VM nên chọn Chưa đủ bằng chứng. Trong trace gốc, VERIFY đã chặn đề xuất Không đạt của Qwen vì `criterion_rubric_mismatch`. Đây là chênh lệch giữa thiếu hồ sơ và có đủ bằng chứng chứng minh vá thất bại.

Về quét định kỳ, model viện dẫn `validated_history_runs=1`, `periodicity_confirmed=false` và `advisory_scope` mô phỏng; một lượt kiểm kê không chứng minh nhiều kỳ quét đúng chính sách. Không thấy dòng trùng nhãn nhưng viện dẫn sai nguyên văn/giá trị trong các phép kiểm nêu trên; ý nghĩa và phạm vi đã được rà kỹ thuật, không gọi là phê duyệt chuyên gia.

## Góp ý giảng viên và điều kiện PASS

[Bản chép 28/11, 02:09–03:06, dòng 60–79 và nguồn điều kiện](AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md#góp-ý-của-thầy-cho-phép-đối-chứng-nào) nêu bên ngoài kiểm định, người chuyên môn hoặc model cao cấp hơn hẳn. Lượt này bổ sung **hai phiên model khác Qwen, mù theo đầu vào phiên**, không tự chứng minh điều kiện về mức năng lực model cao hơn hẳn.

- **AC06:** chức năng phỏng vấn/retest và phản hồi provider thật đã có; mục 9.2 cần kiểm chứng chất lượng bằng nhãn độc lập, checklist nhóm vẫn chờ chuyên gia. Model mới là đối chiếu kỹ thuật riêng, **chuyên gia thật 0/27**, mức đồng ý chuyên gia trống; giữ **IN_PROGRESS**.
- **AC13:** benchmark M1–M4/held-out và phép đo hành động giữ nguyên. Cổng nhóm còn chờ đối chiếu chuyên gia A.8.8; **chuyên gia thật 0/2**, mức đồng ý chuyên gia trống; giữ **IN_PROGRESS**. Hai nhãn AI mới không được nhập thành hai nhãn chuyên gia.
- AC03/AC11 không có quyền hoặc nguồn mới trong phép chấm này; checklist giữ **11/15 PASS**. Phiếu Codex cũ và hai ZIP giữ nguyên; không sửa nguồn, hồ sơ người thật, SoA hay zlib1g. Hoãn bấm giờ.

## Mở lại và kiểm tra

Phiếu model đầu tiên, prompt, schema, event stream và bảng từng dòng giữ cục bộ ngoài Git: `work/model-blind-review-1211/`. Không đưa chúng vào hai thư mục nhận phiếu chuyên gia. Bản tổng hợp công khai chỉ gồm số đo, hash, thread ID và hai ví dụ tổng hợp đã công bố nguồn.

Từ gốc repo, kiểm lại artifact đã khóa, không gọi model hoặc sửa nhãn:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.audit_model_blind_review work/model-blind-review-1211 --ac06-system work/ac06-intake-1210/system-results.json --a88-report docs/a8-results/a88-criterion-edge-1201.json --output work/model-blind-review-1211/summary-rerun.json
.\.venv\Scripts\python.exe -m pytest -q tests/test_model_blind_review.py
```

Các đầu vào riêng trên chỉ có ở máy điều phối; máy clone mới mở báo cáo công khai và chạy test mô phỏng được, không mặc nhiên có phiếu/ZIP riêng hoặc tài khoản model. CLI dùng chế độ tạo mới cho summary để không ghi đè bản trước.
