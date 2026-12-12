# Adapter nguồn công nghệ A.8 · 12/12/2026

## Phạm vi mã đã kiểm

`agent_core/technical_sources.py` đọc 33 mã A.8 ngoài A.8.13; A.8.13 dùng
[adapter sao lưu–khôi phục riêng](OPERATIONAL_SOURCE_LOOPS_1212.md). Đầu vào là
danh mục XLSX, export JSON nguyên bản, chính sách DOCX và JSON chỉ mục hash.
Không dùng `facts`, `record_rows` hoặc tên ca để quyết định nhãn. Không nhận
export tự khai là phép đo trực tiếp trên VM hoặc dữ liệu vận hành đã xác thực.

Luật theo từng nghiệp vụ, không phải cùng hai phép so cho mọi control:
A.8.1/A.8.5 có ba tiêu chí; A.8.26 có một; các mã khác theo catalog hiện tại.
Phần mềm giữ công cụ chọn bởi Qwen, nguồn, vị trí trường, giá trị xem trước và
hash giá trị JSON chuẩn hóa. Bộ luật kiểm trường nghiệp vụ; VERIFY kiểm số đối
tượng và viện dẫn. Người đánh giá vẫn chịu trách nhiệm xác thực nguồn.

| Nhóm mã | Thuộc tính nguồn được đối chiếu |
| --- | --- |
| A.8.1–A.8.5 | Mã hóa/AV/khóa màn hình, quyền admin và rà quyền, ACL, nhánh repository, mật khẩu/MFA/SSH |
| A.8.6–A.8.12 | Mẫu giám sát/cảnh báo, EDR, quét qua kỳ và biên nhận vá VM, baseline, xóa và đo lại, che dữ liệu, phép thử USB/mail DLP |
| A.8.14–A.8.19 | Nút HA, sự kiện nguồn–máy thu, xử lý cảnh báo, NTP, SUID/công cụ admin, danh mục gói theo tài sản và thời điểm |
| A.8.20–A.8.24 | Firewall/cổng, điều khoản SLA/DNSSEC/VPN, VLAN/phép thử, lọc web, chứng chỉ/protocol/cipher |
| A.8.25–A.8.29 | SDLC/pipeline, yêu cầu bảo mật được duyệt, kiến trúc, SAST, kiểm thử và hash nội dung báo cáo nghiệm thu |
| A.8.30–A.8.34 | Mã nguồn giao/được rà, môi trường và phép thử quyền, phiên bản thay đổi được duyệt, bộ sinh dữ liệu tái lập, quyền đọc/kế hoạch audit |

Trong phạm vi các trường được hỗ trợ: thiếu nguồn, lỗi thu, danh mục hết hiệu
lực hoặc sai tài sản giữ Chưa đủ bằng chứng; có phép đo trái chính sách là
Không đạt. Quyết định Không áp dụng từ luồng có quyền giữ ưu tiên. Container
không thay VM ở tiêu chí vá OS; `success` không thay giá trị sau hành động.

## Kiểm thử và trạng thái nghiệm thu

Bổ sung sau bản adapter: viện dẫn điều khoản giữ đúng paragraph/table của reader,
React giữ lý do đáp ứng/không đáp ứng theo tên tiêu chí; Excel có cột Vị trí reader.
`value_sha256` là hash chuỗi JSON của giá trị được sắp khóa, không phải hash tệp.
`original_sha256` mới là hash bytes tệp gốc. Nhóm nguồn hiện115 bài, cộng ba bài
export là118. Bổ sung này không thay nhãn hoặc SHA của lượt model đang chạy;
hậu kiểm phát lại nguồn sẽ được ghi tách khỏi lượt Qwen.

114 bài nguồn công nghệ gồm 99 bộ đủ/sai/thiếu cho 33 mã và hồi quy thời điểm,
không áp dụng, tool success nhưng đo sai, hash nghiệm thu sai và lỗi công cụ.
Ba bài PDF/Excel kiểm Unicode, chống công thức Excel và trường viện dẫn.
Bản xuất có sheet Từng tiêu chí và Trường viện dẫn; React mở riêng từng tiêu chí.

Lượt Qwen thật 99 bộ đang được ghi riêng tại
`work/technical-source-real-1212/final.json`; chỉ chốt kết quả thực nghiệm khi
có biên nhận cuối và hậu kiểm. Mã khởi chạy là `abc7598` cộng manifest diff.
Không lấy số unit test làm số lượt model hoặc nhận rằng 99 bộ đã chạy xong.
Các thay đổi kiểm thời điểm đo/trạng thái thu được kiểm riêng; manifest từng
lượt giữ hash thực chạy, không gán SHA commit sau này cho trace lịch sử.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_technical_sources.py tests/test_assessment_export.py
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_TECHNICAL_SOURCE_TRIAL='1'
$env:ISO_CLEAN_DEMO_MODEL='qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --clean-demo --record-matrix --keep-record-matrix --headed --artifact-dir work/technical-new --output work/technical-new/final.json
```

Cần Docker, Ollama/model đã cấp quyền, phụ thuộc theo README và Edge. Dữ liệu,
log và thông tin truy cập thử ở `work/`, không vào Git. Không đổi SoA đợt chính,
đầu việc zlib1g, nhãn chuyên gia hoặc AC11 từ những export mô phỏng này.
