# Kịch bản Diễn tập Bảo vệ 5 Phút (300 giây) — ISO/IEC 27001:2022 AI Agent

> **Mục tiêu:** Trình bày ngắn gọn, đi thẳng vào bằng chứng thực thi thật, minh bạch giới hạn nghiên cứu và không vượt mốc **5 phút 00 giây (300s)**.  
> **Trang bắt đầu ngoại tuyến:** [start.html](start.html) · **Công cụ bấm giờ:** `python scripts/rehearse_5min_defense.py`

## Lộ trình từng mốc thời gian

| Chặng | Mốc giờ | Thời lượng | Màn hình / Tệp mở | Ý chính cần nói & Thao tác |
| --- | --- | ---: | --- | --- |
| **1. Mở bài & Phạm vi** | `00:00 – 00:35` | 35s | [start.html](start.html) | Giới thiệu hệ thống AI Agent đánh giá tuân thủ ISO/IEC 27001:2022 (56 control A.6/A.7/A.8, 26 tiêu chí nghiên cứu). Khẳng định rõ nguyên tắc: công cụ hỗ trợ đánh giá theo bằng chứng, không thay thế chứng nhận ISO và không giả mạo nhãn chuyên gia. |
| **2. Luồng AI Agent ReAct & Guardrail** | `00:35 – 01:35` | 60s | [a88-react-archive.html](a88-react-archive.html) | Chỉ rõ đồ thị LangGraph có vòng `PLAN -> REACT_DECIDE -> REACT_OBSERVE -> EVALUATE -> VERIFY -> REACT_RECONSIDER`. Nhấn mạnh huy hiệu minh bạch `REACT_OLLAMA` vs `REACT_DEGRADED_MODEL_ERROR` (chống nhầm lỗi model với thiếu tài liệu) và bộ lọc chống Prompt Injection đa dòng. |
| **3. Kiểm chứng VERIFY (`A.8.19` & `A.8.13`)** | `01:35 – 02:35` | 60s | [a819-catalog-archive.html](a819-catalog-archive.html#T02) · [a813-restore-archive.html](a813-restore-archive.html) | Mở `T01` (hợp lệ) và `T02` (Qwen đề xuất Đạt nhưng cổng `VERIFY` phát hiện danh mục hết hiệu lực tại thời điểm đo -> kéo độ khớp từ `7/10` lên `10/10`). Đối chiếu nhanh `A.8.13` phân biệt hash dữ liệu khôi phục với hash JSON biên nhận. |
| **4. Khắc phục khép kín `A.8.8` (`zlib1g`)** | `02:35 – 03:35` | 60s | [a88-criterion-archive.html](a88-criterion-archive.html) · PDF/Excel sau xác minh | Trình bày chu trình tách vai trò (người thực hiện không được tự xác minh), gói bằng chứng `before -> execution -> after` qua `os_patch_preflight` và đóng đầu việc `zlib1g` hợp lệ khi có biên nhận mới. Nêu rõ phạm vi container Debian lab khác với vá OS trên VM. |
| **5. Con người (`AC06 C06`), M1–M4 & Hạ tầng** | `03:35 – 04:20` | 45s | [ac06-c06-archive.html](ac06-c06-archive.html) | Mở ca `C06`: trích đúng chữ nhưng trái nghĩa -> giữ `HUMAN_REVIEW`, không suy ý chưa viện dẫn thành thiếu ý. Nêu tóm tắt đối chứng `M1–M4`, gói 56 manifest mô phỏng nghiên cứu và preflight 1 lệnh cho `AC11` (VMware Workstation + WinRM). |
| **6. Tổng kết & Giới hạn minh bạch** | `04:20 – 05:00` | 40s | [ACCEPTANCE.md](../ACCEPTANCE.md) | Chốt trạng thái trung thực `11/15 PASS`, `2 IN_PROGRESS` (`AC06` 0/27, `AC13` 0/2 chờ nhãn chuyên gia độc lập), `2 BLOCKED` (`AC03` bản quyền ISO, `AC11` chờ bật VM Windows cô lập). Kết thúc đúng mốc 5 phút và mời hội đồng đặt câu hỏi. |

## Lệnh diễn tập bấm giờ thật

Chạy tại thư mục gốc dự án (dùng phím `Enter` khi chuyển mỗi chặng để ghi thời lượng thực tế kèm `SHA-256`):

```powershell
.\.venv\Scripts\python.exe scripts/rehearse_5min_defense.py --speaker "Tran Van Toan" --output work/rehearsal-5min-real.json
```

Chạy kiểm tra tự động không tương tác (kiểm SHA-256 cả 5 trang HTML ngoại tuyến và cấu trúc biên bản):

```powershell
.\.venv\Scripts\python.exe scripts/rehearse_5min_defense.py --non-interactive --simulate --output work/rehearsal-5min-sim.json
```
