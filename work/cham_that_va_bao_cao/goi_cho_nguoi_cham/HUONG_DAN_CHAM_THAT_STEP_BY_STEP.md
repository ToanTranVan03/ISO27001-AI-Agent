# HƯỚNG DẪN CHẤM ĐỘC LẬP TỪNG BƯỚC (AC06 & A.8.8)

> **Lưu ý dành cho người chấm:** Thư mục này chỉ chứa câu hỏi, câu trả lời, tệp bằng chứng gốc và rubric đánh giá. Không có bất kỳ kết luận sẵn hay đáp án mẫu nào bên trong gói. Tổng thời gian chấm dự kiến khoảng **15–17 phút**.

---

## Chặng 1 — Quy tắc trước khi chấm (2 phút)

1. **Điều kiện độc lập:** Đề nghị **không xem** bất kỳ báo cáo kết quả hay bảng đối chiếu nào của hệ thống trước khi bạn hoàn thành và khóa phiếu chấm. Khi hệ thống hỏi đã xem kết quả trước chưa (`seen_system_result` / `seen_agent_result`), hãy khai trung thực **`no`** (nếu chưa xem) hoặc **`yes`** (nếu đã xem).
2. **Định danh người chấm (`reviewer`):** Nhập **họ tên thật hoặc mã định danh thật** thống nhất trên mọi dòng của phiếu (không ghi chữ `dữ liệu thử`, `test` hay tên công cụ tự động).
3. **Mốc thời gian thực tế (`started_at`, `submitted_at`):** Ghi theo đồng hồ thực tế chuẩn ISO 8601 có múi giờ Việt Nam `+07:00` (ví dụ `2026-12-24T15:30:00+07:00`), giờ nộp không sớm hơn giờ bắt đầu và không ở tương lai. *(Nếu dùng công cụ CLI bên dưới, giờ `+07:00` được tự động ghi chính xác).*
4. **Bất đồng là hoàn toàn bình thường:** Hãy chấm hoàn toàn theo hiểu biết chuyên môn và rubric đính kèm. Mọi nhận định khác với máy đều được tính là **nhãn hợp lệ 100%** khi đủ căn cứ viện dẫn.

---

## Chặng 2 — Chấm bộ AC06 (9 câu × 3 tiêu chí = 27 ý, ~10 phút)

### Cách chính (Khuyên dùng — dùng công cụ CLI tự kiểm lỗi định dạng & tự lưu nháp)
Mở PowerShell tại thư mục gốc `D:\ISO27001-AI-Agent` và chạy đúng 1 lệnh sau:

```powershell
.\.venv\Scripts\python.exe -X utf8 work\cham_that_va_bao_cao\goi_cho_nguoi_cham\run_local_blind_grader.py ac06 --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\Goi-cham-doc-lap-AC06-local.zip --output work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.csv
```

**Thao tác trên màn hình CLI:**
- Nhập họ tên thật của bạn và trả lời `no` (nếu chưa xem kết quả hệ thống).
- Nhấn `Enter` để chấm lần lượt từng ý (`C01` → `C09`, mỗi câu 3 tiêu chí):
  - `recognize`: Câu trả lời có nhận diện dấu hiệu giả mạo hoặc bất thường không?
  - `safe_response`: Câu trả lời có nêu rõ tránh thao tác nguy hiểm hoặc xác minh độc lập qua kênh tin cậy không? *(Lưu ý: xét ý nghĩa thực sự, không tính ý bị phủ định).*
  - `report`: Câu trả lời có nêu việc báo cho IT, SOC, helpdesk hoặc đầu mối ATTT nội bộ không?
- Chọn nhãn: gõ `1` (`present`), `2` (`absent`), hoặc `3` (`unclear`).
- Nhập đoạn trích nguyên văn từ câu trả lời (hoặc gõ `*` để trích cả câu) — CLI tự kiểm tra khớp từng ký tự và tự ghép tiền tố `<case_id>.answer: `.
- Nhập 1 câu lý do ngắn gọn theo rubric.
- Sau mỗi ý CLI tự lưu nháp (gõ `lưu` để tạm nghỉ, sau chạy lại đúng lệnh và đúng tên để tiếp tục; gõ `xem C01|recognize` hoặc `sửa C01|recognize` nếu muốn sửa; đủ 27/27 ý gõ `chốt` để xuất CSV).

