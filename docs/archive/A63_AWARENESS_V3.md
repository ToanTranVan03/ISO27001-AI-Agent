# A.6.3 — hồ sơ nhận thức ABC v3

Đây là bộ dữ liệu tổng hợp mới, tách bộ ABC lịch sử. Không sửa kết quả 112/113
trước đây; không dùng điểm hồ sơ này thay nhãn chuyên gia AC06.

Reader phân biệt hồ sơ đào tạo, bộ đề/bài làm và điểm nhận thức do nguồn khai báo.
Chính sách `training-policy-v2` có thể khai báo `awareness_minimum_score`; nếu có,
phải có `awareness_score` nhất quán của cùng lần làm bài, đúng người/kỳ. Thiếu
điểm, điểm sai miền, mâu thuẫn hoặc nguồn hết hạn giữ Chưa đủ bằng chứng. Điểm
dưới ngưỡng là Không đạt cho tiêu chí nhận thức, độc lập với hoàn thành đào tạo.

Ngưỡng 80 trong fixture là chính sách nghiên cứu của tenant giả lập, tham chiếu
ví dụ §5.5 đặc tả; không phải ngưỡng ISO. Điểm LMS mô phỏng không chứng minh
chất lượng ngữ nghĩa câu trả lời hoặc thay đổi hành vi người thật.

## Chạy lại từ thư mục gốc

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_training_awareness.py tests/test_awareness_trial_v3.py
$env:ISO_AWARENESS_V3_TRIAL = '1'
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --real-model qwen2.5:7b --output work/a63-v3-moi
```

Cần Docker Desktop, Ollama với model đã cài và frontend được build theo README.
Thư mục đầu ra phải mới. Runner tạo DB thử riêng, không seed DB vận hành, lưu
JSON/PDF/Excel, trace và hai video sau khi đăng nhập; tự dọn container thử khi xong.

Mười ca: đủ nguồn, chỉ có hồ sơ đào tạo, chưa hoàn thành đào tạo, điểm nhận thức
thấp, sai nhân viên, hết hạn, mâu thuẫn, thiếu phòng ban, trước và sau bổ sung.
Trường hợp chỉ có đào tạo được nộp bổ sung đúng tệp CSV theo hash đã khóa rồi
đánh giá lại; registry, hash cũ và kết quả trước không bị ghi đè.

Không tự công nhận 113/113 từ việc có hai dòng tiêu chí A.6.3. Cần đối chiếu
manifest và kết quả từng tiêu chí; độ phủ thử nghiệm không phải tỷ lệ tuân thủ.
