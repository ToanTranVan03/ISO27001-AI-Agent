# CHẶNG 4 — BỘ LỆNH KIỂM LỖI & XUẤT BẢNG SO SÁNH CON NGƯỜI VS. AI AGENT
*(Chỉ dành cho người điều phối mở **SAU KHI** người chấm độc lập đã hoàn thành và khóa 2 tệp CSV.)*

---

## 1. Thông tin Hash của 2 gói ZIP đã tái tạo sạch trên máy này

| Gói | Đường dẫn ZIP sạch | `zip_sha256` | Ghi chú so với mốc lịch sử trên máy Toàn |
| --- | --- | --- | --- |
| **AC06 (27 ý)** | `work/cham_that_va_bao_cao/goi_cho_nguoi_cham/ac06/Goi-cham-doc-lap-AC06-local.zip` | `af18dd2adfe5c8cc1cde1aad7846560231924ca8735eb5c0c3e4dd602391a31b` | Chứa đúng 100% 9 câu & rubric `project-phishing-awareness-v1` gốc; khác hash `b300b5bd...` chỉ do timestamp nén tệp ZIP mới. |
| **AC13 / A.8.8 (2 tiêu chí)** | `work/cham_that_va_bao_cao/goi_cho_nguoi_cham/a88/Goi-cham-mu-A88-a8cb2edc-local.zip` | `abdbdcdedef5ee58553460c3944a589e0a46851f5c26c889c9870f4a4a284ad3` | Chứa đúng 100% 3 tệp nguồn gốc khóa SHA-256 (`8137fcba...`, `06457c49...`, `3ca178f9...`) của lượt `a8cb2edc`; `packet_sha256`: `97e046ade86bd05201b446a27316b16d768d707bfc127b527601838324800b15`, `rubric_sha256`: `69978bac461717b6008317582576f02a3dcedb5012fb4f27e7ac7c8b562d6a58` (khác mốc `9869df1d...` / `ae1b8f53...` do `README-rubric.md` gốc chỉ nằm trong `work/` của Toàn). |

---

## 2. Hai lệnh SÀNG LỌC LỖI (chạy trước, chưa bật cờ xác nhận chuyên gia)

```powershell
# Sàng lọc phiếu AC06 (kiểm đủ 27/27 dòng, trích dẫn, giờ +07:00, seen_system_result=no)
.\.venv\Scripts\python.exe -X utf8 receive_ac06.py --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\Goi-cham-doc-lap-AC06-local.zip --packet-sha256 af18dd2adfe5c8cc1cde1aad7846560231924ca8735eb5c0c3e4dd602391a31b --returned work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.csv --store work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\kho_ac06

# Sàng lọc phiếu AC13 / A.8.8 (kiểm đủ 2/2 tiêu chí, JSONPath citations, rationale >= 10 ký tự, seen_agent_result=no)
.\.venv\Scripts\python.exe -X utf8 work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\run_local_a88_compare.py --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\Goi-cham-mu-A88-a8cb2edc-local.zip --returned work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.csv
```
*(Đảm bảo cả 2 lệnh trả mã thoát `0`, `issues` rỗng `[]` / `{}` và `missing_pairs: []` trước khi sang Bước 3.)*

---

## 3. Hai lệnh CHỐT & XUẤT BẢNG SO SÁNH CON NGƯỜI VS. AI AGENT

Chỉ chạy sau khi điều phối viên đã xác minh danh tính, chuyên môn và điều kiện chấm độc lập (`no`) của người chấm thật:

```powershell
# 1. Chốt & xuất bảng đối chiếu AC06 (sinh doi-chieu-ac06.json và doi-chieu-ac06.html)
.\.venv\Scripts\python.exe -X utf8 receive_ac06.py --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\Goi-cham-doc-lap-AC06-local.zip --packet-sha256 af18dd2adfe5c8cc1cde1aad7846560231924ca8735eb5c0c3e4dd602391a31b --returned work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.csv --store work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\kho_ac06 --confirm-reviewer --system-results work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\ac06-system-results.json --comparison-output work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\doi-chieu-ac06.json

# 2. Chốt & xuất bảng đối chiếu AC13 / A.8.8 (sinh doi-chieu-a88.json và doi-chieu-a88.html)
.\.venv\Scripts\python.exe -X utf8 work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\run_local_a88_compare.py --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\Goi-cham-mu-A88-a8cb2edc-local.zip --returned work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.csv --reviewer-confirmed --output work\cham_that_va_bao_cao\phan_tich_va_doi_chieu\doi-chieu-a88.json
```

---

## 4. Cách đọc từng chỉ số đầu ra từ JSON & HTML đối chiếu

1. **Trong `doi-chieu-ac06.json` (và trang `doi-chieu-ac06.html`):**
   - `valid_expert_labels`: phải đạt **`27`** (tổng mẫu số `27`).
   - **Agreement Rate:** đọc tại `expert_agreement` (= `agreed / comparable`) và `paired_metrics.keyword_label.agreement` (và `paired_metrics.qwen_proposed_label.agreement` nếu có snapshot Qwen).
   - **Macro-F1 & Chi tiết từng lớp (`present`, `absent`, `unclear`):** đọc tại `paired_metrics.<phương_pháp>.macro_f1` và `paired_metrics.<phương_pháp>.classes.<nhãn>` (chứa `reference`, `predicted`, `f1` — từ đó suy trực tiếp Precision/Recall từng lớp).
   - **Tỷ lệ bỏ sót viện dẫn của AI:** đọc `uncited` (số ý Qwen không trích dẫn; lưu ý không suy thành `absent`).
   - **Thời gian chấm của người thật:** đọc `expert_seconds` (tính từ `min(started_at)` đến `max(submitted_at)` trên 1 người chấm; `timing_comparable: false`, không dùng để đua tốc độ với AI).
   - **Danh sách ca bất đồng:** lọc các dòng trong `rows[]` có `reviewer_label != keyword_label` (hoặc `raw_match == false`), mở trực tiếp câu gốc + trích dẫn hai bên trên trang `doi-chieu-ac06.html`.

2. **Trong `doi-chieu-a88.json` (và trang `doi-chieu-a88.html`):**
   - `expert_labels`: phải đạt **`2`** (mẫu số `2` tiêu chí).
   - **Agreement Rate:** đọc `expert_match_rate` và `comparison.matched` / `comparison.valid_labels`.
   - **Tỷ lệ nhận diện thiếu bằng chứng (`Insufficient Evidence`):** đọc khối `comparison.missing_evidence` gồm `correct_missing_rate` (tỷ lệ Agent nhận đúng thiếu bằng chứng) và `false_missing_rate` (tỷ lệ Agent báo thiếu nhầm khi người chấm thấy đủ căn cứ).
   - **Thời gian Người vs. AI:** đọc `comparison.timing.reviewer_elapsed_seconds` và `comparison.timing.agent_job_seconds` (`22,96s` của lượt `a8cb2edc`; `comparable: false`).
   - **Danh sách ca bất đồng:** kiểm tra từng mục trong `comparison.rows[]` có `match == false`, giữ nguyên cả hai nhãn và đối chiếu trực tiếp các trường JSON trên trang `doi-chieu-a88.html`.
