# OCR cục bộ và xác nhận cách đọc · 12/12/2026

Tác giả Codex. Phạm vi mới: ảnh PNG/JPG/JPEG, PDF scan và PDF trộn trang văn bản/
ảnh. Giữ bytes, SHA-256 và metadata trang/từ, hộp tọa độ pixel, góc xoay và
confidence do engine cung cấp. PDF có chữ không cần Docker OCR. Không đoán người,
tài sản, chữ ký, trang thiếu hoặc kết luận ISO từ OCR.

## Cài và chạy lại

```powershell
docker build -f docker/ocr.Dockerfile -t iso-evidence-ocr:1 .
.\.venv\Scripts\python.exe scripts/check_ocr.py --output work/ocr-moi
```

Cần Docker Linux containers. Tesseract và model `vie+eng` chạy trong container
riêng, không có mạng khi nhận dữ liệu, không mount ổ đĩa người dùng, không sửa
container lab08b11382ce92. Lệnh cố định, không nhận command từ model. Container
non-root, read-only, bỏ capability, giới hạn RAM/CPU/PID; nhận ảnh qua stdin và
trả TSV. PDF raster dùng pypdfium2 đã pin. Tối đa15MB,20 triệu pixel,100 trang PDF
và8 trang OCR; ngân sách90 giây giữa các lần gọi, mỗi lần tối đa20 giây. Hai lần
OCR đồng thời; timeout dọn đúng container có tên ngẫu nhiên của lượt. Máy thiếu
Docker/ảnh OCR vẫn đọc được tài liệu có chữ; ảnh cần OCR báo lỗi cài đặt cụ thể.

Engine thực đã đo: **Tesseract5.3.0**, image
`sha256:e648396381ed07543bc740288ffecd8f052f3b6b99d5920f2e3cac194893ca7e`.
Ảnh nền Dockerfile pin digest; apt giữ xác minh chữ ký Debian. Build sau có thể
nhận bản cập nhật khác; runner ghi imageID/version thực, không tự nhận cùng engine
chỉ từ tag. [TSV/confidence chính thức](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html#tsv-output).

## Đường dùng

Tổng quan56 control → chọn control → Đọc tiêu chí & bổ sung bằng chứng → chọn ảnh/
PDF → **Kiểm tra trước — chưa lưu**. Mở văn bản, trang, confidence và góc xoay.
Chỉ khi không có trang không rõ, người nộp có thể đánh dấu đã đối chiếu bản đọc
với bản gốc rồi nộp. Đây là xác nhận cách đọc, **không phải thẩm định, xác thực
tài liệu hay quyết định tuân thủ**. Server ghi người thao tác và hash bản gốc,
không nhận danh tính người xác nhận từ form.

Nguồn chưa xác nhận hoặc có trang confidence thấp được giữ để rà nhưng không
tính là nguồn dùng được. VERIFY cũng giữ Chưa đủ bằng chứng nếu nguồn OCR chưa
đủ điều kiện lọt vào ngữ cảnh. Nộp lại bản đọc đã đối chiếu tạo nguồn mới, không
sửa bản cũ. Reload → **Xem văn bản đã đọc** truy bản trích xuất kể cả khi nguồn
chưa dùng được. Download bản gốc vẫn kiểm hash, đúng control/đợt.

## Kết quả thật và giới hạn

Bộ mới có9 tệp tổng hợp ở `work/ocr-product-vi-1212/`: PNG/JPEG/PDF chữ Việt–Anh,
ảnh xoay90°, ảnh mờ, trống, PDF có trang trắng, thiếu trang và PDF hỏng. Bốn bản
rõ đọc được mãHR-017; ảnh xoay được xoay lại270°. Ảnh mờ/trống báo chưa rõ, PDF
trắng chỉ trang2; tệp hỏng bị từ chối. File thiếu trang giữ
`completeness_verified=false`: không thể suy ra số trang gốc đã mất nếu thiếu
danh mục hoặc biên bản độc lập.

OCR vẫn bỏ/nhầm dấu tiếng Việt, nhất là chữ in hoa, dù confidence cao. **Không
gọi là đọc chính xác100%** và không dùng confidence thay người đối chiếu. Box
trên ảnh đã xoay có trường rotation để truy về gốc. Chưa phải nhận dạng chữ viết
tay hoặc tự biến bảng scan thành dữ liệu chuẩn; OCR cung cấp văn bản/tọa độ để rà.

Chín test unit mới kiểm PDF chữ không gọiOCR, ảnh xoay/trắng, trang mờ không thể
xác nhận vượt gate, actor/hash khi xác nhận, engine không sẵn sàng và VERIFY giữ
unknown khi OCR chưa rà. Kết quả đầu và lần sửa giữ riêng ngoài Git. Không đổi
gói chấm AC06/A.8.8, nhãn chuyên gia hoặc điều kiện nguồn chuẩn được cấp phép.

Edge đã đi hết preview → lưu bản chưa rà → gate409 của luồng tiếp nhận công việc
→ đối chiếu bản đọc → nộp bản xác nhận → Qwen/LangGraph → reload → xem lại chữ và
metadata → tải JSON đúng job. Bản gốc tải về khớp SHA; DB citations khớp; đợt chính
không đổi. [Mở lượt lab](http://127.0.0.1:50869/#view=scope56&assessment=cc6518b4-3ab6-45ac-bd8e-4e4a91d2272a&control=A.6.1&job=debf65b6-debe-4de4-a05a-2137588e4120).
Biên nhận `work/ocr-edge-1212-r6/final.json`,1 job và4 phản hồi Ollama HTTP200;
Qwen chọn công cụ và còn gọi evaluator tổng quát, kết luận Chưa đủ bằng chứng.
Trường `classification` của outer-runner lúc đo còn là nhãn mặc định cho hồ sơ
cấu trúc; đã sửa nhãn cho lượt OCR tương lai, giữ biên nhận gốc. Trace gốc mới là
căn cứ phân biệt bước gọi model với OCR/luật, không gán toàn lượt này là luật.

Kết quả kiểm chốt nhóm:1.352 Python đạt/8 PostgreSQL skip mặc định; lint/build và
39 test nguồn/OCR qua, thêm test API preflight đạt. Các lần fixture lỗi enum,
điều hướng, gọi nhầm API, build cũ và thiếu evaluation_id của outer-proof được giữ
riêng. Không dùng các lần lỗi này để chọn dự đoán đẹp hoặc thay đáp án. Bản build
khi Windows đang giữ thư mục asset dùng `npm --prefix frontend-react run build
-- --emptyOutDir=false`, giữ các bundle cho tab cũ.
