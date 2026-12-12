# A.6.3 · Đối chiếu hồ sơ gốc theo từng nhân viên

Nền `9f12b9f`, thay đổi A.6.3 được niêm phong bằng SHA-256 trong biên nhận
`work/training-source-closure-1212-r4/final.json`. Dữ liệu tổng hợp, DB thử riêng;
không phải nguồn vận hành, nhãn chuyên gia hoặc xác nhận hành vi người học.

## Kết quả thực chạy ngày 12/12/2026

React → upload XLSX/CSV/JSON thật → FastAPI → LangGraph/ReAct → Ollama
`qwen2.5:7b` → đối chiếu hồ sơ → VERIFY → PostgreSQL → báo cáo.
**24 phản hồi Ollama HTTP 200**, tám lượt đánh giá: bảy ca ban đầu và một lượt
đánh giá lại. Bảy ca khớp đáp án thiết kế **7/7**, mỗi ca có 50 mã nhân viên.

| Ca | Kết quả trong phạm vi hồ sơ |
| --- | --- |
| 50 hồ sơ đúng người/kỳ/điểm/hiệu lực | 50 đạt theo chính sách thử |
| Thiếu ba chứng từ | 47 đạt, ba chưa đủ bằng chứng; không gán chưa hoàn thành |
| Tổng hợp ghi 50 nhưng chi tiết chỉ 47 | Chưa đủ bằng chứng, nêu chênh lệch tổng hợp |
| Trùng hồ sơ một người | Người đó chờ rà; dẫn được cả hai dòng |
| Hồ sơ hết hạn | Chờ hồ sơ còn hiệu lực |
| Hồ sơ sai kỳ | Chờ hồ sơ đúng kỳ; vẫn giữ tọa độ dòng bị loại |
| Hồ sơ ghi rõ chưa hoàn thành | Một không đạt, 49 đạt; kết quả tổng hợp một phần |

Mã nhân viên và thứ tự dòng được xáo theo seed. Test ba seed độc lập xác nhận tập
thiếu đúng dữ liệu, không gắn ngoại lệ theo mã. Header tiếng Việt được kiểm bằng
XLSX/CSV thật; tên tệp không quyết định loại hồ sơ. Ngưỡng điểm lấy từ chính sách
JSON có phiên bản, hệ thống, kỳ và hiệu lực; không dùng `facts`/`record_rows`.

Qwen **chọn công cụ đọc**, không chấm ngữ nghĩa 50 người. Reader giữ ô/dòng/hash;
mapper liên kết mã người–hệ thống–kỳ; luật nghiên cứu so điểm và hiệu lực;
VERIFY kiểm nhất quán tổng số/nguồn. Người thẩm định vẫn kết luận chính thức.
PDF/DOCX đã có reader tọa độ, nhưng mapper chính sách đào tạo ở lượt này là JSON;
không suy rằng mọi văn bản tự do đã được hiểu.

## Bổ sung trên cùng hồ sơ và thẩm định

Đợt thử `44719ff9-5cbe-462d-9fcc-549369203e9b`:

- Trước: 47 hồ sơ hợp lệ và ba người chưa có chứng từ.
- Phát hiện, kế hoạch, phê duyệt bằng tài khoản tư vấn thử; người vận hành thử
  nộp **chỉ ba dòng thiếu**, giữ 47 dòng và chính sách ban đầu.
- Sau: lượt `3b47c208-68f3-4e23-ac86-7e2c3dfa219b` đối chiếu 50/50 hồ sơ.
- Người xác minh thử khác người thực hiện: thẩm định tiêu chí hoàn thành có
  viện dẫn mới; đóng hành động xử lý chứng từ. Tiêu chí bài kiểm tra nhận thức
  gốc vẫn unknown, nên thẩm định **toàn control Chưa đủ bằng chứng**.
- Admin thử ghi quyết định áp dụng; SoA xuất được nguồn/thẩm định/quyết định,
  toàn SoA vẫn dự thảo. Đợt chính không đổi số dòng dữ liệu.

[Mở kết quả sau bổ sung](http://127.0.0.1:56524/#view=scope56&assessment=44719ff9-5cbe-462d-9fcc-549369203e9b&control=A.6.3&job=3b47c208-68f3-4e23-ac86-7e2c3dfa219b).
Link dùng DB lab giữ tại máy nghiệm thu, không phải dịch vụ công khai.
JSON/PDF/Excel và SoA tải lại từ Edge ở `work/training-source-closure-1212-r4/`;
bản nguồn, trace và hồ sơ từng bước ở `work/iso_acceptance_083f57ae04c9/`.
Đã mở lại trang, so 50 mã/kết luận/vị trí trong Excel với JSON, đọc PDF và so
đúng người thẩm định cùng quyết định áp dụng trong SoA.

## Chạy lại từ gốc repo

Sau khi cài theo README, bật Docker/PostgreSQL thử và Ollama có model đã cho phép:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_TRAINING_SOURCE_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/a63-new --output work/a63-new/final.json
```

Không tái sử dụng thư mục đầu ra. Dữ liệu/tài khoản thử nằm ngoài Git. Lần phát
triển đầu gặp lỗi thêm thành viên và chuyển trang thử, đã giữ log và sửa script;
không tính các lần lỗi thành ca đạt. Nhãn chuyên gia AC06 và A.8.8 không đổi.

Kiểm trên nhóm bàn giao: 1.045 Python đạt, tám PostgreSQL skip ở lệnh mặc định;
PostgreSQL riêng 8/8 (`work/training-source-postgres-1212/pytest.xml`),
28 JavaScript đạt, frontend lint/build, Ruff và mypy đạt. Kiểm hồi quy thêm
xác nhận báo cáo lưu sau VERIFY phản ánh đúng trạng thái bị chặn, không giữ
tóm tắt đạt cũ khi chi tiết đối tượng bất nhất.
