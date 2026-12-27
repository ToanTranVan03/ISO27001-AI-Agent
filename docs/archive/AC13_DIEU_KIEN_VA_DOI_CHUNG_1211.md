# AC13 · nguồn điều kiện và đối chứng artifact ngày 11/12/2026

[Bổ sung sau rà nguồn: hai phiên model chấm mù](DOI_CHIEU_MODEL_CHAM_MU_1211.md) trên nền 53c78f9: dùng gpt-6.2-astra qua Codex đã đăng nhập, khác Qwen và không nhận kết quả cũ. Có thêm đối chiếu model thực, nhưng không tự xác nhận model cao cấp hơn hẳn; A.8.8 đồng ý Qwen đầu 1/2, Agent cuối 2/2, chuyên gia vẫn 0/2. Phân biệt dữ kiện mới này với trạng thái môi trường Ollama ở lần rà nguồn phía dưới.

Tác giả: **Codex**. [Kết quả tính lại đầy đủ](../defense/ac13-artifact-audit-1211.json). Công cụ chỉ đọc artifact đã lưu, không gọi model, chạy benchmark mới, sửa nhãn hoặc ghi DB. **Cổng kiểm định của checklist nhóm vẫn IN_PROGRESS; chuyên gia A.8.8 0/2.**

## Nguồn gốc của điều kiện

Chưa tìm thấy đề bài/phiếu môn học riêng có xác nhận trong các nguồn dự án đã rà. [CODEX_BUILD_SPEC.md v1.0](CODEX_BUILD_SPEC.md) là đặc tả kỹ thuật sẵn có, không được tự gọi là tài liệu môn học đã ký duyệt. [ACCEPTANCE.md](../ACCEPTANCE.md) là checklist triển khai/kiểm định của nhóm, có phần điều kiện rộng hơn dòng AC tương ứng trong đặc tả. Giữ các mốc lịch sử để người xem tự đối chiếu.

| Mục | Nguyên văn/điểm quy định trong đặc tả | Điều kiện bổ sung của nhóm và giới hạn |
| --- | --- | --- |
| AC06 | Mục 16: “Genuine adaptive human interview, assignment and independent retest”; mục 9.2: “Measure quality using independent labels; use 2 reviewers if available”. Phase 10 nói đánh giá câu trả lời người thật là tùy chọn. | Gói 9 câu/27 ý là thiết kế nhóm để đo ngữ nghĩa độc lập; tùy chọn người tham gia thật không miễn kiểm chứng ngữ nghĩa. [Kết quả tìm phiếu và nguồn](AC06_NGUON_NGHIEM_THU_1211.md). |
| AC13 | Mục 16: “Benchmark M1–M4 and metrics computed from held-out cases”; minh chứng “Manifest, predictions, evaluator and real LLM results if available; no fake data”. Mục 13/Phase 14 đòi dữ liệu khóa, đầu vào tương đương và chỉ số tính từ chạy thật. | Dòng gốc không quy định riêng “phải có hai nhãn chuyên gia A.8.8 và nguồn ISO”. Hai điều kiện này xuất hiện trong checklist nhóm đã công bố từ các mốc b6f9a03/a6bf0a0. Không xóa chúng hoặc nâng tổng PASS chỉ vì phát hiện khác biệt phạm vi. |
| AC03 | Mục 16 cần catalog/matrix 26 mã/20 họ và **expert review status**. Phase 02 yêu cầu đối chiếu nguồn được phép khi có, mapping chưa xác minh ghi pending; Phase 08 giữ nguồn ISO được cấp phép BLOCKED khi thiếu. | “Trạng thái rà chuyên gia” khác “đã phê duyệt tất cả”. Metadata/crosswalk mở bổ sung đường nguồn nhưng không thay xác nhận nội dung chuẩn của chuyên gia. [Nguồn mới đã thu](AC03_NGUON_CONG_KHAI_1211.md). |
| AC11 | Mục 16 yêu cầu actual authorized VM/AD/GPO change; mục 11.2/Phase 12 cho phép khóa màn hình hoặc tài khoản AD thử thay việc vá OS, vẫn cần trước–sau/phê duyệt/phục hồi. | Không thể lấy Docker, ứng dụng mẫu hoặc preflight BLOCKED làm ca VM thật. [Kết quả thực tế](AC11_PREFLIGHT_1211.md). |

## Góp ý của thầy cho phép đối chứng nào?

