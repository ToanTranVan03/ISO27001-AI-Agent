# Đối chiếu hồ sơ có cấu trúc cho 56 control

Nền `de89f34`. Registry `control-record-rules-v1` trong
`configs/control_record_rules.json` đăng ký các trường đối chiếu riêng theo nghiệp vụ.
Đây là rubric nghiên cứu, không phải nội dung chuẩn ISO được cấp phép.

Các phép so cố định: quan hệ tập hợp đối tượng/quyền/biên nhận; phiên bản và hash;
thứ tự thời gian; số đo so với ngưỡng chính sách truyền vào. Không chạy biểu thức
hoặc lệnh do tài liệu/LLM sinh. Không nhận kết luận Boolean do người nộp tự gán.

Nguồn dùng protocol `control-record-evidence-v1`, đúng assessment/control/target,
có origin_reference, policy_version, observed_at và valid_until có múi giờ,
rules_version, is_synthetic, facts và policy. Trường bắt buộc thiếu, sai kiểu,
hết hạn, sai đợt, mâu thuẫn nguồn/đích/phiên bản thành Chưa đủ bằng chứng.
Mỗi kết quả ghi rõ mã nguồn, đường trường và hai giá trị đã so.

Không áp dụng chỉ đến từ quyết định phạm vi của runtime được phân quyền, không
đến từ trường `applicable` trong tài liệu. Nguồn mô phỏng và nhận định kỹ thuật
không tự thành thẩm định chuyên gia, quyết định SoA hoặc xác nhận quan sát vật lý.

Đã đồng bộ tên A.7.5. Nhãn HIGH_AUTO cũ được giữ ở declared_automation_level;
automation_level hiện là SEMI_AUTO vì kết luận đầy đủ cần kiểm nguồn và con người.
deterministic_rule liên kết registry thực; DB mới lưu liên kết này khi seed.
Không sửa ngược bản ghi đánh giá hoặc quyết định lịch sử của DB đang phục vụ demo.

Kiểm thử nền: `python -m pytest -q tests/test_control_matrix.py`.
56 mã đều có ca đạt, không đạt, một phần, thiếu trường, mâu thuẫn và không áp dụng
có quyết định tin cậy; thêm ca sai scope, thời gian và kiểu dữ liệu.
Đây là nghiệm thu bộ luật trên hồ sơ tổng hợp, không tăng số probe endpoint (vẫn 18).
