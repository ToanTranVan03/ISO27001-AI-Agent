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

Chính sách phải có `policy_scope.target_id`, `effective_at`, `expires_at`, cùng đích
và thỏa `effective_at <= observed_at < expires_at`. Các kỳ rà/khóa/signature được
so tại thời điểm đo; một ngày rà cũ trước hạn không tự chứng minh còn hiệu lực.
Hai hash phải là 64 ký tự hex hợp lệ. Hai nguồn khác giá trị cùng trường/phiên bản
vẫn cần thẩm định, kể cả khi cả hai riêng lẻ đều qua ngưỡng.

`record_rows` tùy chọn giữ mã hồ sơ, trường, giá trị, đích, thời điểm, xuất xứ và
người ghi; A.6 thêm subject_id, A.7 thêm site_id/asset_id/inspection_id/confirmed_by.
Nếu đồng thời có facts, hai phần phải khớp. Đây là đối chiếu hồ sơ nộp, chưa xác
thực chữ ký, danh tính người kiểm tra hoặc việc quan sát vật lý thực sự xảy ra.

Không áp dụng chỉ đến từ quyết định phạm vi của runtime được phân quyền, không
đến từ trường `applicable` trong tài liệu. Nguồn mô phỏng và nhận định kỹ thuật
không tự thành thẩm định chuyên gia, quyết định SoA hoặc xác nhận quan sát vật lý.

Đã đồng bộ tên A.7.5. Nhãn HIGH_AUTO cũ được giữ ở declared_automation_level;
automation_level hiện là SEMI_AUTO vì kết luận đầy đủ cần kiểm nguồn và con người.
deterministic_rule liên kết registry thực; DB mới lưu liên kết này khi seed.
Không sửa ngược bản ghi đánh giá hoặc quyết định lịch sử của DB đang phục vụ demo.

Fingerprint thẩm định bao gồm nội dung registry, không chỉ tên phiên bản. Thay luật
làm thẩm định cũ mất tính hiện hành; lịch sử vẫn còn. JSON từng lượt lưu hash profile
và binding nguồn/đích/thời điểm/chính sách. SoA xuất giữ SUPPLIED_RECORD_FIELDS_ONLY,
nhãn mô phỏng và cờ không xác nhận toàn control. Kết luận hai trường không bị nâng
thành kết luận ISO chỉ vì xuất sang SoA.

Nếu cùng lượt có nguồn ngoài protocol mà bộ luật chưa diễn giải được, giữ Chưa đủ
bằng chứng và liệt kê `uninterpreted_source_ids`. Không để một bản tổng hợp có cấu
trúc âm thầm thay thế danh mục hoặc tài liệu khác. Khi toàn bộ nguồn không dùng
protocol mới, giữ luồng đánh giá gốc; không đổi evaluator cũ chỉ vì định dạng tài liệu.

Kiểm thử nền: `python -m pytest -q tests/test_control_matrix.py`.
56 mã đều có ca đạt, không đạt, một phần, thiếu trường, mâu thuẫn và không áp dụng
có quyết định tin cậy; thêm ca sai scope, thời gian và kiểu dữ liệu.
Đây là nghiệm thu bộ luật trên hồ sơ tổng hợp, không tăng số probe endpoint (vẫn 18).

## Đường dùng ứng dụng

Tổng quan 56 control → chọn mã → mục 01 → Bộ luật hồ sơ → tải mẫu trống, điền
dữ kiện và chính sách → nộp nguồn → Agent đánh giá hồ sơ đã thu → Mở báo cáo lượt
này. Phần đối chiếu ghi từng phép so, giá trị, thiếu hụt và cách bổ sung; nút
Mở nguồn viện dẫn tải bản gốc qua quyền của đợt. Trace và JSON gốc vẫn mở được.
Không thay evaluator cũ của A.5 hoặc nguồn A.8.8/A.8.19 không dùng protocol này.

Nguồn đánh dấu mô phỏng được lưu `is_synthetic=true` xuyên suốt. Chỉ runner DB
cô lập cho phép dùng loại nguồn đó ở chế độ chỉ đọc hồ sơ nộp; đợt chính vẫn
loại nguồn mô phỏng khỏi mẫu số nguồn vận hành. Bảng độ phủ tách A.6/A.7/A.8,
luật hồ sơ, probe đại diện, nguồn mô phỏng/vận hành và thẩm định hiện hành.

Thử ba vai trò không có nghĩa tự thẩm định cho đợt chính: ở lab, tài khoản thử
khác tài khoản nộp ghi Chưa đủ bằng chứng theo tiêu chí toàn control, admin thử
ghi kế hoạch áp dụng, SoA xuất ra vẫn DRAFT_NOT_APPROVED. Kết quả hai phép so
đạt chỉ áp dụng hợp đồng hồ sơ, không tự đổi kết luận của người thẩm định.
