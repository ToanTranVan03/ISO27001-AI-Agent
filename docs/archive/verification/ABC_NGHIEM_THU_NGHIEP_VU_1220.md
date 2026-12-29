# Nghiệm thu nghiệp vụ ABC — 20/12/2026

Đợt thử trên dữ liệu tổng hợp, không phải kiểm toán hoặc chứng nhận ISO cho doanh nghiệp thật. Nền `de167b9`; bổ sung lựa chọn phân loại mô phỏng ở `d14ee51`, sửa chỉ mục nguồn ở `77bc7dc`/`389a376`. Các bản nhận và hash mã thực chạy được ghi riêng trong từng `acceptance.json`, không suy diễn mọi lượt đã chạy trên cùng SHA.

## Kết quả quan sát

| Hạng mục | Kết quả và giới hạn |
| --- | --- |
| Doanh nghiệp | Tạo ABC và đợt đánh giá qua Edge; chọn rõ dữ liệu mô phỏng. Khai 150 nhân viên, tám phòng ban, hai địa điểm, 10 tài sản và ba tài khoản. Nhập người đầu trên giao diện; 149 người còn lại cùng tài sản/tài khoản qua API chính thức. Khai danh mục không tạo bằng chứng tuân thủ. |
| Phạm vi | Đã mở, nộp nguồn, chạy Qwen chọn công cụ, đối chiếu bằng luật và VERIFY, tải JSON rồi reload đủ 56 control: A.6 có 8, A.7 có 14, A.8 có 34. Kết quả theo mẫu đã khóa khớp 56/56. Không phải 56 control được kiểm toán đủ nội dung hoặc Qwen tự chấm toàn bộ tiêu chí. |
| Đối tượng | A.6.3 đối chiếu 150 người; các control khác dùng ba hồ sơ hoặc mẫu khảo sát ghi trong báo cáo. Không ngoại suy mẫu thành kết luận cho 150 người/toàn bộ hạ tầng. Các mã đợt thử khác nhau được giữ riêng. |
| Khắc phục | Sáu ca trên cùng đợt thử `9742d458-dfe0-4ed8-8dd4-0c25327d52f8`: A.6.3, A.7.2 đóng hành động thử; A.8.13, A.8.32, A.8.28, A.6.5 giữ NEEDS_INFORMATION. Nguồn trước không bị xóa. Vai trò phê duyệt/thực hiện/xác minh là tài khoản thử, không phải Toàn/Tú/Khoa quyết định thật. |
| Sửa A.8.13 | Ca phát hiện khử trùng sai tên tệp được giữ nguyên. Đợt riêng `work/iso_acceptance_30a3e38ae86d/` sau sửa: đọc bytes khôi phục cùng hash với bản sao, Agent trả Compliant và hành động thử CLOSED. Chỉ chứng minh tệp mẫu trên container mạng tắt; chưa chứng minh RPO/RTO/offsite. |
| A.6.3 | Bổ sung chứng từ tổng hợp từ 149 lên 150 người; kết quả tiêu chí chứng từ Compliant, hành động CLOSED nhưng thẩm định toàn control vẫn Insufficient Evidence vì thiếu phần nhận thức. Không hoàn thành khóa học thay người thật. |
| A.8.8 | Lượt riêng `work/iso_acceptance_25c451935a74/`: Qwen thật, phê duyệt thử, ứng dụng Linux 1.0.0 → 1.1.0, đo lại trên cùng đích; người xác minh thử giữ REWORK. PDF/Excel/JSON cùng hồ sơ. Không thay zlib1g CLOSED hoặc REWORK vận hành. |
| Phỏng vấn | `work/iso_acceptance_0ccdcee06851/`: trả lời thiếu ý, chặn hoàn thành sớm, hỏi bổ sung, đào tạo, kiểm tra lại và thẩm định qua Edge; PostgreSQL khớp báo cáo. Có phản hồi Qwen được lưu nhưng không phải nhãn chuyên gia. |
| OCR | `work/iso_acceptance_154d9ce69788/`: scan tổng hợp, xem bản đọc, giữ cổng xác nhận, kiểm hash bản gốc, reload; hai HTTP 200 Ollama. OCR chưa chứng minh đủ trang, đúng chữ hay đúng người ABC; mẫu HR-017 là kiểm thử đọc độc lập. |
| Báo cáo | Tải PDF/Excel/JSON cho các ca sâu, kiểm nội dung/định danh; JSON đủ 56 control. Không tự nhận đã tải PDF/Excel cho mọi control nếu không có file. SoA thử giữ DRAFT_NOT_APPROVED. |

## Lỗi đã sửa và kết quả lần đầu

1. Form tạo khách hàng thiếu lựa chọn phân loại mô phỏng dù backend hỗ trợ: bổ sung lựa chọn chỉ khi tạo mới, không đổi hồ sơ cũ.
2. Chỉ mục không ghi nhóm 0 nguồn: Qwen có thể chọn nhầm nhóm rỗng sau VERIFY. Trả đầy đủ số lượng từ truy vấn scoped; không ép đọc hết nguồn hoặc đổi prompt/ngân sách.
3. Khử trùng sau VERIFY chỉ theo hash đã làm mất tệp khôi phục có cùng bytes nhưng khác tên: giữ riêng liên kết tên/hash đã tiếp nhận, vẫn chống lặp cùng ID/cùng tên/hash.
4. Khi hết công cụ phù hợp nhưng chưa hết ba lượt đọc, lý do dừng trước đây ghi `tool_limit`: đổi thành `no_eligible_tools`.

