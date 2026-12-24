# Rubric nghiên cứu chấm độc lập A.8.8 (a88-collab-rubric-v1)

Đọc đúng 3 tệp nguồn JSON đã khóa SHA-256 trong gói để kết luận độc lập cho 2 tiêu chí.

## Nhãn kết luận hợp lệ
- `Compliant`: Đủ bằng chứng hợp lệ và quan sát đạt yêu cầu tiêu chí.
- `Non-Compliant`: Đủ bằng chứng hợp lệ xác nhận không đạt yêu cầu tiêu chí.
- `Insufficient Evidence`: Thiếu bằng chứng bắt buộc, ngoài phạm vi hoặc dữ kiện mâu thuẫn.

## Yêu cầu từng tiêu chí
1. `periodic_vulnerability_scan`: Chính sách tần suất và bản ghi các kỳ cùng đích, phạm vi, thời điểm và nguồn cảnh báo phù hợp.
2. `os_patch_verification`: Mã VM và bản vá, kiểm kê trước, biên nhận có phê duyệt, đo lại cùng VM và trạng thái khởi động lại khi liên quan.

## Cú pháp viện dẫn
- Ghi `<tên-tệp>.json:$.<tên-trường>` (nhiều trường ngăn bằng dấu `;`).
