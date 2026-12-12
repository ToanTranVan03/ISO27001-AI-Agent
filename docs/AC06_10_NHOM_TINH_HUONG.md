# AC06 · mở rộng 10 nhóm tình huống §9.2

Đặc tả v1.0 §9.2 yêu cầu 10 nhóm. Trước thay đổi này, luồng React có ba biến thể
phishing theo vai trò, nhưng cùng một rubric nhận diện/thao tác/báo cáo. Các nhóm
còn lại chưa có bộ câu hỏi và rubric riêng trong luồng đó.

| Nhóm | Trước | Phần triển khai mới |
| --- | --- | --- |
| Phishing | Ba biến thể cùng rubric | Rubric có phiên bản, câu tương đương và bài học |
| USB đáng ngờ | Chưa có rubric riêng | Nhận nguồn USB, không kết nối, báo đầu mối |
| Làm việc từ xa | Chưa có rubric riêng | Rủi ro mạng, phương tiện được duyệt, hỗ trợ nội bộ |
| Mất laptop | Chưa có rubric riêng | Rủi ro dữ liệu, mã thiết bị/thời điểm, thông báo |
| Báo cáo sự kiện | Chưa có rubric riêng | Hoạt động lạ, giữ bằng chứng, báo cáo |
| Mật khẩu/MFA | Chưa có rubric riêng | Yêu cầu không khởi tạo, bảo vệ mã, báo cáo |
| Chia sẻ trái phép | Chưa có rubric riêng | Quyền người nhận, chưa gửi khi thiếu quyền, đầu mối |
| Tài liệu nhạy cảm | Chưa có rubric riêng | Phân loại, kho và quyền được duyệt, hỏi chủ nguồn |
| Màn hình an toàn | Chưa có rubric riêng | Người tiếp cận, khóa máy, hỗ trợ khi cấu hình lỗi |
| Nghỉ việc/bàn giao | Có luồng bàn giao riêng | Phỏng vấn nghĩa vụ, biên nhận, phối hợp HR/IT |

Ngân hàng: [configs/interview_scenarios.json](../configs/interview_scenarios.json).
Đây là **rubric nghiên cứu**, không phải nội dung ISO được cấp phép hoặc nhãn chuyên gia.
Mỗi hồ sơ giữ bản chụp rubric. Qwen nhận đúng mô tả của nhóm; lượt kiểm nghĩa dùng cùng mô tả.
Các hồ sơ cũ không chọn nhóm vẫn dùng hành vi cũ để giữ tương thích; CLI phỏng vấn cũ
không được coi là đã tự chuyển sang ngân hàng React này.

## Đường thao tác

Tư vấn mở **Doanh nghiệp → Nhân viên thực hiện → Giao yêu cầu → Tình huống luyện tập**.
Chọn một mẫu §9.2 và giao cho nhân viên đã gán. Nhân viên nộp câu trả lời gốc;
khi có ý chưa nhận ra, màn hình hiện câu hỏi bổ sung và nút **Trả lời câu hỏi bổ sung**.
Giới hạn ba lượt; giữ toàn bộ câu gốc, câu hỏi đã dùng, actor và nhận xét.
Người phụ trách có thể dùng bài học/câu kiểm tra lại của nhóm, nhưng phải tự giao bài.
Nhân viên tự ghi hoàn thành, sau đó mới trả lời tình huống tương đương.
Người khác thẩm định riêng; không biến từ khóa hoặc nhận xét Qwen thành quyết định đạt.

Từ khóa chỉ gợi ý. Kiểm từ có ranh giới và phủ định ngay trước từ khóa giúp tránh
nhận “không báo IT” thành báo cáo tích cực; không tuyên bố đây là bộ hiểu mọi phủ định tiếng Việt.
Qwen trích không đúng nguyên văn, kiểm nghĩa không đủ hoặc thiếu viện dẫn vẫn được hiển thị
riêng. Không viện dẫn không có nghĩa là absent. Người thẩm định giữ quyền kết luận.
Đề kiểm tra lại được ẩn với nhân viên trước khi hoàn thành bài được giao.

## Chạy lại từ thư mục gốc

Cần Docker/PostgreSQL lab, Ollama có `qwen2.5:7b`, dependency và frontend đã build theo README.
Hai bộ câu trả lời/nhãn thiết kế nằm trong `frontend-react/tests/training-scenario-*.json`;
runner chỉ gửi câu hỏi, câu trả lời và rubric công bố cho Qwen, không gửi nhãn thiết kế.
Dùng thư mục đầu ra mới mỗi lần.

Hash phiếu thử lịch sử giữ nguyên byte gốc. Bộ đối chiếu kiểm đúng một trong hai dạng
LF/CRLF của cùng fixture đã lưu để bản clone Linux đọc được biên nhận Windows; không
chấp nhận thay câu trả lời, mã dòng, nhãn thiết kế hoặc question dưới danh nghĩa đổi xuống dòng.

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --training --training-topics basic --headed --artifact-dir work/ac06-topics-new --output work/ac06-topics-new/final.json
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --training --training-topics adversarial --headed --artifact-dir work/ac06-topics-negative-new --output work/ac06-topics-negative-new/final.json
```

Không có `--keep-training` thì runner dọn DB thử. Có thể thêm cờ đó trên Windows để giữ demo;
tài khoản nằm ở kho cục bộ DPAPI. Không dùng tài khoản hoặc dữ liệu đợt chính.
Kết quả model mới không bổ sung nhãn vào ZIP AC06 v2 cũ (9 câu/27 ý), không nhập kho chuyên gia.
Chỉ xét PASS theo điều kiện nghiệm thu và nhãn độc lập thực nhận.
