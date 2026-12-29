# Zlib1g — chốt hành động riêng một gói ngày 13/12/2026

## Trạng thái hiện hành đã kiểm

Hành động kế nhiệm đã **CLOSED**. Kiểm chỉ đọc trên nền `2b61548`: API,
PostgreSQL, Edge sau reload và báo cáo xuất khớp nhau. Hồ sơ tiền nhiệm vẫn
**NEEDS_INFORMATION**, giữ lịch sử và liên kết tới kế nhiệm; không đóng lại bản cũ.
[Kết quả kiểm đã lược dữ liệu riêng](a8-results/zlib-closure-1213-summary.json).

| Mốc ngày 13/12, UTC+7 | Ghi nhận |
| --- | --- |
| 12:48:31 | Codex đọc độc lập một gói trên container lab; không nâng gói lần nữa |
| 13:59:39 | Người có vai trò xác minh trả hồ sơ cũ để cập nhật snapshot |
| 14:31:18 | Tài khoản Toàn phê duyệt kế hoạch kế nhiệm và giao thực hiện, hạn 16/12 |
| 14:45:46 | Người thực hiện gửi hai nguồn và 3/3 công việc tới bước xác minh |
| 17:45:58 | Tài khoản Tú, vai trò verifier, lưu `accepted`, phạm vi riêng hành động |
| 17:46:44 | Cùng tài khoản verifier đóng hành động thành CLOSED |

Danh tính trên đây là **tài khoản được hệ thống ghi nhận**, khác tài khoản người
thực hiện và không nằm trong người phối hợp. Không dùng ghi nhận này để tuyên bố
Tú đã chấm mù độc lập, hoặc tăng số nhãn chuyên gia AC06/A.8.8.

## Điều đã chứng minh và giới hạn

- Cùng container Debian lab: `zlib1g:amd64` từ **`1:1.2.13.dfsg-1`** lên
  **`1:1.2.13.dfsg-1+deb12u1`**. Thực thi nâng gói thuộc biên nhận 01/12;
  nguồn 13/12 là phép đọc lại, không phải lần nâng mới.
- Hai nguồn sau khắc phục được gắn vào hành động; sáu tài liệu ở tiền nhiệm
  mở được từ liên kết hồ sơ. **8/8 bản gốc khớp SHA-256**.
- Năm JSON Pointer về tài sản, gói, trước, sau và phép đo độc lập khớp hợp đồng
  đã duyệt. Nén/giải nén trả mã 0; kiểm hash hợp đồng, thứ tự thời gian và snapshot
  nguồn lúc xác minh/đóng đều đạt.
- Tuổi phép đo theo hợp đồng là **86.400 giây**, không phải ngưỡng ISO. Phép đo
  12:48:31 ngày 13/12 còn hiệu lực khi xác minh/đóng, hết hạn khoảng 12:48:31
  ngày 14/12; hạn công việc 16/12 là mốc khác. Không sửa thời gian để kéo dài.
- CLOSED áp dụng **một hành động/một gói**. Control A.8.8, ca ứng dụng mẫu
  **1.0.0 → 1.1.0 / REWORK**, SoA đợt chính và AC11 không tự đổi.
- Kết quả xác nhận đúng phiên bản/phạm vi đã duyệt, không khẳng định đã hết mọi
  CVE. Bảng Tracker **53/49/3** và phân biệt gói nguồn/MiniZip vẫn giữ giới hạn
  của snapshot đối chiếu lịch sử.
- Chuyên gia AC06 vẫn **0/27**, A.8.8 **0/2**; checklist vẫn **11/15 PASS**.

## Mở khi bảo vệ

```mermaid
flowchart LR
  A[Biên nhận nâng gói lịch sử] --> B[Đọc lại độc lập]
  B --> C[Kế nhiệm và phạm vi một gói]
  C --> D[Phê duyệt và giao thực hiện]
  D --> E[Nộp hai nguồn và gửi xác minh]
  E --> F[Verifier ghi accepted]
  F --> G[CLOSED hành động]
```

Ứng dụng đang dùng cổng **8001**: đăng nhập đúng đợt lab → Tổng quan 56 control
→ A.8.8 → Tư vấn & khắc phục → mở kế nhiệm từ tiền nhiệm. Chỉ đọc hồ sơ đã lưu,
không bấm xác minh/đóng lại.

1. Chỉ trạng thái **Đã đóng**, người duyệt/thực hiện và phạm vi một gói.
2. Mở **Lịch sử xác minh**, chỉ tài khoản, giờ, nhận xét và các trường quan sát.
3. Mở **Bằng chứng sau khắc phục · 2**; dùng **Mở hồ sơ tiền nhiệm** để xem sáu
   tài liệu tham chiếu. So bản đọc độc lập với biên nhận nâng gói lịch sử.

Lời nói ngắn: “Chúng em giữ biên nhận nâng gói, đọc lại độc lập trên cùng đích,
kiểm nguồn và chuyển cho người có quyền xác minh. Hệ thống ghi accepted và CLOSED
cho đúng một gói. Kết quả này không thay hồ sơ quét định kỳ, vá VM hoặc phiếu chấm
chuyên gia của toàn A.8.8.”

## Bộ bàn giao riêng tư và tái kiểm

Trên máy trình bày: `work/zlib-closed-20261213/index.html`. Bộ này có PDF/Excel/JSON
riêng hai hồ sơ, lịch sử/nhận xét, bảng trước–sau, sơ đồ, ảnh Edge, tám nguồn gốc
và manifest SHA-256. Không đưa bộ dữ liệu này lên GitHub; bản sao source không tự
có DB/hồ sơ vận hành. PDF giữ mô tả phát hiện ban đầu, không sửa hồi tố thành mô
tả “đã đạt”; trạng thái và xác minh được ghi riêng.

Đã mở lại tệp xuất, so mã hồ sơ/hành động/nguồn, CLOSED/accepted với DB và xem
ảnh render PDF. Các thao tác nghiệp vụ trong lượt này chỉ đọc; không gửi lại
verify/close, sửa hash, nguồn hoặc dữ liệu.

Kiểm hồi quy liên quan **95/95 đạt** (khắc phục/xuất báo cáo, VM preflight/mock,
báo cáo thực nghiệm và archive); validator QA xác nhận53 nhóm/56 mã/125 route,
không thay trạng thái QA lịch sử. Sáu trang ngoại tuyến và payload vẫn khớp hash.
Không gọi đây là một lần chạy lại benchmark hoặc nghiệm thu VM thật.

[Quy trình kế nhiệm và hợp đồng](archive/development/REMEDIATION_REVISION_1213.md) ·
[Biên nhận và đối chiếu Debian lịch sử](A88_DOI_CHIEU_DEBIAN_1201.md) ·
[Việc tiếp theo của AC11](AC11_LO_TRINH_SAU_ZLIB_1213.md).
