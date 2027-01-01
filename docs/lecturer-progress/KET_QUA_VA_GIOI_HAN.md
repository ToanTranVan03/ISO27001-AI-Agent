# Kết quả tổng hợp và giới hạn

## Phạm vi công bố

Các số dưới đây lấy từ báo cáo và tệp tổng hợp lưu sẵn đã đối chiếu trong ngày 01/01/2027. Không phải thực nghiệm hoặc lượt kiểm thử mới trong lần cập nhật GitHub. Không công bố kết quả theo từng tình huống.

## Nghiên cứu runner riêng GD1C.1

Thiết kế: **12 tình huống nội bộ × 3 phương pháp × 3 lần lặp = 108 lượt**. Mỗi phương pháp có 36 lượt; sử dụng Qwen2.5:3b cho nhánh cần mô hình. Đây không phải benchmark lại sản phẩm Qwen 7B trên V3.

| Chỉ số tổng hợp | RULE | AI | HYBRID |
|---|---:|---:|---:|
| Lượt đã thực hiện | 36/36 | 36/36 | 36/36 |
| Quyết định hợp lệ theo bằng chứng thực đọc | 36/36 | 36/36 | 36/36 |
| Khớp nhãn thiết kế toàn hồ sơ | 30/36 | 27/36 | 30/36 |
| Yêu cầu mô hình đã gửi | 0 | 84 | 9 |

“Hợp lệ” bao gồm giữ chưa đủ căn cứ hoặc chuyển người rà; không đồng nghĩa Đạt hoặc khớp toàn bộ nhãn thiết kế. Ba lần lặp không phải ba tình huống độc lập. HYBRID không tăng độ khớp so RULE; phần lớn lượt dùng nhánh luật. Chưa có căn cứ nói AI tốt hơn RULE.

Bản sửa gia cố giới hạn hành động và ngăn chọn lại nguồn trong runner riêng. Kết quả mới giữ riêng bản cũ; không sửa lịch sử, không coi hồi quy cùng dữ liệu là kiểm chứng độc lập. Bộ này không ghi nhận mở lại vòng VERIFY; việc có kiểm chứng hiện hành không tự chứng minh tác động nhân quả riêng của VERIFY.

## Kiểm thử công cụ thu thập GD2.1.1

Tệp kết quả kiểm thử lưu ghi **170 bài đạt**, gồm 114 bài kế thừa và 56 bài bổ sung; bản đóng gói cũng ghi 170 bài đạt. Kiểm tiếp nhận thực hiện trên 11 ZIP theo đối tượng và 13 biểu mẫu. Đây là kiểm thử công cụ bằng dữ liệu thử, không phải số người hoặc nhãn chuyên gia.

Các lỗi đã xử lý gồm: nhầm lớp/phạm vi phiếu, kiểm viện dẫn mới chỉ dừng ở tồn tại vị trí, hướng dẫn tự khai chồng chéo và nguy cơ đếm trùng người/mục. Bộ gửi và bộ phân tích nội bộ được tách; trạng thái chuẩn bị không chuyển thành đã thu thập.

## Độ phủ và kiểm định độc lập

- 56 mã là phạm vi hồ sơ nghiên cứu mở rộng; không xác nhận đã đánh giá đầy đủ ISO.
- Chỉ số 113 tiêu chí giao diện và 112 phép so registry thuộc các cách đếm khác nhau, không gộp.
- Catalog lõi 26 tiêu chí/20 họ được kiểm liên kết; kiểm ID không xác nhận ngữ nghĩa hoặc quyền nguồn.
- AC06 có 0/27 nhãn chuyên gia độc lập; A.8.8 có 0/2. Mức đồng ý với chuyên gia là **N/A** khi chưa đủ đầu vào.
- Checklist nhóm giữ **11/15 PASS = 73,3%**; đây không phải tỷ lệ tuân thủ ISO của doanh nghiệp.

## Đối chứng và tính áp dụng

Hồ sơ Lynis có đối chiếu bốn dữ kiện kiểm kê trên cùng container. Các dữ kiện có thể dùng chung công cụ nền; không gọi là bốn control độc lập hoặc bằng chứng vá đầy đủ hệ điều hành. Kết quả dữ liệu tổng hợp/lab không đại diện doanh nghiệp thực tế.

Các bộ nghiên cứu V3, ngữ nghĩa, GD1B và GD1C/GD1C.1 giữ mẫu số, cấu hình và phạm vi riêng; không cộng tỷ lệ giữa các bộ. Thời gian còn phụ thuộc tải/nạp mô hình và cách đo, không dùng để kết luận ưu thế khi không đồng điều kiện.

## Căn cứ và khả năng truy vết

Đã đọc biên bản bàn giao V3; báo cáo GD1/GD1B/GD1C/GD1C.1; tệp tổng hợp kết quả GD1C.1; báo cáo GD2/GD2.1/GD2.1.1 và tệp kết quả kiểm thử; báo cáo rà soát, video/luyện bảo vệ; checkpoint AC03 và phiếu nguồn mới nhất.

Danh sách tệp, hash và vị trí đối chiếu chi tiết được giữ cục bộ để kiểm toán nội bộ. Bản công khai không đính kèm các nguồn có thể làm lộ thiết kế chấm mù hoặc thông tin cá nhân. Chỉ cung cấp thêm bản phù hợp sau khi kiểm quyền và phạm vi độc lập của người nhận.

## Giới hạn tiếp xúc và dữ liệu từng công khai

Tách nhánh tiến độ chỉ tách cách trình bày, không hạn chế truy cập đáp án. Một số bản sao nội bộ được rút khỏi cây hiện tại bằng commit thường sau khi bảo toàn; fixture/kết quả có phụ thuộc vẫn có thể còn. Nội dung đã công khai có thể tồn tại trong commit cũ, nhánh khác, fork, clone, cache hoặc bản tải xuống. Không coi thay đổi này là khôi phục tính bí mật hoặc chấm mù.

Người tham gia tự khai đã xem repo/video/rubric/trace/kết quả nào, thời điểm và phạm vi; điều phối viên giữ phiếu gốc, khóa trước khi mở kết quả. Người đã tiếp xúc được phân loại đúng, không loại chỉ vì bất đồng với AI; không tính nhiều vòng cùng người thành nhiều mẫu độc lập.
