# BÁO CÁO PHÂN TÍCH ẢO GIÁC AI (`qwen2.5:7b`), CƠ CHẾ `VERIFY` & KHUNG ĐỐI CHIẾU CON NGƯỜI VS. AI
*(Dùng trực tiếp cho Báo cáo Đồ án Word/PDF và Slide Bảo vệ — Mốc `main @ 5fa2565`, ngày 24/12/2026)*

---

## PHẦN 1 — TỔNG HỢP 4 LỖI ẢO GIÁC / CHẤM SAI THỰC TẾ CỦA `qwen2.5:7b` ĐƯỢC `VERIFY` / GUARDRAIL CHẶN

Trong toàn bộ quá trình thực nghiệm thật với mô hình cục bộ `qwen2.5:7b` (Ollama), hệ thống đã phát hiện, lưu nguyên vết trong `audit_trail` và chặn đứng **4 dạng lỗi/ảo giác thực tế** mà không che giấu hay sửa làm đẹp số liệu:

| STT | Ca thực tế & Loại ảo giác / chấm sai của `qwen2.5:7b` | Nguồn trace đối chiếu trong kho mã | Cơ chế `VERIFY` / Guardrail đã chặn như thế nào | Trạng thái cuối cùng |
| --- | --- | --- | --- | --- |
| **1** | **Bịa đoạn trích dẫn không tồn tại (`AC06` — luồng React):** Ở phản hồi đầu ngoài bộ 27 nhãn, `qwen2.5:7b` sinh ra **2 đoạn trích dẫn không hề tồn tại nguyên văn** trong câu trả lời gốc của người dùng. | `docs/CHAM_DOC_LAP_AC06.md` (dòng 38); `docs/NGHIEM_THU_DAO_TAO_A63_A68.md` | Bộ kiểm trích dẫn tất định đối chiếu từng chuỗi trích (`quote in answer`) và chặn trích nhầm từ câu hỏi; đặt `citations_valid = false`. | Giữ nguyên trạng thái **`HUMAN_REVIEW`** (không tự cộng điểm/không đóng bài). |
| **2** | **Trích đúng nguyên văn nhưng hiểu ngược ngữ nghĩa (`AC06` — ca `C06 · safe_response`):** Trong bộ 9 câu, Qwen trích đúng nguyên văn `19/19` ý có viện dẫn nhưng ở ca `C06`, câu trả lời mang nghĩa **phủ định thao tác an toàn**, còn model vẫn gắn làm bằng chứng hỗ trợ (chỉ khớp `18/19` so với tham chiếu Codex / model thứ hai). | `docs/CHAM_DOC_LAP_AC06.md` (dòng 36); `docs/defense/ac06-c06-archive.html` | Kiểm tra ngữ nghĩa viện dẫn gắn trạng thái **`CONTRADICTED`**, tách riêng đề xuất thô với kết luận cuối; không suy `8` ý Qwen bỏ sót thành nhãn `absent`. | Giữ **`HUMAN_REVIEW`**; hiển thị song song câu gốc và trích dẫn mâu thuẫn để người thẩm định quyết định. |
| **3** | **Suy đoán “Không đạt” khi thực tế chỉ thiếu bằng chứng (`A.8.8` — lượt `a8cb2edc`):** Lần đề xuất đầu tiên, `qwen2.5:7b` kết luận **`Non-Compliant`** cho tiêu chí `os_patch_verification` dù 2 phép đọc trực tiếp chỉ ghi hiện trạng container Debian (chưa có bộ nguồn đo trước–vá–đo lại trên VM được duyệt). | `docs/NGHIEM_THU_KET_LUAN_TIEU_CHI_A88.md` (dòng 12); `docs/a8-results/a88-criterion-edge-1201.json` | Cổng rubric `VERIFY` kiểm tra điều kiện tiên quyết của tiêu chí vá OS và **chặn ngay đề xuất lần 1 với mã `criterion_rubric_mismatch`**, gửi phản hồi yêu cầu thử lại có giới hạn (tối đa 1 lần). | Lần thử lại Qwen đổi về **`Insufficient Evidence`**; cả 2 lần trả lời đều lưu nguyên trong `audit_trail`. |
| **4** | **Đề xuất “Không đạt” khi mọi nguồn mạng đều lỗi (`GitHub API HTTP 429`):** Ở lượt thử nghiệm đọc trực tiếp GitHub trước khi vá, khi các lời gọi API đều thất bại do lỗi mạng/giới hạn `HTTP 429`, Qwen từng đề xuất kết luận **`Non-Compliant`**. | `docs/archive/verification/GITHUB_READONLY_ACCEPTANCE.md` (dòng 37) | Sửa cổng `VERIFY` bắt buộc nguyên tắc **Evidence-First**: khi mọi nguồn mạng bị lỗi/thiếu và chưa có chính sách/phê duyệt/SAST đủ phạm vi, hệ thống ghi đè/chặn kết luận vi phạm. | Toàn bộ `3/3` ca (`A.8.25`, `A.8.28`, `A.8.32`) chốt đúng **`Chưa đủ bằng chứng`** (`Insufficient Evidence`). |

> **Giá trị học thuật cốt lõi:** 4 ca thực tế trên chứng minh trực tiếp rằng **không thể tin vào một lời gọi LLM đơn lẻ** để đánh giá tuân thủ ISO/IEC 27001 — kiến trúc bắt buộc phải kết hợp **LLM có giới hạn + Cổng kiểm tra tất định (`VERIFY`) + Con người rà soát (`Human-in-the-Loop`)**.

---

## PHẦN 2 — PHÂN TÁCH 2 LỖI NGOÀI AI (KHÔNG PHẢI ẢO GIÁC LLM)