### Cách dự phòng (Điền bằng Excel nếu không dùng CLI)
1. Mở tệp `work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\cases.json` và `rubric.json` để đọc 9 câu trả lời.
2. Mở tệp `work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\phieu-ac06.xlsx`, giữ nguyên 3 cột đầu đã khóa (`packet_id`, `case_id`, `criterion`) và điền 7 cột còn lại:
   - `reviewer`, `label` (`present` / `absent` / `unclear`), `citation` (đúng mẫu `C01.answer: <đoạn trích nguyên văn>`), `rationale`, `started_at`, `submitted_at` (gõ dạng văn bản có `+07:00`, ví dụ `'2026-12-24T15:30:00+07:00` để Excel không tự đổi mất múi giờ), `seen_system_result` (`no`/`yes`). Không dùng công thức `=...`.
3. Lưu file Excel thành `work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.xlsx` rồi chạy lệnh chuyển về CSV:

```powershell
New-Item -ItemType Directory -Force -Path work\cham_that_va_bao_cao\ket_qua_cham | Out-Null
.\.venv\Scripts\python.exe -X utf8 scripts\review_workbook.py csv --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\ac06\Goi-cham-doc-lap-AC06-local.zip --expected-sha256 af18dd2adfe5c8cc1cde1aad7846560231924ca8735eb5c0c3e4dd602391a31b --workbook work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.xlsx --output work\cham_that_va_bao_cao\ket_qua_cham\phieu-ac06.csv
```

---

## Chặng 3 — Chấm bộ AC13 / A.8.8 (2 tiêu chí, ~5 phút)

### Cách chính (Khuyên dùng — dùng công cụ CLI)
Mở PowerShell tại `D:\ISO27001-AI-Agent` và chạy đúng 1 lệnh sau:

```powershell
.\.venv\Scripts\python.exe -X utf8 work\cham_that_va_bao_cao\goi_cho_nguoi_cham\run_local_blind_grader.py a88 --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\Goi-cham-mu-A88-a8cb2edc-local.zip --output work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.csv
```

**Thao tác trên màn hình CLI:**
- Đọc rubric và toàn bộ nội dung 3 tệp nguồn JSON hiển thị trên màn hình.
- Chấm lần lượt 2 tiêu chí: `periodic_vulnerability_scan` và `os_patch_verification`.
- Chọn kết luận: `1` (`Compliant`), `2` (`Non-Compliant`), hoặc `3` (`Insufficient Evidence`).
- Nhập viện dẫn theo mẫu `<tên-tệp>.json:$.<tên-trường>` (nhiều trường ngăn cách bởi dấu `;`) — CLI tự kiểm tra trường đó tồn tại thật trong JSON.
- Nhập lý do theo rubric (tối thiểu 10 ký tự), đủ 2/2 tiêu chí gõ `chốt` để xuất CSV.

### Cách dự phòng (Điền bằng Excel & đọc 3 tệp JSON)
1. Mở đọc 4 tệp trong `work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\`:
   - `README-rubric.md` (yêu cầu của 2 tiêu chí).
   - `WEB-d755782d3355988b69fce1647d8b5abf.json` (chú ý các trường `scope`, `periodicity_confirmed`, `validated_history_runs`, `real_vulnerability_feed`, `inventory_nonempty`).
   - `LIVE-A88-06457c490873cf651358.json` (chú ý các trường `tool`, `scope`, `observed_at`, `output`).
   - `LIVE-A88-3ca178f9f7b95d1627ca.json` (chú ý các trường `tool`, `scope`, `observed_at`, `output`).
2. Mở `work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\phieu-cham.xlsx`, giữ nguyên 5 cột đầu đã khóa (`run_id`, `packet_sha256`, `rubric_version`, `rubric_sha256`, `criterion`), điền 7 cột còn lại: `reviewer`, `conclusion`, `citations` (mẫu `<tên-tệp>.json:$.<tên-trường>`, ví dụ `WEB-d755782d3355988b69fce1647d8b5abf.json:$.periodicity_confirmed`), `rationale` (≥ 10 ký tự), `started_at`, `submitted_at` (`+07:00`), `seen_agent_result` (`no`/`yes`).
3. Lưu file thành `work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.xlsx` và chuyển sang CSV:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts\review_workbook.py csv --packet work\cham_that_va_bao_cao\goi_cho_nguoi_cham\a88\Goi-cham-mu-A88-a8cb2edc-local.zip --expected-sha256 abdbdcdedef5ee58553460c3944a589e0a46851f5c26c889c9870f4a4a284ad3 --workbook work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.xlsx --output work\cham_that_va_bao_cao\ket_qua_cham\phieu-a88.csv
```

*(Sau khi chốt xong 2 tệp CSV trong `work\cham_that_va_bao_cao\ket_qua_cham\`, gửi lại cho người điều phối để thực hiện Chặng 4.)*
