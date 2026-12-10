# Chấm độc lập AC06 — câu trả lời A.6.3/A.6.8

Gói riêng AC06 gồm 9 câu trả lời tổng hợp đã khóa, câu hỏi gốc tình huống kỹ thuật trên React, rubric `project-phishing-awareness-v1`, manifest SHA-256, hướng dẫn và phiếu CSV trống 27 dòng (9 câu × 3 ý). Mã trung tính, thứ tự đã xáo; không đưa nhóm ca, nhãn thiết kế, kết quả máy, cặp tương đương hoặc giải thích đáp án vào ZIP. Đây là dữ liệu mô phỏng; không đánh giá năng lực nhân viên thật.

Tạo từ gốc repo bằng `python prepare_ac06_handoff.py work/ac06-review.zip`. Kiểm bằng `python -m pytest -q tests/test_ac06_handoff.py`. Script từ chối ghi đè gói cũ. Nguồn nhãn thiết kế dùng cho kiểm thử ở máy điều phối; người chấm chỉ nhận ZIP.

Bản đã chuẩn bị trên máy: `work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip`. Phiếu bên trong là **phieu-ac06.csv**. Nơi nhận: `work/ac06-1210/phieu-da-dien/`. Người chấm ghi nhãn `present`, `absent` hoặc `unclear` theo ý nghĩa câu trả lời, đoạn trích nguyên văn từ `cases.json`, lý do, danh tính thực và giờ bắt đầu/nộp có múi giờ. Khai trung thực đã xem kết quả/đáp án của chính bộ này hay chưa; không dùng phiếu tham khảo làm nhãn độc lập.

Hiện chưa nhận phiếu chuyên gia AC06; mức đồng ý để trống. Bộ 6/6 hồi quy, 3/3 câu mới, 3/3 cặp tương đương là kết quả so với đáp án thiết kế đã lưu, tách khỏi nhãn chuyên gia. ZIP A.8.8 của lượt a8cb2edc vẫn dùng riêng cho hai tiêu chí A.8.8.

## Nhận phiếu và đối chiếu từng ý

Lệnh chạy từ gốc repo, sau khi đặt phiếu thật vào thư mục nhận. Lần đầu không thêm cờ xác nhận để xem lỗi từng dòng/cột:

```powershell
.\.venv\Scripts\python.exe receive_ac06.py --returned work/ac06-1210/phieu-da-dien/phieu-ac06.csv --store work/ac06-1210/ket-qua-chuyen-gia
```

Sau khi điều phối viên xác minh danh tính, chuyên môn và điều kiện chưa xem đáp án/kết quả của chính bộ này, nhập và đối chiếu bằng:

```powershell
.\.venv\Scripts\python.exe receive_ac06.py --returned work/ac06-1210/phieu-da-dien/phieu-ac06.csv --store work/ac06-1210/ket-qua-chuyen-gia --confirm-reviewer --system-results work/ac06-intake-1210/system-results.json --comparison-output work/ac06-1210/ket-qua-chuyen-gia/doi-chieu.json
```

Thay tên CSV bằng tên thực tế người chấm gửi. Không sửa bản gốc; bộ nhận lưu bản sao theo SHA-256 và giữ nhãn đã khóa. Không có cờ xác nhận thì chỉ sàng lọc/lưu bản gốc, chưa ghi nhãn chuyên gia. Lỗi được báo bằng số dòng, cột và lý do; mã thoát 1 khi còn dòng lỗi/thiếu hoặc xung đột. Phiếu có dòng hợp lệ được xử lý riêng; không gợi ý đổi nhãn để khớp máy. Nhập lặp đúng phiếu hoặc nhãn đã có không tăng số nhãn. Phiếu mới sửa khác nhãn đã khóa bị báo xung đột, giữ nhãn trước để người có thẩm quyền xử lý.

`citation` ghi `C01.answer: đoạn nguyên văn` (thay mã ca tương ứng). Có thể viện dẫn câu gốc để giải thích ý chưa được nói; không viện dẫn câu hỏi như câu trả lời. Giữ đủ 27 cặp trong mẫu. Ngày giờ phải có múi giờ, nộp sau bắt đầu và không ở tương lai. Gói/rubric/nguồn được kiểm lại bằng manifest và SHA-256 ZIP v2 đã khóa; không tạo lại ZIP khi nhận phiếu.

Bảng điều phối gồm câu trả lời gốc, từng ý từ khóa, trạng thái/mã lượt/trích dẫn Qwen và nhãn chuyên gia. Chỉ mở sau khi người chấm khóa phiếu. Mức đồng ý với **từ khóa** và với các ý **Qwen thực sự viện dẫn hợp lệ** có mẫu số riêng; Qwen bỏ viện dẫn không tự suy thành nhãn absent. Khi không có nhãn hợp lệ, tỷ lệ để trống. Bảng tạo cả JSON và HTML; dữ liệu đầu vào hệ thống được giữ bằng hash. Bản snapshot cục bộ hiện có tại `work/ac06-intake-1210/system-results.json` lấy từ hồ sơ lab đã chạy, chỉ dùng cùng câu hỏi và câu trả lời của ZIP v2. Máy khác cần xuất lại snapshot hồ sơ tương ứng.

Kiểm ngày 10/12: nhận phiếu **dữ liệu thử** đủ 27 dòng, nhập lặp thêm 0 nhãn; phát hiện thiếu/trùng/sai mã, thiếu ô, sai hash, trích dẫn sai, giờ sai và điều kiện độc lập chưa đạt. 17 test liên quan đạt trên bản sửa cách ly kho. Dữ liệu thử ở `work/ac06-intake-1210/lab/`, dùng cờ `--test-data`, không ghi vào kho thật và không tính nhãn chuyên gia. Phiếu thật vẫn chưa có: **0/27**, mức đồng ý trống, AC06 giữ IN_PROGRESS. Bảng máy hiện tại ở `work/ac06-intake-1210/comparison.html`; hồ sơ React vẫn HUMAN_REVIEW ở phản hồi trích sai, kiểm tra lại Qwen viện dẫn hai ý trong khi từ khóa nhận ba ý. A.8.8 tiếp tục dùng ZIP/hai tiêu chí riêng.

**Cách ly kho:** kiểm gói và chế độ thử/thật trước khi lưu bản sao CSV vào kho đã có. Lệnh dùng sai chế độ bị chặn, không thêm tệp hoặc đổi ledger trong kho. Có kiểm thử so sánh toàn bộ tệp trước–sau cho tình huống này.
