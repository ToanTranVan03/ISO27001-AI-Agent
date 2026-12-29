# Nguồn nhân sự cho A.6 · 12/12/2026

## Bổ sung hậu kiểm tên tiêu chí và kỳ nhân sự

Tên tiêu chí mới lấy nguyên văn từ catalog thay vì tên vai trò tệp. Đặc biệt
A.6.2 tách đúng “Hợp đồng lao động có điều khoản an toàn thông tin” và “Nhân viên
đã ký xác nhận”; tên `template` không còn dùng làm nhãn cho trạng thái ký.
React/PDF/Excel có trạng thái từng tiêu chí của từng người. Người sai hệ thống/kỳ
giữ Chưa đủ bằng chứng ở cả dòng chi tiết, không chỉ ở kết luận toàn hồ sơ.

38 bài nguồn nhân sự đạt, gồm bảy ca roster sai kỳ; phát lại21 bộ nguồn đã lưu
không đổi kết luận (không gọi model). Lượt mới A.6.2 qua Edge/Qwen:3/3 đi qua
mapper/khớp thiết kế,9 HTTP200. Biên nhận ở
`work/people-criteria-labels-1212/final.json`, giữ nền835c876 và hash diff thực chạy.
Các trace cũ vẫn giữ nhãn nguyên bản, không sửa dữ liệu lịch sử. Kết quả chuyên gia
vẫn0/27 AC06 và0/2 A.8.8; đây không phải chứng minh chữ ký người thật.
[Mở ca có điều khoản nhưng chưa ký](http://127.0.0.1:57870/#view=scope56&assessment=92baed95-3f65-4a91-a179-ae9c13707f9b&control=A.6.2&job=7ded00ba-04fe-423b-b4e8-3d39ee370715):
tiêu chí điều khoản Đạt, tiêu chí ký Không đạt. Đã mở đúng tên tiêu chí trên Edge
và refresh; PDF/Excel ba bộ giữ cùng các trạng thái. Full suite sau sửa1298 đạt,
tám PostgreSQL skip mặc định; không gọi skip thành PASS.

Tám control A.6 có đường đọc nguồn theo đối tượng trong phạm vi tiêu chí nghiên
cứu: A.6.3 [50 nhân viên và bổ sung ba chứng từ](A63_RAW_SOURCE_ACCEPTANCE_1212.md),
bảy control còn lại dùng `agent_core/people_sources.py`. Không phải xác thực chữ
ký, quan sát hành vi người thật hoặc kết luận đã đáp ứng toàn văn ISO.

| Control | Nguồn được ghép | Phép đối chiếu |
| --- | --- | --- |
| A.6.1 | Danh sách, hồ sơ sàng lọc, xác nhận HR | Mã hồ sơ/người, người rà và thời điểm; không đánh giá tuyển dụng |
| A.6.2 | Danh sách, bản hợp đồng DOCX, bản ghi ký | Điều khoản nguyên văn, hash tài liệu, người ký, tham chiếu/thời điểm ký |
| A.6.4 | Quy trình DOCX, danh sách, biên nhận truyền đạt | Phiên bản/ban hành và biên nhận từng người |
| A.6.5 | Danh sách tài sản/tài khoản, biên nhận trả, bản ghi cắt quyền | Đúng tài sản và đúng tài khoản; yêu cầu cắt quyền không thay trạng thái đã cắt |
| A.6.6 | Danh sách bên ký, NDA DOCX, bản ghi ký/hiệu lực | Người ký, tham chiếu, hash/phiên bản và khoảng hiệu lực |
| A.6.7 | Chính sách DOCX, danh sách thiết bị, cấu hình nộp | Đúng thiết bị, trạng thái mã hóa/VPN; văn bản không thay cấu hình |
| A.6.8 | Biểu mẫu DOCX, danh sách sự kiện gửi, log bên nhận | Cùng event ID, người gửi/nhận và thời điểm; không lấy số tổng hợp thay log |

Mỗi bộ có roster CSV, export CSV nghiệp vụ, tài liệu DOCX khi phù hợp và chính
sách JSON liên kết bằng hash, hệ thống/kỳ/đợt/phiên bản. Không nhập `facts` hoặc
`record_rows`. Ngưỡng và câu điều khoản là chính sách thử, không trích chuẩn ISO.
Thiếu dòng giữ unknown; có bản ghi không ký/còn quyền/mã hóa tắt được phân biệt
với thiếu hồ sơ. Tên tệp không quyết định nhãn.

## Kết quả Qwen và Edge

Nền `2a3ff14` cộng manifest diff trong hai biên nhận cục bộ:

| Thước đo | Lượt đầu bảy control × ba tình huống | Lượt mới riêng A.6.8 |
| --- | ---: | ---: |
| Job hoàn tất | 21/21 | 3/3 |
| Đi qua mapper nguồn và khớp đáp án thiết kế | 18/21 | 3/3 |
| Chỉ so nhãn cuối | 19/21 | 3/3 |
| Ollama HTTP 200 | 60 | 9 |

Lượt đầu ba ca A.6.8 chọn dừng, rồi đọc `read_probe_receipts` không có nguồn mới.
Vì chưa đọc biểu mẫu/log nên chưa đánh giá được bằng mapper. Ca thiếu tình cờ
cùng nhãn unknown với đáp án thiết kế không được tính là đã đọc/đối chiếu nguồn.
Giữ nguyên 21 phản hồi/báo cáo đầu, không thay số liệu bằng lượt sau.

Đã bổ sung **metadata số nguồn theo công cụ** trước khi Qwen chọn: SQL chỉ lấy
loại/xuất xứ, không đọc nội dung, không đưa đáp án. Không ép tên công cụ, đổi
ngân sách ba lần/35 giây hoặc bỏ quyền `finish`. Trong lượt mới, Qwen chọn
`read_configuration`, đọc đủ bốn nguồn của A.6.8. Đây là lượt thử mới, có khác
mã dữ liệu và cách trình bày form; không gọi chênh lệch mẫu số trên là một ước
lượng nhân quả hoặc độ chính xác đối với nhân sự thật.

Qwen chọn công cụ; reader giữ ô/dòng/đoạn/hash; mapper và luật chấm trường hồ sơ;
VERIFY kiểm tổng số/viện dẫn. Phát lại 21 kết quả đã qua mapper trên nguồn đúng
DB bằng mã mới nhất cho kết quả không đổi, không gọi model lại. Điều khoản tự do
khác cách diễn đạt phải thẩm định; không coi một chuỗi nằm trong câu phủ định là
điều khoản đã được xác nhận. Có test phủ định và giữ nguồn DOCX để rà.

## Mở minh chứng

- [Hợp đồng A.6.2](http://127.0.0.1:57395/#view=scope56&assessment=ffe4fef7-c04c-4d38-9525-7891082bcdf7&control=A.6.2&job=f7cd72fa-a18e-472c-b1d4-d5db34774cb6).
- [A.6.8 đọc biểu mẫu và log](http://127.0.0.1:63993/#view=scope56&assessment=89720933-0a63-454d-82a0-a3c47e62121a&control=A.6.8&job=72bcceae-aabd-4c22-8e9f-0e43085a60a3).

Đã mở lại trên Edge, reload và tải DOCX nguồn khớp SHA. PDF/Excel của những ca
đã qua mapper được tải và so mã đối tượng/kết luận/vị trí với JSON. Màn hình mới
hiện “Nguồn đã nộp theo công cụ · chưa đọc nội dung”; trace gốc vẫn giữ nguyên.
Các link là loopback của máy nghiệm thu, không phải website công khai.

Nguồn, phản hồi và tài khoản ở `work/iso_acceptance_e8284c10fec1/` và
`work/iso_acceptance_3fb921214376/`; biên nhận tại `work/people-source-real-1212/`
và `work/people-source-index-recheck-1212/`. Không có phiếu chuyên gia mới:
AC06 0/27, A.8.8 0/2, checklist không đổi 11/15 PASS.

## Chạy lại từ gốc

```powershell
$env:ISO_PEOPLE_SOURCE_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/hr-new --output work/hr-new/final.json
```

Đặt `ISO_PEOPLE_CONTROLS='A.6.8'` để chạy riêng, không tính ba ca thành 21.
Gỡ các cờ `ISO_TRAINING_SOURCE_TRIAL`, `ISO_OPERATIONAL_SOURCE_TRIAL`,
`ISO_REAL_CONTROL_BATCH` nếu đã đặt trong cùng PowerShell.

Để mở lại đợt đã giữ sau khi dừng đúng API thử (không tạo dữ liệu/gọi Qwen):

```powershell
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --resume-record-matrix work/people-source-index-recheck-1212/final.json
```

Lệnh kiểm đúng DB thử, mã job/đợt/control, không có job đang chạy và cổng loopback;
không dùng cho DB chính. Không tự dừng tiến trình đang chiếm cổng.

Kiểm cục bộ: 1.117 Python đạt/tám PostgreSQL skip mặc định; 28 JavaScript,
lint/build/Ruff/mypy đạt. Hồi quy A.8.8 qua Edge/Qwen chỉ đọc cũng đạt
(`work/a88-index-regression-1212/final.json`), không chạy lại cập nhật. Kết quả
PostgreSQL chuyên biệt lấy riêng từ job tích hợp của đúng commit, không gọi skip
cục bộ thành PASS. Có31 test nguồn nhân sự và bảy test mở lại đợt thử.
