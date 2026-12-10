# Chấm độc lập AC06 — câu trả lời A.6.3/A.6.8

Gói riêng AC06 gồm 9 câu trả lời tổng hợp đã khóa, câu hỏi gốc tình huống kỹ thuật trên React, rubric `project-phishing-awareness-v1`, manifest SHA-256, hướng dẫn và phiếu CSV trống 27 dòng (9 câu × 3 ý). Mã trung tính, thứ tự đã xáo; không đưa nhóm ca, nhãn thiết kế, kết quả máy, cặp tương đương hoặc giải thích đáp án vào ZIP. Đây là dữ liệu mô phỏng; không đánh giá năng lực nhân viên thật.

Tạo từ gốc repo bằng `python prepare_ac06_handoff.py work/ac06-review.zip`. Kiểm bằng `python -m pytest -q tests/test_ac06_handoff.py`. Script từ chối ghi đè gói cũ. Nguồn nhãn thiết kế dùng cho kiểm thử ở máy điều phối; người chấm chỉ nhận ZIP.

Bản đã chuẩn bị trên máy: `work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip`. Phiếu bên trong là **phieu-ac06.csv**. Nơi nhận: `work/ac06-1210/phieu-da-dien/`. Người chấm ghi nhãn `present`, `absent` hoặc `unclear` theo ý nghĩa câu trả lời, đoạn trích nguyên văn từ `cases.json`, lý do, danh tính thực và giờ bắt đầu/nộp có múi giờ. Khai trung thực đã xem kết quả/đáp án của chính bộ này hay chưa; không dùng phiếu tham khảo làm nhãn độc lập.

Hiện chưa nhận phiếu chuyên gia AC06; mức đồng ý để trống. Bộ 6/6 hồi quy, 3/3 câu mới, 3/3 cặp tương đương là kết quả so với đáp án thiết kế đã lưu, tách khỏi nhãn chuyên gia. ZIP A.8.8 của lượt a8cb2edc vẫn dùng riêng cho hai tiêu chí A.8.8.
