# Bảng khác bố cục và rà ánh xạ · 12/12/2026

Phần mở rộng dùng chung của reader hồ sơ A.6/A.7/A.8, không thay rubric ISO hoặc
coi tên cột là bằng chứng tuân thủ. Bản gốc, SHA và tọa độ sheet/ô/dòng vẫn giữ.

## Đã làm

- Đọc nhiều sheet/bảng DOCX; tìm dòng tiêu đề trong20 dòng đầu, hỗ trợ tiêu đề
  tiếng Việt/Anh và các viết tắt có nghĩa rõ như MNV/HT/Kỳ. Giữ phần mở đầu, dòng
  trống và tiêu đề lặp trong tọa độ/metadata; không tính chúng là nhân viên mới.
- Tên mơ hồ như `code`, `Employee reference` không tự được coi là employee_id.
  Preflight hiển thị từng bảng/dòng/cột và gợi ý; người dùng chọn cách đọc rồi
  xác nhận trước khi nộp. Annotation gắn hash bản gốc và người xác nhận từ phiên
  server. Cột không có, target không hỗ trợ, mapping trùng/sai hash bị từ chối.
- Qwen cục bộ có thể đề xuất từ **tên cột**, không gửi các dòng dữ liệu. Đầu ra
  bị khóa JSON schema, kiểm lại scope/header/cột/field và chặn khóa JSON trùng.
  Phản hồi đầu, hash, model, thời gian và mã đề xuất được giữ để xem lại; đề xuất
  sai không tự áp dụng. Mất Ollama vẫn dùng ánh xạ thủ công, không mất nguồn.
- Việc đổi ánh xạ làm bỏ dấu xác nhận, ngăn dùng nhầm đề xuất chưa rà. Người dùng
  có thể bổ sung bảng bị model bỏ sót mà không làm mất ánh xạ bảng khác.

Đường bấm: chọn control → nộp bản gốc → **Kiểm tra trước — chưa lưu** → **Rà tiêu
đề và ánh xạ trường** → tùy chọn **Qwen đề xuất ánh xạ tiêu đề** → kiểm từng cột
→ xác nhận → lưu nguồn → đánh giá → xem bản đọc và báo cáo sau reload.

Qwen đề xuất header là tác vụ phụ có schema riêng, **không phải lượt ReAct đánh
giá control**. ReAct chính vẫn chọn công cụ theo quyền/ngân sách cũ; luật đọc hồ
sơ mới thực hiện phép so. Xác nhận header chỉ là cách diễn giải, không phải thẩm
định hay quyết định SoA.

## Kết quả đã chạy

Doanh nghiệp NOVA37 có37 mã ngẫu nhiên, roster hai sheet, tiêu đề dòng3, cột đảo,
tên trường khác và CSV có dòng mở đầu/trống. Khóa ba kết luận trước khi chạy:

| Ca | Kết quả | Mở hồ sơ lab |
| --- | --- | --- |
| Chưa xác nhận Employee reference | Chưa đủ bằng chứng; không đoán danh sách nhân sự | [bbaee111](http://127.0.0.1:53639/#view=scope56&assessment=87535240-3de4-41ba-8b3a-b4846cce2f17&control=A.6.3&job=bbaee111-c92c-42d1-bf9b-dc775eb11862) |
| Hai sheet được xác nhận cách đọc |37/37 hồ sơ khớp điều kiện chính sách trong fixture, Compliant | [a82b6497](http://127.0.0.1:53639/#view=scope56&assessment=f56486b4-bd04-4378-8d98-13191e2f788a&control=A.6.3&job=a82b6497-a400-4d58-8b7e-4e06911cd416) |
| Có hai dòng cùng người nhưng trạng thái khác | Chưa đủ bằng chứng; giữ mâu thuẫn | [f16a1ffb](http://127.0.0.1:53639/#view=scope56&assessment=949c7848-3a66-4085-9720-e7b98cd270e2&control=A.6.3&job=f16a1ffb-f0dc-46af-aef2-94be4a826a26) |

Biên nhận `work/header-review-edge-1212-r3/final.json`: ba job/3 kết luận đúng
kỳ vọng fixture,10 HTTP200 gồm9 chọn công cụ và1 đề xuất header. Qwen đề xuất
2,875 giây, schema hợp lệ, sau đó người thử vẫn đối chiếu và xác nhận; không gọi
đây là độ đúng ngữ nghĩa của model. PDF/Excel đã mở kiểm theo mã người và nguồn;
reload truy được annotation và JSON. PostgreSQL citations khớp, đợt chính không đổi.

Giữ lần đầu ngoài Git: fixture mâu thuẫn đã chọn nhầm dòng trắng, nên hệ thống
đúng khi kết luận Đạt; sửa fixture thành hai bản ghi thật có trạng thái khác.
Đề xuất model đầu có cấu trúc/khóa JSON sai, bị chặn và giữ nguyên; sau khi thêm
schema, lượt mới hợp lệ. Không ghi hai điều này là Agent tăng độ chính xác.

Kiểm:10 test header/proposal mới và các nhóm nguồn cũ đạt; full Python1362 đạt/
8 PostgreSQL skip mặc định; JavaScript nhóm mapping31/31. Các nhóm UI khác kiểm
riêng. Chưa có nhãn chuyên gia mới, không cộng3 ca này vào bộ36 hay benchmark cũ.

## Chạy lại từ source

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_table_mapping.py tests/test_mapping_proposals.py
npm --prefix frontend-react run build -- --emptyOutDir=false
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_MAPPING_SOURCE_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/mapping-moi --output work/mapping-moi/final.json
```

Mở PowerShell mới, không bật cờ OCR/nhóm thử khác cùng lượt. Cần môi trường README,
PostgreSQL lab và Ollama local. Máy khác không cần các thư mục work cũ; fixture
nằm trong Git. Tài khoản tạm ở kho mã hóa cục bộ, không đưa vào tài liệu công khai.

## Chưa được chứng minh

Đây là trường dữ liệu hồ sơ, không phải tự hiểu mọi hợp đồng/văn bản tự do hay
bảng scan. Ngày mơ hồ/thiếu timezone vẫn cần nguồn rõ hơn, không tự thêm giá trị.
CSV nhiều bảng khác số cột cần chia tệp; DOCX nhiều bảng và XLSX nhiều sheet có
scope riêng. Dòng chưa hiểu phải giữ unknown/rà, không dùng model lấp hồ sơ thiếu.
Hai annotation hoặc nguồn mâu thuẫn không bị tự xóa để đổi kết luận thành Đạt.