Các lỗi bộ kiểm thử (trường context không thuộc schema, trang giữ danh sách cũ sau thao tác API, checker từng đối tượng dùng cho báo cáo tổng quát, assertion áp đặt thứ tự công cụ) được sửa ở runner; không tính thành lỗi nghiệp vụ mới của sản phẩm. Giữ log lần đầu trong `work/ABC_Acceptance/`.

## Chạy lại từ gốc repo

Theo [README](../../../README.md) để cài Python/package nội bộ, frontend và Edge. Cần Docker Desktop, image PostgreSQL `pgvector/pgvector:pg16`, image lab `iso-a8-live-lab:v2` theo [hướng dẫn lab](../development/LIVE_A8_V2.md), Ollama cục bộ có `qwen2.5:7b`. Chạy tuần tự trên máy 16 GB; dự phòng dung lượng hệ thống cho Windows/pagefile.

```powershell
$env:ISO_ABC_ACCEPTANCE_TRIAL = '1'
$env:ISO_ABC_ACCEPTANCE_PHASE = 'full'
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py records --headed --real-model qwen2.5:7b --output "work/abc-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Để kiểm sáu chu trình, đặt `ISO_ABC_ACCEPTANCE_PHASE=remediation` và `ISO_ABC_CONTROLS=A.6.3,A.7.2,A.8.13,A.8.32,A.8.28,A.6.5`, dùng thư mục mới. Không dùng biến chọn control khi chạy đủ 56. Tài khoản được tạo ngẫu nhiên cho DB thử; không dùng tài khoản thành viên thật. Runner tự dọn DB/container thử, giữ kết quả dưới thư mục runtime được ghi trong biên nhận. Không mở lại URL DB đã dọn; mở bản lưu hoặc chạy lại.

## Bộ bàn giao cục bộ

- `work/ABC_Acceptance/01_Bao_cao_tong_hop/ABC_Acceptance.html`: bảng theo mã lượt, link JSON gốc, video, giới hạn và kết quả trước–sau.
- `work/ABC_Acceptance/03_Ma_tran_56_control/ABC_Ma_tran_56_control.xlsx`: bảng lọc theo từng control. Số khớp tính với nhãn thiết kế, không phải chuyên gia.
- `work/ABC_Acceptance/06_Video_Demo/ABC-Nghiem-thu-CoNhan.mp4`: 7 phút 48,20 giây, ghép các đoạn quay thật có nhãn ba DB thử độc lập, không có thuyết minh. Không thay video bảo vệ cũ.
- Các thư mục 02/04/05/07/08/09 chứa hồ sơ mẫu, bản xuất, ảnh, biên nhận, hướng dẫn và số liệu. Không đưa các file này lên Git; đây là minh chứng cục bộ.

## Giới hạn chưa đóng

### Rà tiếp sau `4f6a1ca`

CI `4f6a1ca` đã đạt Ubuntu, Windows và integration: [lượt 50634911454](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50634911454).

Kiểm lại dữ liệu lưu cho thấy **56/56 control có phản hồi Qwen thật để chọn công cụ**, **56/56 dùng reader/rule engine để phân loại**, **0/56 chỉ kiểm cấu trúc** và **0/56 dùng Qwen làm bộ phân loại cuối** trong bộ ABC này. Đây là các chiều không loại trừ nhau. Cả 56 control đã qua đường nộp nguồn/chạy/mở JSON/reload trên Edge; cả 56 vẫn cần thẩm định đúng thẩm quyền khi áp dụng thật.

Rà viện dẫn phát hiện ba JSON Pointer A.8.28 trỏ vào `sast.issues` đã chuẩn hóa, không có trong SARIF gốc. Đã tái hiện bằng hồi quy, sửa việc đánh chỉ mục cây dữ liệu dẫn xuất; viện dẫn dùng export gốc kèm trường dẫn xuất, không tạo đường dẫn giả. Phát lại luật trên chính bytes đã lưu: sáu trường JSON hợp lệ, không còn đường dẫn sai, kết luận vẫn Partially Compliant. Đây không phải lượt Qwen mới; báo cáo cũ và nhãn 56/56 giữ nguyên. Minh chứng: `work/ABC_Acceptance/07_Ket_qua_truoc_sau/a828-citation-replay.json`. Hồi quy A.8.25/A.8.28/A.8.32, SARIF và bộ luật công nghệ: **133/133 đạt**.

Kiểm hash/đường dẫn chỉ xác nhận truy vết dữ liệu, không thay chuyên gia xác nhận lý do đánh giá. Nhật ký Ollama lưu hash yêu cầu và phản hồi, không lưu toàn văn yêu cầu; chưa thể chứng minh tuyệt đối không rò đáp án trong mọi prompt. Mã kiểm thử giữ đáp án ở tệp kề thư mục nguồn và chỉ so sau khi nhận báo cáo; không tải đáp án vào hồ sơ Agent.

- Ba nhóm nguồn A.6.5/A.8.28/A.8.32 sau bổ sung còn nhiều phiên bản chính sách/nguồn không nối được chuỗi hiện hành; hệ thống giữ thiếu bằng chứng, chưa chọn phiên bản thay người thẩm định. Chưa nghiệm thu cơ chế tự chọn chuỗi thay thế cho các nhóm này.
- Không kiểm mọi tổ hợp nút × vai trò; một phần nghiệp vụ thử được gọi qua API, không phải mọi vai trò đều đăng nhập và bấm toàn bộ trên web.
- Không có nguồn doanh nghiệp thật hoặc kết luận chuyên gia mới. Checklist giữ **11/15 PASS**; AC06 **0/27**, A.8.8 **0/2**; AC03/AC11 tiếp tục thiếu điều kiện tương ứng.
