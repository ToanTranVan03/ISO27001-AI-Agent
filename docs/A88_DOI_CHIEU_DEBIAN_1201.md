# A.8.8 · Đối chiếu bản kiểm kê ngày 01/12 với Debian Security Tracker

Tài sản Docker Debian 12 **Bookworm** `08b11382ce92`, đợt ABC Linux Lab – ReAct A88 acceptance 2911. Bản kiểm kê thu lúc **12:25:37 ngày 01/12/2026 (UTC+7)**, mục đích `smoke`. Lượt đối chiếu chạy lúc **12:41:12** cùng ngày. [Hồ sơ A.8.8 và lịch thu](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)

## Dữ liệu và kết quả

| Dữ liệu | Thời điểm và SHA-256 |
| --- | --- |
| Kiểm kê `a88-inventory-08b11382ce92-20261201T052537359690Z.json` | Hash khớp sidecar `843c73cd5407d5f44fd5be39ee48335a90b7790630a4c3b2f34042fe92ee70b4`. Có 105 dòng tên và phiên bản gói nhị phân. |
| Bản JSON chính thức `tracker-http1.json` | Tải lúc **12:39:36 UTC+7**. HTTP Last-Modified **11:45:42 UTC+7** cùng ngày. Hash của JSON đã giải nén `5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028`. [Debian Security Tracker JSON](https://security-tracker.debian.org/tracker/data/json) |
| Ánh xạ gói nguồn `debian-source-map.tsv` | Đọc bằng `dpkg-query` lúc **12:38:41 UTC+7** từ cùng ID container và cùng image. Hash `3b46d0a1a737f4572bee729bc4f1cd9aaecba8cb8636dedca2e0b45addb81ea6`. Ghép 105/105 dòng theo cặp tên và phiên bản nhị phân đã lưu. |
| Báo cáo `doi-chieu-a88-debian.json` | Hash `307c7b192fba999f98745464706e62a860647f0a9b94f2674e6bec296c052854`. Trong `work/a88-debian-tracker-1201/` của worktree. Danh sách gói, ánh xạ và báo cáo chi tiết lưu cục bộ. |

| Phân loại theo dòng gói đã kiểm kê | Kết quả |
| --- | ---: |
| Có cảnh báo khớp quy tắc ở cấp gói nguồn | **53** |
| Không tìm thấy cảnh báo áp dụng trong bản Tracker đã dùng | **49** |
| Chưa đủ dữ kiện do Tracker có gói nguồn nhưng không có dòng CVE cho Bookworm | **3** |
| Đối chiếu được | **102/105** |

Nhóm 49 gồm 24 dòng không thấy gói nguồn trong bản Tracker và 25 dòng đã loại qua quy tắc so phiên bản. Báo cáo vẫn lưu các CVE chưa xác định trên 5 dòng, trong đó 2 dòng đã có cảnh báo khác khớp quy tắc. Mỗi phát hiện có mã CVE, trạng thái Debian, phiên bản đã sửa hoặc phiên bản kho dùng làm căn cứ và link Tracker. Nhiều gói nhị phân có thể cùng gói nguồn, nên bảng dùng mẫu số theo dòng kiểm kê.

## Cách ghép và giới hạn

Bản kiểm kê ban đầu chỉ có `${Package}` và `${Version}`. Lần đọc bổ sung lấy kiến trúc, trạng thái cài, `${source:Package}` và `${source:Version}`. Chỉ nhận dòng đang cài và có ánh xạ duy nhất theo tên, phiên bản nhị phân đã lưu. Thời điểm đọc bổ sung được ghi riêng.

CLI dùng lại kiểm tra SHA-256, tài sản, image và phạm vi của công cụ kiểm kê. Bộ cảnh báo mô phỏng cũ ghép tên và phiên bản trực tiếp nên chỉ dùng cho phép thử lab. Phép đối chiếu này chọn bản ghi `releases.bookworm` theo gói nguồn. Với `resolved`, bản trước mốc sửa là ứng viên cần rà, và mốc `0` biểu thị Debian xác định gói trong kho không bị ảnh hưởng. Với `open`, chỉ ghi cảnh báo khớp khi phiên bản nguồn trùng một phiên bản kho đã ghi cho Bookworm. Trạng thái không xác định, thiếu ánh xạ hoặc thiếu bản ghi đúng bản phát hành được ghi thiếu dữ kiện. [Debian Security Tracker](https://security-team.debian.org/security_tracker.html) · [Quy tắc phiên bản Debian](https://www.debian.org/doc/debian-policy/ch-controlfields.html#version)

Kết quả phản ánh một bản kiểm kê container ghép với dữ liệu Debian tải sau đó. Cảnh báo ở cấp gói nguồn cần xác minh thành phần nhị phân, nguồn gốc gói và cấu hình trước khi kết luận ảnh hưởng trên tài sản. Hồ sơ định kỳ 02–05/12 lúc 13:00 và kỳ 06/12 lúc 19:15 theo dõi riêng. Ca vá OS tiếp tục chờ VM được cấp quyền, mã bản vá, phiếu duyệt và checkpoint. Đầu việc A.8.8 giữ **REWORK**.

## Chạy lại với đúng bộ dữ liệu đã khóa

Chạy PowerShell từ worktree `main-tuan8-1201`. Lệnh chỉ đọc tệp cục bộ. Giữ tên các tệp metadata nằm cạnh `tracker-http1.json` và dùng tên đầu ra mới cho mỗi lượt.

```powershell
& ..\..\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_debian_tracker `
  --inventory work/a88-daily-1201/a88-inventory-08b11382ce92-20261201T052537359690Z.json `
  --tracker work/a88-debian-tracker-1201/tracker-http1.json `
  --tracker-sha256 5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028 `
  --output work/a88-debian-tracker-1201/doi-chieu-a88-debian-rerun.json
```

Kiểm thử tập trung đạt **24/24**, gồm ghép gói nguồn, sai bản phát hành, thiếu dữ kiện, ánh xạ mơ hồ và thứ tự phiên bản. Phép so độc lập trên đúng container khớp `dpkg --compare-versions` **246/246** cặp. Bộ Python đạt **673**, bỏ qua **8** bài PostgreSQL cần DSN thử. Ruff đạt trên các tệp thay đổi.
