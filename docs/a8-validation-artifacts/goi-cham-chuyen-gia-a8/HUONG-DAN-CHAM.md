# Hướng dẫn chấm độc lập A.8 (một trang)

## Trước khi bắt đầu
Đây là bộ tình huống tổng hợp phục vụ nghiên cứu, không phải cuộc kiểm toán ISO và không chứa nhãn chuẩn. Hãy làm độc lập, chưa xem kết quả của Agent hoặc người chấm khác. Ghi họ tên/mã người chấm và thời điểm thực tế có múi giờ `+07:00` trong phiếu. Nếu đã xem kết quả Agent, khai đúng `seen_agent_result=yes`; nếu chưa xem, ghi `no`.

## Cách chấm
1. Đọc `rubric.json`, sau đó mở các tệp JSON được liệt kê cho từng tiêu chí trong `phieu-cham.csv`.
2. Chấm từng dòng bằng đúng một nhãn: `Compliant`, `Non-Compliant` hoặc `Insufficient Evidence`. Áp dụng định nghĩa chung trong rubric; không suy diễn dữ kiện không có trong nguồn.
3. Ghi viện dẫn có thể mở lại, ví dụ `A88-C01-scope.json:$.scan_cadence`. Nhiều viện dẫn phân cách bằng dấu chấm phẩy. Ghi lý do ngắn, nêu dữ kiện và giới hạn còn lại.
4. Điền `reviewer`, `conclusion`, `citations`, `rationale`, `started_at`, `submitted_at` và `seen_agent_result`; giữ nguyên mã tiêu chí và packet ID. Lưu CSV UTF-8.
5. Gửi phiếu đã điền riêng cho điều phối viên. Không sửa JSON nguồn hoặc rubric. Điều phối viên chỉ tính mức đồng thuận sau khi có hai phiếu hợp lệ cùng mã tiêu chí; bất đồng được giữ nguyên. Sau đó điều phối viên có thể chạy `python tinh_dong_thuan.py phieu-1.csv phieu-2.csv --output dong-thuan.json`.

## Phạm vi và viện dẫn
Sáu tiêu chí đại diện thuộc A.8.8, A.8.13, A.8.15 và A.8.19. Các mã, tài sản, thời điểm và dữ kiện đều tổng hợp. Tệp nguồn trong gói là toàn bộ căn cứ được cung cấp cho bài tập. Citation phải trỏ tới trường tồn tại, theo mẫu `ten-tep.json:$.field` hoặc `ten-tep.json:$.array[0].field`.
