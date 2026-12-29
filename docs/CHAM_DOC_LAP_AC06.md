# Chấm độc lập AC06 — câu trả lời A.6.3/A.6.8

**Bổ sung 13/12:** tạo Excel trống từ ZIP đã khóa và chuyển lại CSV bằng
`scripts/review_workbook.py`; xem [cách dùng và giới hạn](archive/verification/FINAL_BUSINESS_VALIDATION_1213.md#phiếu-excel--không-sửa-hai-zip-đã-khóa).
ZIP v2 giữ nguyên; converter không nhập phiếu hoặc xác nhận độc lập thay người chấm.

**Bản clone mới:** dùng `python -X utf8 scripts/check_intake.py --output work/intake-portable` rồi mở `work/intake-portable/ac06-result.html`. Runner đã nằm trong Git và tự tạo toàn bộ dữ liệu mô phỏng; lệnh `work/intake-e2e-1211/run_trials.py` của lần thử trước chỉ có trên máy điều phối. [Nghiệm thu bản sạch và giới hạn](NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md). Không dùng snapshot mô phỏng này để tính đồng ý chuyên gia hoặc thay kết quả Qwen đã lưu.

## Nghiệm thu nhận phiếu → đối chiếu → mở bằng chứng · 11/12/2026

Nền `adbb19d`. Đã tái hiện lỗi CLI: `--test-data` nhận đủ 27 dòng vào kho thử, nhưng bước tạo đối chiếu từ chối kho đó. Sửa bằng chế độ đối chiếu thử **tường minh**, chuyển đúng cờ từ CLI; kho thử/thật hoặc gói khác nhau vẫn bị chặn. Không dùng `--confirm-reviewer` cho lượt thử. JSON/HTML ghi `test_data=true`, 27 nhãn thử, **0 nhãn chuyên gia**, mức đồng ý chuyên gia trống. Không nới điều kiện nhập phiếu thật.

Đã chạy từ kho trống: nhận **27/27**, lần đầu thêm 27, nhập lại thêm **0**, tổng vẫn 27. Snapshot gốc và CSV trả về giữ nguyên hash. Từ khóa khớp **27/27**, đề xuất thô Qwen khớp **18/19** ý có viện dẫn; 8 ý không viện dẫn không suy thành absent. Cả chín nhận xét vẫn HUMAN_REVIEW, nên số nhận xét ADVISORY so được là 0. Đây là số đo **trên phiếu thử**, không phải đồng ý chuyên gia.

Bảng mới hiện nhãn/căn cứ/lý do trên phiếu, từ khóa, đề xuất thô, trạng thái Qwen, giải thích đối chiếu và nút **Mở bằng chứng C06 · safe_response**. Bấm để đọc câu hỏi/câu trả lời gốc, đoạn trích trên phiếu, lý do phủ định, mã lượt và phản hồi Qwen nguyên gốc; rubric mở ngay trên cùng trang. Dòng C06/report giữ NOT_CITED và chưa gán nhãn Qwen dù phiếu có nhãn. Edge đã mở cả hai dòng và đối chiếu JSON xuất. Không gọi lại Qwen hay sửa lịch sử phỏng vấn.

Kết quả trên máy: `work/intake-e2e-1211/ac06-result.html`, `ac06-result.json`, `ac06-first.json`, `ac06-repeat.json`, `ac06-ui-check.json`. CSV và kho thử nằm cùng thư mục này, ngoài thư mục chuyên gia. **36/36** kiểm thử liên quan đạt, gồm chặn lẫn kho, phiếu lỗi, nhập trùng, giữ mẫu số và mở căn cứ. AC06 vẫn IN_PROGRESS, chuyên gia **0/27**, checklist **11/15 PASS**.

Lệnh tái lập từ gốc, dùng đúng phiếu thử đã lưu trên máy này:

```powershell
.\.venv\Scripts\python.exe receive_ac06.py --returned work/intake-e2e-1211/phieu-ac06-du-lieu-thu.csv --store work/intake-e2e-1211/ac06-lab-final --test-data --system-results work/ac06-intake-1210/system-results.json --comparison-output work/intake-e2e-1211/ac06-result.json
```

Máy khác cần phiếu thử và snapshot đúng gói đã được điều phối viên chuẩn bị; không giả định có sẵn work/. Không đặt phiếu thử vào hộp nhận phiếu chuyên gia. Người chấm thật chỉ nhận ZIP chấm mù, không nhận các bảng điều phối này trước khi khóa phiếu.

## Đánh giá kỹ thuật Codex · 11/12/2026

Đã chấm bản sao đủ **27/27 dòng** từ ZIP v2, theo đúng rubric và mã trong phiếu. Người chấm là **Codex**, khai `seen_system_result=yes`: ngữ cảnh phiên đã chứa kết quả cũ. Phiếu được lưu và khóa SHA-256 trước khi mở lại snapshot từ khóa/Qwen để đối chiếu. Đây là độ phủ đánh giá AI tham khảo; **không phải nhãn chuyên gia độc lập**. AC06 giữ `IN_PROGRESS`, chuyên gia **0/27**, tỷ lệ đồng ý và thời lượng chuyên gia để trống.

| Phép đối chiếu | Kết quả | Mẫu số và giới hạn |
| --- | --- | --- |
| Codex với từ khóa | **27/27** nhãn khớp | Cùng 9 câu, cùng câu hỏi và rubric; ghép bằng hash câu hỏi/câu trả lời. |
| Codex với đề xuất thô Qwen | **18/19** ý có viện dẫn khớp | Qwen chỉ gắn viện dẫn cho 19 ý; 8 ý bị bỏ không được suy thành `absent`. |
| Nhãn Qwen được dùng như kết luận đã chấp nhận | **0** mục so được; tỷ lệ trống | Cả 9 phản hồi đã lưu đều ở `HUMAN_REVIEW`, không đổi thành 27 nhãn cuối. |
| Kiểm viện dẫn | Codex **27/27** trích dẫn mở lại được; Qwen **19/19** trích dẫn có nguyên văn | Một trích dẫn Qwen có nguyên văn nhưng phủ định hành động an toàn, nên không hỗ trợ ý được gắn. Trùng chuỗi chưa chứng minh đúng ngữ nghĩa. |

Không thấy trường hợp nhãn khớp nhưng trích dẫn sai trong bộ 9 câu. Rà riêng hai phản hồi React ngoài bộ 27 nhãn: phản hồi đầu có hai đoạn Qwen trích không tồn tại trong câu trả lời và vẫn `HUMAN_REVIEW`; phản hồi kiểm tra lại chỉ viện dẫn hai ý, trong khi từ khóa nhận ba ý. Hai ví dụ này không được cộng vào mẫu số 27.

ZIP v2 giữ nguyên SHA-256 `b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707`; manifest, câu gốc, rubric và phiếu trống đều được kiểm lại. Chi tiết điều phối **chỉ lưu cục bộ**, ngoài thư mục nhận chuyên gia: `work/codex-review-20261211/phieu-ac06-Codex-v2.csv`, `doi-chieu-ac06.json`, `doi-chieu-ac06.html`, `vi-du-react-bo-sung.json`. SHA-256 CSV Codex v2: `a90e5864c8b991bc403dd07ccc48d76011961c3908ce1945756e12da03286f91`.

Bản xuất đầu đã khóa trước khi đối chiếu (`phieu-ac06-Codex.csv`, SHA-256 `1a2cbd682745a1e4aa5371ad046625c1a9407df249fccbd9c89656fce0c10a66`) vẫn giữ nguyên. Bản CSV v2 chỉ sửa cách biểu diễn hai cột giờ sang ISO 8601 có `+07:00`, do bộ xuất đã chuyển thành chuỗi ngày giờ dạng chữ. Đã kiểm từng trường: cùng thời điểm, nhãn, viện dẫn và lý do không đổi sau khi mở kết quả hệ thống. `grade-freeze.json` và `grade-freeze-v2.json` giữ hash của cả hai bản.

Đây là đối chiếu các phản hồi đã lưu trên nền `5ff299d`, không gọi Qwen mới, không nhập phiếu Codex vào kho chuyên gia và không sửa gói chấm mù. Không gửi bảng điều phối cho người chấm trước khi họ khóa phiếu.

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
