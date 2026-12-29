# Reader có tọa độ và đối chiếu chi tiết · 12/12/2026

Nền d7d9303. Giai đoạn chiều sâu vẫn IN_PROGRESS, chưa coi toàn bộ yêu cầu đã xong.
Luồng nộp nguồn giữ source_locations trong extracted_text: XLSX sheet/ô/dòng/cột,
CSV dòng kết thúc/cột (kể cả nội dung nhiều dòng), JSON Pointer, PDF trang, DOCX
đoạn/bảng/ô, TXT/log/config dòng. Mỗi tập vị trí có tên tệp, SHA-256, phiên bản reader,
đợt/control/thời điểm khai báo. Phiên bản tài liệu chưa biết giữ null, không tự xác thực
nhân viên hoặc tài sản chỉ từ nội dung khai báo. Bản gốc và hash vẫn ở luồng cũ.

Không chạy công thức XLSX, macro hoặc chỉ thị trong tài liệu. Chặn khóa JSON trùng,
giá trị không hữu hạn, CSV lệch số cột, vượt giới hạn kích thước/độ sâu/số vị trí.
PDF quét không có OCR chưa được biến thành dữ kiện xác thực.

Luật subset ghi problematic_ids, React hiện danh sách đối tượng chưa đáp ứng.
Ca tổng hợp A.6.3: danh sách50 người, có47 hồ sơ hoàn thành → chỉ NV048/NV049/NV050,
kết luận một phần khi tiêu chí điểm kiểm tra lại đạt. Nếu facts tổng hợp khác
record_rows, lỗi chỉ thêm/bớt các mã đối tượng, không tin bản tổng hợp thay chi tiết.

Chạy: `python -X utf8 -m pytest -q tests/test_located_reader.py tests/test_source_intake.py tests/test_control_matrix.py tests/test_control_matrix_graph.py`.
Đây là kiểm thử kỹ thuật với dữ liệu tổng hợp, chưa phải nhãn chuyên gia hoặc lượt
Qwen mới. Chưa công bố mở rộng18 probe Docker hoặc3 hồ sơ Qwen đã có.

Còn thực hiện: mapping theo đối tượng đầy đủ A.6/A.7/A.8; reader nghiệp vụ cho
repository/SAST/CI/SLA; checkpoint chạy model56 ca; nghiệm thu khắc phục ba nhóm
và PDF/Excel chi tiết. Checklist11/15, chuyên gia0/27 và0/2 giữ nguyên.
