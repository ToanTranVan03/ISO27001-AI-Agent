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

Ngân hàng: [configs/interview_scenarios.json](../../configs/interview_scenarios.json).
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

## Kết quả thực chạy · 12/12/2026

Nền đo `54debbf` cộng diff AC06 đang nghiệm thu; mã chức năng chốt ở `5cdeaf4`, sửa hash LF/CRLF ở `e90e5a1`. Không gọi đây là phép đo trên một checkout sạch của commit mới. Bộ cơ bản giữ phản hồi trước sửa gợi ý từ khóa; cột phát lại dùng heuristic cuối, không gọi lại Qwen. Bộ đối chứng sau đó dùng heuristic đã sửa. Manifest mã của lượt đối chứng được giữ trong bản xuất.

[Mở 30 câu cơ bản và nguồn gốc](../defense/ac06-ten-topics-basic-1212.html) · [Mở 21 câu sai/mâu thuẫn và nguồn gốc](../defense/ac06-ten-topics-adversarial-1212.html). Mỗi trang tải được đúng JSON gốc và hash, không cần API hoặc thư mục work.

| Nhóm | Từ khóa lúc chạy → phát lại | Qwen thô khớp / ý có trích nguyên văn, so được | Chưa viện dẫn | Trích sai | HUMAN_REVIEW |
| --- | --- | --- | --- | --- | --- |
| phishing | 8/9 → 9/9 | 5/6 | 2 | 1 | 3/3 |
| suspicious_usb | 8/9 → 9/9 | 5/8 | 1 | 0 | 3/3 |
| remote_work | 8/9 → 9/9 | 3/4 | 5 | 0 | 3/3 |
| lost_laptop | 7/9 → 8/9 | 4/5 | 3 | 1 | 3/3 |
| reporting_incident | 8/9 → 9/9 | 5/6 | 3 | 0 | 3/3 |
| password_mfa | 8/9 → 9/9 | 5/6 | 2 | 1 | 3/3 |
| unauthorized_sharing | 8/9 → 9/9 | 5/6 | 3 | 0 | 3/3 |
| sensitive_docs | 8/9 → 9/9 | 1/3 | 6 | 0 | 3/3 |
| secure_screen | 8/9 → 9/9 | 1/2 | 5 | 2 | 3/3 |
| offboarding | 8/9 → 9/9 | 3/5 | 3 | 1 | 3/3 |

Bộ cơ bản: **30 câu ban đầu**, 10 lượt trả lời bổ sung qua React, 10 lượt bài học/hoàn thành/kiểm tra lại bằng vai trò thử. Thẩm định 10 hồ sơ nhóm mới dùng quyết định thử yêu cầu thêm thông tin, không tuyên bố cả 10 nhóm đã đạt. Ca đào tạo chính riêng vẫn đi đủ đến REVIEWED; báo cáo tải về khớp PostgreSQL, hoàn thành sớm bị chặn 409.

Từ khóa từ **79/90** thành **89/90** khi phát lại: sửa nhận nhầm “không báo IT/SOC”; còn câu mất laptop diễn đạt “cung cấp ... cho IT” mà từ khóa chưa nhận báo cáo. Qwen thô khớp **37/51** ý có trích nguyên văn và so được, **33** ý chưa viện dẫn và **6** trích sai. Kiểm nghĩa hỗ trợ **33 ý, khớp 33/33** với nhãn thiết kế, không phải độ đúng toàn bộ 90 ý. Chỉ **7/30** câu có đủ ba viện dẫn nguyên văn để so toàn câu; **5/7** câu đó khớp cả ba ý. Cả **30/30** nhận xét vẫn HUMAN_REVIEW.

Bộ bổ sung đã khóa trước gọi model: 10 câu sai, 10 câu mâu thuẫn và một câu để kiểm đường trả lời bổ sung. **21/21** đi qua React/Qwen, không lỗi provider; **21/21 HUMAN_REVIEW**. Hai ý an toàn/báo cáo trong mỗi câu mâu thuẫn có nhãn thiết kế unclear, không ép thành true/false: loại **20 ý** này khỏi so nhị phân. Từ khóa khớp **43/43** ý so được; Qwen thô **10/15** ý có viện dẫn hợp lệ và so được; **27** ý chưa viện dẫn, **7** trích sai; kiểm nghĩa hỗ trợ **9 ý, khớp 9/9**. Không có câu nào đủ ba nhãn nguyên văn và không mơ hồ để tính khớp cả câu (N/A).

Đây là kiểm thử phát triển trên dữ liệu tổng hợp, không phải phép đo độc lập đã đủ cỡ mẫu. Các ý không viện dẫn không suy thành absent; cùng kết luận vẫn phải xem trích dẫn. Ví dụ `suspicious_usb-negated` cho thấy Qwen có thể trích nguyên văn nhưng gắn nhãn tích cực sai; `secure_screen-complete` có thể hiểu ý nhưng trích sai nguyên văn. Mở chi tiết để thấy cả đề xuất thô, kiểm nghĩa và cờ thẩm định.

Hai lượt Edge đạt **1/1** mỗi lượt, log lần lượt ghi khoảng **5,7 phút** và **2,7 phút** cho toàn bộ bộ thử, không phải thời lượng diễn tập của Toàn. Tổng Python **885 đạt**, 8 PostgreSQL skip ở lệnh mặc định; chạy riêng **8/8 PostgreSQL**, **28/28 JavaScript**, lint/build, Ruff và mypy đạt. Sau sửa hash chỉ chạy lại nhóm liên quan; không cộng thành nhãn chuyên gia. Giữ AC06 IN_PROGRESS, chuyên gia **0/27**, A.8.8 **0/2**, checklist **11/15**.



Đã mở lại hai bản xuất trên Edge, tải JSON gốc và kiểm hash, tải lại trang thành công.
Ngân hàng cũng đã hiện trên ứng dụng chính cổng 8000; chỉ chọn thử bản nháp, không nộp hồ sơ vào đợt chính.
Kiểm một lần đầu vào thật: thư mục AC06 trống, A.8.8 chỉ có hai phiếu tham khảo cũ.
API chính vẫn ghi zlib1g AWAITING_VERIFICATION, 0 kết luận mới, 6 tài liệu tham chiếu;
SoA 19/56 nguồn ngoài preset, 18/56 đọc được, 37/56 còn thiếu, 0 thẩm định và 0 quyết định áp dụng.
Không thay trạng thái các hồ sơ này bằng kết quả diễn tập mới.
