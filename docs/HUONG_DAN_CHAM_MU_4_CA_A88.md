# Giao chấm mù 4 ca A.8.8

Gói dùng cho người có chuyên môn đọc bằng chứng và kết luận độc lập. Bốn ca là dữ liệu lab tổng hợp theo hai tiêu chí đại diện A.8.8. Thời điểm đối chiếu và mã tài sản có trong bản thu của từng ca.

1. Giải nén gói. Mở `Mo-cac-ca-cham.html` bằng Edge hoặc Chrome để xem từng nguồn. Có thể đọc cùng nội dung trong `doc-nguon.md` hoặc `candidate-blind.json`. So khớp mã ca và hash gói với `manifest-review.json`.
2. Mở `phieu-cham.csv` bằng Excel. Giữ nguyên cột `packet_sha256` và `case_id`. Đọc cả hai tiêu chí cho mỗi ca. Dùng bốn trạng thái `Compliant`, `Partially Compliant`, `Non-Compliant`, `Insufficient Evidence`. Nếu nguồn bắt buộc thiếu hoặc xung đột và chưa thể kiểm chứng, chọn `Insufficient Evidence` và ghi phần cần làm rõ.
3. Điền `citations` bằng đúng tên tệp hoặc tên nguồn báo lỗi của ca. Nếu có nhiều tên thì dùng dấu chấm phẩy làm dấu phân cách. Ghi `rationale` bằng căn cứ quan sát cụ thể và `confidence` bằng `low`, `medium` hoặc `high`.
4. Gửi lại CSV có đủ bốn ca cho người điều phối trước khi xem kết quả máy. Kèm tên, vai trò chuyên môn và xác nhận đã tự chấm, chưa xem đáp án hoặc kết quả của hệ thống. Người điều phối kiểm hash, nguồn viện dẫn, danh tính và điều kiện chấm rồi lưu bản nhãn gốc.

## Khi được cấp tài khoản để chấm trên ứng dụng

1. Đăng nhập bằng tài khoản người đánh giá do điều phối viên cấp, thuộc đúng đợt đánh giá. Người tạo lượt dùng tài khoản điều phối riêng.
2. Vào **Thực nghiệm A.8** và mở đường dẫn/mã lượt người điều phối cung cấp. Đọc **Gói đánh giá mù**, chọn A.8.8 và kiểm đúng mã bằng chứng. Chỉ nộp khi đã đọc nguồn. Trong ô căn cứ ghi tên nguồn đã đọc, lý do và mức chắc chắn, khai mức hỗ trợ và việc đã xem kết quả theo thực tế.
3. Không mở khu tổng hợp kết quả trong lúc chấm. Gửi phiếu đầy đủ trước khi đối chiếu. Gói ZIP hiện dùng luồng bốn ca nộp cùng nhau bằng CSV. Bốn lượt riêng dùng trong kiểm thử Edge tồn tại trong đợt thử đã được dọn.

```powershell
.venv\Scripts\python.exe prepare_a8_blind_handoff.py validate-return work/a8-giao-cham-final-2811/candidate-blind.json "duong-dan\phieu-da-dien.csv"
```

## Tin nhắn để gửi

> Em gửi thầy/anh chị gói chấm độc lập gồm 4 ca A.8.8 trên dữ liệu lab giả lập. Nhờ thầy/anh chị đọc nguồn và rubric trong gói rồi điền kết luận, tên nguồn viện dẫn, căn cứ và độ chắc chắn vào phiếu CSV. Mong thầy/anh chị trả lại cả 4 ca trước khi xem kết quả của hệ thống để nhóm đối chiếu công bằng. Em cảm ơn ạ.
