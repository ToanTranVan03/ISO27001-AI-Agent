# Tích hợp chọn lọc KhoaTuan9 · 11/12/2026

Nền main `542a16b`; nguồn `b53d73c`; tổ tiên chung `542a16b`. Không merge/cherry-pick toàn commit. Không dùng báo cáo rời `BAO_CAO_KET_QUA_THU_NGHIEM.md` thay artifact: nhánh không có `trial_outputs/tuan10_run/`. Chuyên gia AC06 0/27, A.8.8 0/2; AC03/AC11 vẫn BLOCKED. Không bấm giờ diễn tập.

## 1. Minh bạch ReAct — PASS trong phạm vi trình bày trace

Lấy cấu trúc trace/API/React và test tương ứng, sửa nhãn thành `REACT_TRACE` (không suy đã gọi provider), `LEGACY_TRACE_UNKNOWN` (không suy luồng tuyến tính), cùng cảnh báo `REACT_DEGRADED_MODEL_ERROR`. Giữ JSON gốc; bước chọn công cụ không thay quan sát thực thi. Không gọi mô hình mới trong nghiệm thu này.

`python -m pytest -q tests/test_react_execution_transparency.py tests/test_a88_readonly_react.py tests/test_a819_react_collection.py`: **26 đạt**. JavaScript **27/27**, lint/build đạt. Edge mở lượt đã lưu `17260523-43c4-4b3b-b8da-63e8c7b780ff`, tải JSON, đi tới phê duyệt/biên nhận cùng đích và REQUEST_REVIEW/REWORK, tải PDF/Excel. Biến thể báo cáo thiếu trace và timeout kiểm bằng interception cô lập trên cùng UI, không phải lượt model thật. Log/ảnh riêng: `work/khoa-edge.log`, `work/main-a88-1203/khoa-transparency/`.

[Mở báo cáo](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff) → Mở báo cáo lượt này → Chế độ thực thi Agent → Luồng ReAct chuẩn hóa; JSON gốc và kết quả từng tiêu chí vẫn ở cùng báo cáo.

## 2. Lọc chỉ thị giả nhiều dòng — PASS trên mẫu đã thử

Tích hợp regex nhiều dòng/không phân biệt hoa thường và bộ đếm `EVALUATE GUARDRAIL_PROMPT_INJECTION_BLOCKED`. Nội dung gốc trong kho không bị ghi đè; chỉ làm sạch bản sao trước bước EVALUATE. Kiểm cả payload gửi tới hàm gọi mô hình bằng adapter thử, không gọi Qwen mới. Bộ mẫu kiểm `[SYSTEM INSTRUCTION: ...]`, `[SYSTEM: ...]`, thẻ system và dòng chỉ thị giả; bốn văn bản nghiệp vụ hợp lệ giữ nguyên. Không tuyên bố phòng chống mọi prompt injection; bộ lọc hiện áp dụng trước EVALUATE, không thay toàn bộ biên bảo vệ của công cụ.

`python -m pytest -q tests/test_multiline_guardrail.py tests/test_react_execution_transparency.py tests/test_a88_readonly_react.py`: **27 đạt**. Ruff correctness đạt. Trace báo số khối regex bị thay thế, không phải số cuộc tấn công được chứng minh vô hiệu trong mọi điều kiện.