Để đánh giá công bằng và minh bạch trước Hội đồng, dự án tách riêng **2 lỗi kỹ thuật/dữ liệu thử không xuất phát từ ảo giác của mô hình ngôn ngữ**:

| STT | Hạng mục lỗi ngoài AI | Nguồn gốc lỗi thực sự | Cách xử lý & Trạng thái hiện hành |
| --- | --- | --- | --- |
| **1** | **3 đường dẫn viện dẫn SARIF `A.8.28` sai vị trí JSON** (`/records/*/sast/issues/0/severity` không tồn tại trong tệp gốc). | **Lỗi chỉ mục code** (trỏ vào cấu trúc dẫn xuất trong bộ đọc thay vì JSON SARIF gốc), được phát hiện khi chạy script kiểm tra tự động **674** giá trị viện dẫn JSON trên bộ ABC. | Đã sửa chỉ mục về đúng JSON SARIF gốc và gắn `derived_field` (commit `6416a4f`, `133` hồi quy đạt); phát lại trên cùng bytes giữ nguyên kết luận (`docs/ABC_BAN_GIAO_CUOI_1220.md`). |
| **2** | **1 ca lệch nhãn trong bộ Stress v1 (`S09` — làm kết quả còn `8/9`, `Macro-F1 = 0,5`).** | **Lỗi bộ sinh đáp án tham chiếu v1** (khóa nhầm nhãn `Non-Compliant`, trong khi dữ kiện gồm *SDLC Đạt* + *Pipeline Không đạt* phải tổng hợp ra `Partially Compliant` — cả 3 cấu hình hệ thống đều trả đúng `Partially Compliant`). | Giữ nguyên số liệu lịch sử `8/9` của v1 kèm ghi chú minh bạch, không ghi đè để làm đẹp kết quả; chỉ sửa nhãn cho bộ sinh v2 phục vụ các lượt chạy tương lai (`docs/REACT_MULTITOOL_1223.md`). |

---

## PHẦN 3 — KHUNG BẢNG SO SÁNH CON NGƯỜI VS. AI AGENT & HAI KỊCH BẢN VIẾT LUẬN CHO HỘI ĐỒNG

### 3.1. Khung bảng điền số sau khi chạy Chặng 4 (`LENH_DOI_CHIEU_SAU_KHI_CHAM.md`)

| Bộ đối chiếu | Mẫu số hợp lệ (Người chấm) | Agreement Rate (Đồng thuận) | Macro-F1 | Nhận diện thiếu bằng chứng / Viện dẫn | Thời lượng Người chấm (giây) | Thời lượng AI / Từ khóa | Ghi chú ca bất đồng |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| **AC06 (9 câu × 3 tiêu chí)** | `__/27` *(hiện tại: 0/27)* | `___%` *(từ khóa)* / `___%` *(Qwen có trích dẫn)* | `____` | `uncited = __` ý Qwen không trích dẫn | `___ s` *(không so đua tốc độ)* | `—` | Liệt kê `(case_id, criterion)` khác nhau và giữ nguyên cả 2 nhãn |
| **AC13 / A.8.8 (2 tiêu chí)** | `__/2` *(hiện tại: 0/2)* | `___%` (`__/2`) | `N/A` *(mẫu nhỏ 2 ca)* | `correct_missing_rate = __`, `false_missing_rate = __` | `___ s` *(không so đua tốc độ)* | `22,96 s` *(lượt `a8cb2edc`)* | Giải thích đối chiếu theo 3 tệp nguồn JSON gốc |

### 3.2. Hai kịch bản trình bày trung thực trong Báo cáo Word & Slide Bảo vệ

- **Kịch bản A — Khi đã có người chấm độc lập hoàn tất Chặng 2–4 (đủ `27/27` AC06 và `2/2` A.8.8):**
  > *"Nhóm đã tiến hành chấm mù độc lập với người đánh giá có chuyên môn trên cả hai bộ khóa SHA-256 (AC06: 27/27 ý; A.8.8: 2/2 tiêu chí, xác nhận `seen_* = no` trước khi mở kết quả hệ thống). Kết quả đối chiếu đạt mức đồng thuận `[điền số thực]` và Macro-F1 `[điền số thực]`; mọi trường hợp bất đồng giữa người chấm và hệ thống đều được giữ nguyên cả hai nhãn và phân tích căn cứ trực tiếp trên dữ liệu nguồn mà không chỉnh sửa nhãn người chấm cho khớp máy."*

- **Kịch bản B — Khi chưa kịp thu thập phiếu chuyên gia độc lập trước giờ nộp (giữ nguyên `0/27`, `0/2` và `11/15 PASS`):**
  > *"Vì ràng buộc thời gian mời chuyên gia độc lập bên ngoài và nguyên tắc liêm chính học thuật tuyệt đối không dùng AI/thành viên đã biết đáp án đóng giả chuyên gia, nhóm giữ nguyên trung thực `AC06 = 0/27`, `AC13/A.8.8 = 0/2` và checklist ở mức `11/15 PASS`. Toàn bộ hạ tầng chấm mù (hai gói ZIP khóa SHA-256, Excel, CLI chống lỗi cú pháp và bộ tính Agreement/Macro-F1) đã hoàn thiện và kiểm thử thông suốt. Đồng thời, nhóm đã chứng minh giá trị cốt lõi của kiến trúc **Human-in-the-Loop + Cổng `VERIFY`** thông qua 4 ca ảo giác thực tế của `qwen2.5:7b` (bịa 2 trích dẫn, hiểu ngược nghĩa ca `C06`, suy đoán `Non-Compliant` khi thiếu hồ sơ vá VM và khi GitHub API trả `HTTP 429`) đều bị hệ thống phát hiện, chặn đứng và bảo toàn nguyên vết kiểm toán."*