Đã đọc lại **hai bản chép cục bộ**, không tuyên bố nghe lại toàn bộ âm thanh gốc trong phiên này. Bản chép `chieu281126-ban-chep.txt`, khoảng **02:11–02:29**, nêu người có chuyên môn hoặc “sử dụng các model cao cấp hơn”, phải hơn rõ rệt; đoạn 3B/7B là ví dụ. Khoảng **02:54–03:06** nhấn mạnh bên ngoài kiểm định. Có lỗi ASR; không suy tên hoặc phiên bản model cụ thể từ đoạn chưa rõ.

Thoại 045, khoảng **03:46–03:49**, yêu cầu Agent có hành động; khoảng **06:07–06:19** minh họa trước thiếu gì, sau xử lý đáp ứng gì. PCCC là ví dụ giải thích chu trình, không phải yêu cầu xây thêm chức năng PCCC. Tin nhắn Nhóm 11 hiện có trong bản tổng hợp đã lưu: ReAct trong LangGraph chính, cùng đối tượng, chỉ số có mẫu số, thời gian và demo 5 phút. [Bảng nguồn và cách hiểu](RA_SOAT_GOP_Y_VA_DEMO_1202.md#nguồn-và-cách-hiểu) phân biệt thầy/prompt triển khai; chưa tìm thấy tệp chat gốc riêng.

**Phân loại Lynis/OpenSCAP:** không thấy tên hai công cụ trong hai bản chép được rà hoặc đặc tả v1.0. Tên chúng nằm trong phương án đối chứng của prompt/tài liệu triển khai nhóm, không có căn cứ coi là yêu cầu bắt buộc đích danh của giảng viên. Vị trí kiểm được của lời thầy: `work/chieu281126-ban-chep.txt` dòng **60–79**, tương ứng **02:09–03:06**; dòng 61 còn lỗi ASR, dòng 63–67 nói model cao cấp hơn và ví dụ 3B/7B, dòng 74–79 nhấn mạnh bên ngoài kiểm định. Vì không có yêu cầu đích danh đã xác nhận, dùng lại GNU Find 2/2 đúng thuộc tính quyền ghi; không cài hoặc chạy thêm scanner không tương đương. Nếu tài liệu gốc sau này có yêu cầu khác, cần đối chiếu lại đúng rule/tài sản/phạm vi, không hồi tố kết quả này thành lượt Lynis/OpenSCAP.

**Không tìm thấy chỉ thị cho phép công cụ bất kỳ thay người chấm đối với mọi tiêu chí.** Công cụ được dùng làm căn cứ kỹ thuật khi đúng tài sản/snapshot/phạm vi; bộ chấm định lượng tự động được đặc tả mục 13 cho phép. Ollama hiện chỉ có Qwen3B và Qwen7B; chưa có model đối chứng lớn hơn hẳn đã cấu hình. Phiếu Codex vẫn là đối chiếu kỹ thuật AI đã biết kết quả cũ, không gọi là hai nhãn chuyên gia độc lập hoặc lượt chấm mù mới.

## Công cụ đã thực hiện trên đúng snapshot

Đối chứng Linux mới sau mốc `89d3816`: [hai trạng thái quyền ghi và nguồn hai bên](../a8-results/linux-write-comparison-1211.html), [ánh xạ khóa trước, model và giới hạn](DOI_CHIEU_QUYEN_GHI_LINUX_1211.md). Agent chạy Qwen qua graph ứng dụng và GNU Find 4.9.0 khớp **2/2** trường hợp của `installation_restricted` trên cùng container/tài khoản; stat không đổi. Không thay dữ liệu benchmark bên dưới hoặc tính thành hai nhãn chuyên gia A.8.8; AC13 vẫn IN_PROGRESS. Phép kiểm không đo lịch sử quét/vá VM và không phải lượt Lynis/OpenSCAP.

CLI mới dùng lại evaluator, reference digest, rubric và cách tính chỉ số hiện có; tính từ **từng dòng prediction/reference**, không chỉ tin số tổng hợp. Nó kiểm cả hash snapshot/rubric/nhãn, thiếu/trùng mã, đầy đủ phương pháp, cùng pool dữ liệu khả dụng và thứ tự khóa trước suy luận. Nguồn JSONL/snapshot đầy đủ giữ ngoài Git. Bản công khai có mã lượt, hash từng artifact, mẫu số và ví dụ bất đồng; không có phiếu cá nhân.

| Bộ được kiểm | Kết quả thực tính lại | Mẫu số/nguồn đối chiếu |
| --- | --- | --- |
| Run `5fece2fd-98de-4904-a78a-477c3fb8a09d` | M1 **120/120**, M2 **72/120**, M3 **72/120**, M4 **100/120**. | 120 ca của 20 doanh nghiệp tổng hợp; 480 dự đoán, bốn phương pháp riêng; đáp án thiết kế khóa theo rubric. |
| Run `64e96e3c…` trước và `dc706709…` sau | M4 **27/36 → 35/36**. | 36 ca mới của 6 doanh nghiệp; ba hash cùng run khóa `2ace40a4…`. Tách khỏi bộ 120 đã dùng sửa hệ thống. |
| Thiếu thật/thiếu nhầm trên bộ 36 | Nhận thiếu thật **9/9 → 9/9**; báo thiếu nhầm **3/21 → 1/21**. | 9 ca thiếu/mâu thuẫn; 21 ca đủ nguồn và áp dụng; ca ngoài phạm vi đếm riêng. |
| Phạm vi không đổi trong cặp 36 | Đề xuất có kiểu status/citation IDs và bản ghi công cụ đã lưu không đổi. | Không khẳng định nguyên văn response tự do không được ghi cũng giống nhau. M3/M4 được cùng pool snapshot nhưng có thể chọn không đọc; không gọi mọi prompt là giống hệt nhau. |

Provider của các lượt lịch sử được ghi theo manifest/model sidecar đã lưu, không tạo HTTP mới và không giả digest hiện diện trong mọi response. Công cụ cũng tính lại evaluator trên rubric đóng băng; mức khớp đó là **đáp án thiết kế**, không phải chuyên gia. Không lấy 120/120 hồi quy hoặc 35/36 để điền tỷ lệ đồng ý chuyên gia A.8.8.

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/audit_benchmark_artifacts.py --output work/ac13-artifact-audit-rerun.json
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_benchmark_artifact_audit.py tests/test_benchmark.py
```

Lệnh mặc định dùng các artifact gốc còn trên máy; có cờ `--original`, `--paired-lock`, `--paired-before`, `--paired-after`, `--model-record` để chỉ đúng bộ đã nhận. Máy không có tệp đầu vào sẽ trả lỗi thiếu artifact, không tự sinh PASS hoặc gọi Qwen thay thế. **9/9 test liên quan đạt**, gồm lỗi hash, trùng dòng, thiếu tệp và cặp snapshot khác; Ruff đạt.

Kiểm diff bàn giao cuối của lượt rà: **833 Python đạt**, **8 PostgreSQL skip** trong lệnh mặc định cần DSN riêng; **72/72** nhóm bốn AC và bản lưu báo cáo đạt. Ruff và mypy 38 tệp đạt. Edge đi từ trang bắt đầu tới báo cáo, mở bốn biên bản JSON, nguồn ReAct/T02/C06/biên nhận rồi reload khi chặn mạng. Không có lỗi JavaScript; không chạy model, cập nhật gói hoặc ghi thẩm định mới. PostgreSQL chuyên biệt và Playwright được kiểm trong CI đúng SHA của từng commit, không gọi số skip ở máy là đã chạy tám bài tại máy.

## Phạm vi A.8.8 và kết luận nghiệm thu

Hai tiêu chí A.8.8 khóa tại lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5` dùng gói/rubric riêng. ZIP khớp SHA **9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae**, ba nguồn đã được công cụ tiếp nhận kiểm lại. Hai CSV ở hộp thật đều khai đã xem kết quả; các mẫu thử/AI không được tính. **0/2 nhãn độc lập**, tỷ lệ đồng ý và thời lượng chuyên gia để trống; hai nhãn hợp lệ vẫn được đếm 2/2 dù khác Agent.

Phép đọc gói trên snapshot container chỉ xác nhận gói/phiên bản/phạm vi container; không đo được chính sách/lịch sử quét định kỳ đúng phạm vi hoặc vá OS trên cùng VM được cấp quyền. [Nguồn gốc và trường thiếu của hai tiêu chí](../defense/a88-criterion-archive.html). Công cụ không thể tạo ra hồ sơ chưa tồn tại; phép đo ứng dụng 1.0.0 → 1.1.0, đầu việc zlib1g và ca VM AC11 theo dõi riêng.

**Kết luận hai lớp:** phần minh chứng kỹ thuật benchmark theo dòng AC13 mục 16 đã có và nay được tính lại từ artifact. Cổng kiểm định rộng hơn mà nhóm đang công bố còn thiếu nhãn chuyên gia hợp lệ và điều kiện nguồn chuẩn đã cam kết; vì vậy **AC13 của checklist hiện hành vẫn IN_PROGRESS, tổng 11/15 PASS**. Không tự đổi bảng cũ thành đạt toàn bộ bằng một cách tính mới. Theo góp ý thầy, đã có thêm phép đối chiếu bằng model mới như ghi ở đầu biên bản, nhưng mức năng lực cao hơn hẳn và thiết bị/model mà thầy muốn dùng chưa có xác nhận; theo checklist nhóm, bốn mục còn mở vẫn giữ đúng điều kiện riêng.
