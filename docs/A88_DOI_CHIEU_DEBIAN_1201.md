# A.8.8 · Đối chiếu bản kiểm kê ngày 01/12 và 04/12 với Debian Security Tracker

**Cập nhật hiện hành 13/12, 17:46:** [kế nhiệm zlib1g đã CLOSED](ZLIB1G_CLOSED_1213.md), accepted lúc17:45:58, đóng17:46:44, chỉ một gói trên container lab. Tiền nhiệm giữ NEEDS_INFORMATION và liên kết; không sửa biên nhận/nguồn/hash lịch sử. Không đóng toàn A.8.8, REWORK hoặc SoA. Đoạn rà bản ghi14 dưới đây là snapshot trước khi lập kế nhiệm.

**Rà quy trình ngày 13/12:** hồ sơ gốc vẫn Chờ xác minh, phiên bản bản ghi 14.
Rubric/snapshot gửi đã cũ và phạm vi phát hiện là toàn A.8.8; không lưu xác minh
một gói bằng cách sửa token hoặc chọn kết luận toàn control. Đã bổ sung
[quy trình trả hồ sơ, kế nhiệm và xác minh riêng hành động](archive/development/REMEDIATION_REVISION_1213.md).
Chỉ nghiệm thu bằng vai trò thử trên DB riêng; chưa ghi quyết định của Tú vào hồ sơ này.

Tài sản Docker Debian 12 **Bookworm** `08b11382ce92`, đợt ABC Linux Lab – ReAct A88 acceptance 2911. Bản kiểm kê đầu thu lúc **12:25:37 ngày 01/12/2026 (UTC+7)**, mục đích `smoke`. Lượt đối chiếu đầu chạy lúc **12:41:12** cùng ngày. [Kết quả trước–sau ngày 04/12](#đối-chiếu-kỳ-0412-trên-cùng-snapshot-tracker) · [Hồ sơ A.8.8 và lịch thu](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)

## Dữ liệu và kết quả

| Dữ liệu | Thời điểm và SHA-256 |
| --- | --- |
| Kiểm kê `a88-inventory-08b11382ce92-20261201T052537359690Z.json` | Hash khớp sidecar `843c73cd5407d5f44fd5be39ee48335a90b7790630a4c3b2f34042fe92ee70b4`. Có 105 dòng tên và phiên bản gói nhị phân. |
| Bản JSON chính thức `tracker-http1.json` | Tải lúc **12:39:36 UTC+7**. HTTP Last-Modified **11:45:42 UTC+7** cùng ngày. Hash của JSON đã giải nén `5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028`. [Debian Security Tracker JSON](https://security-tracker.debian.org/tracker/data/json) |
| Ánh xạ gói nguồn `debian-source-map.tsv` | Đọc bằng `dpkg-query` lúc **12:38:41 UTC+7** từ cùng ID container và cùng image. Hash `3b46d0a1a737f4572bee729bc4f1cd9aaecba8cb8636dedca2e0b45addb81ea6`. Ghép 105/105 dòng theo cặp tên và phiên bản nhị phân đã lưu. |
| Báo cáo `doi-chieu-a88-debian.json` | Hash `307c7b192fba999f98745464706e62a860647f0a9b94f2674e6bec296c052854`. Bản lịch sử đã kiểm SHA-256 và có bản sao cục bộ trong `work/a88-debian-tracker-1201/` của dự án gốc. Danh sách gói, ánh xạ và báo cáo chi tiết lưu cục bộ. |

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

Chạy PowerShell từ `D:/AI_Agent_ISO27001` trên `main`. Khối lệnh kiểm đúng đường dẫn và SHA-256 của baseline, bản kiểm kê và sidecar, snapshot Tracker, bảng ánh xạ, metadata tải/định danh và báo cáo lịch sử. Các tệp nằm trong `work/` cục bộ. Dùng tên đầu ra mới cho mỗi lượt.

```powershell
$locked = @{
  'work/a88-container-inventory-initial-2911.json' = '8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3'
  'work/a88-daily-1201/a88-inventory-08b11382ce92-20261201T052537359690Z.json' = '843c73cd5407d5f44fd5be39ee48335a90b7790630a4c3b2f34042fe92ee70b4'
  'work/a88-daily-1201/a88-inventory-08b11382ce92-20261201T052537359690Z.sha256' = '7156a654319eb5682b0897625ebe8957ddfb5a66c5eab0b7cb511cc31023faf0'
  'work/a88-debian-tracker-1201/tracker-http1.json' = '5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028'
  'work/a88-debian-tracker-1201/debian-source-map.tsv' = '3b46d0a1a737f4572bee729bc4f1cd9aaecba8cb8636dedca2e0b45addb81ea6'
  'work/a88-debian-tracker-1201/tracker-http1.headers' = 'f719c3372db2ad981873249e7d1c6226a6ee7505d3f12b9c41ead2f379d3b7bb'
  'work/a88-debian-tracker-1201/tracker-http1-retrieved-at.txt' = 'dfd3b0555920ebbfa7c3476d1e79f9abcc8ef12f5a103cbbfc4f96b06f399be9'
  'work/a88-debian-tracker-1201/debian-source-map-identity.txt' = 'ce3ac4441df2a81922c0decbffaba340368483fa97276e99c70c371e8c8ac1dc'
  'work/a88-debian-tracker-1201/debian-source-map-retrieved-at.txt' = '88c3e5c9a1df12edf1983f666a414f4f62273886e53f2e11206ea2a707872cc3'
  'work/a88-debian-tracker-1201/doi-chieu-a88-debian.json' = '307c7b192fba999f98745464706e62a860647f0a9b94f2674e6bec296c052854'
}
foreach ($path in $locked.Keys) {
  $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256 -ErrorAction Stop).Hash
  if ($actual -ne $locked[$path]) { throw "Sai SHA-256: $path" }
}

$out = "work/a88-debian-tracker-1201/doi-chieu-$(Get-Date -Format yyyyMMdd-HHmmss).json"
& .\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_debian_tracker `
  --inventory work/a88-daily-1201/a88-inventory-08b11382ce92-20261201T052537359690Z.json `
  --tracker work/a88-debian-tracker-1201/tracker-http1.json `
  --tracker-sha256 5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028 `
  --output $out
if ($LASTEXITCODE -ne 0) { throw "Đối chiếu Tracker thất bại." }
Get-FileHash -LiteralPath $out -Algorithm SHA256
```

Ở mốc thử ngày 01/12, kiểm thử tập trung đạt **24/24**, gồm ghép gói nguồn, sai bản phát hành, thiếu dữ kiện, ánh xạ mơ hồ và thứ tự phiên bản. Phép so độc lập trên đúng container khớp `dpkg --compare-versions` **246/246** cặp. Bộ Python đạt **673**, bỏ qua **8** bài PostgreSQL cần DSN thử. Ruff đạt trên các tệp thay đổi.

### Tái chạy trên main ngày 03/12

Kiểm lại SHA-256 của bản kiểm kê, Tracker, ánh xạ gói nguồn và báo cáo lịch sử; cùng ID container và image Debian Bookworm. Ghép thành công **105/105** dòng theo tên và phiên bản nhị phân sang gói nguồn, phiên bản nguồn và kiến trúc. So trực tiếp từng dòng với bản ngày 01/12, **0/105 dòng khác**, tất cả trường báo cáo khớp trừ giờ đối chiếu. Kết quả **53 / 49 / 3** giữ nguyên. Số **53** đếm dòng kiểm kê có gói nguồn khớp quy tắc. Ba dòng thiếu bản ghi Bookworm là **1** (`adduser`), **4** (`base-passwd`), **99** (`sysvinit-utils` → `sysvinit`).

Báo cáo mới `work/a88-debian-tracker-1201/doi-chieu-a88-debian-main-1203.json` có SHA-256 `3507623003ee85ced4cbd9b957215b36aae7a229fa814c694a4113c1072a8432`. Dùng bộ dữ liệu ngày 01/12 đã lưu. Kỳ thu 03/12 được theo dõi riêng theo giờ lịch.

## Đối chiếu kỳ 04/12 trên cùng snapshot Tracker

Đã xác minh SHA-256 của hai JSON kiểm kê với sidecar, snapshot Tracker và báo cáo lịch sử. Cả hai mốc dùng cùng tài sản, image Debian Bookworm, snapshot Tracker tải ngày **01/12 lúc 12:39:36 (UTC+7)** và quy tắc so phiên bản của `a88_debian_tracker`. Chạy lại mốc 01/12 cho kết quả trùng báo cáo đã lưu ngoài giờ chạy. Lượt 04/12 đo lúc **13:00:01.371026**, JSON gốc có SHA-256 `4eab850e2a3924c98509cafc8329414c8ac88be52b72985648d6a96c6c0cef3b`.

Ánh xạ 04/12 đọc bằng `dpkg-query` lúc **13:08:18 (UTC+7)**, sau giờ kiểm kê. Đã đối chiếu tên và phiên bản của đủ **105/105 dòng**, mỗi cặp có đúng một ánh xạ. Các cặp giữ nguyên phiên bản có ánh xạ giống ngày 01/12. SHA-256 của `debian-source-map.tsv` mới là `4e4006da93f22436f84de19539de7f3b63044304ca65dceaa7f38c1ffcc2ac0d`. SHA-256 của snapshot Tracker dùng ở cả hai mốc là `5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028`.

| Dòng 105 · `zlib1g:amd64` | Mốc sửa Bookworm trong snapshot | 01/12 · nguồn `zlib` `1:1.2.13.dfsg-1` | 04/12 · nguồn `zlib` `1:1.2.13.dfsg-1+deb12u1` |
| --- | --- | --- | --- |
| `CVE-2026-27171` | `1:1.2.13.dfsg-1+deb12u1` | Phiên bản thực đo dưới mốc sửa, khớp cảnh báo. | Phiên bản thực đo bằng mốc sửa, cảnh báo được loại theo quy tắc. |
| `CVE-2026-85091` | `1:1.2.13.dfsg-1+deb12u1` | Phiên bản thực đo dưới mốc sửa, khớp cảnh báo. | Phiên bản thực đo bằng mốc sửa, cảnh báo được loại theo quy tắc. |
| `CVE-2023-45853` | `open`, chưa có `fixed_version` | Khớp phiên bản kho Bookworm đã ghi, còn ứng viên ở cấp gói nguồn. | Khớp phiên bản `bookworm-security` đã ghi, còn ứng viên ở cấp gói nguồn. |

Cả hai mốc đo phiên bản gói nhị phân bằng phiên bản gói nguồn tương ứng ở bảng trên. Tổng **53 dòng có cảnh báo khớp quy tắc / 49 dòng chưa thấy cảnh báo áp dụng / 3 dòng thiếu dữ kiện Bookworm** giữ nguyên. Dòng 105 giảm từ **3 còn 1** cảnh báo khớp, vẫn nằm trong nhóm 53 vì `CVE-2023-45853` còn `open` ở cấp gói nguồn. Đây là kết quả ghép của snapshot ngày 01/12. [Rà phạm vi ảnh hưởng trên gói nhị phân ngày 04/12](#xác-định-phạm-vi-cve-2023-45853-trên-gói-nhị-phân)

Báo cáo cục bộ giữ riêng `work/a88-debian-tracker-1201/doi-chieu-a88-debian.json` cho 01/12 và `work/a88-debian-tracker-1201/20261204/doi-chieu-a88-debian-1204.json` cho 04/12. SHA-256 báo cáo 04/12 là `fb0e2ba7f16c19315bf95cb28bb445934217e6350e23f79ef4e1155e5b2dc164`. Tệp `doi-chieu-zlib1g-1201-1204.json` cùng thư mục lưu kết quả từng CVE ở hai mốc, gồm các cảnh báo đã loại.

Chạy lại từ thư mục gốc bằng snapshot và ánh xạ 04/12 đã lưu. Dùng tên đầu ra mới.

```powershell
$out = "work/a88-debian-tracker-1201/20261204/doi-chieu-$(Get-Date -Format yyyyMMdd-HHmmss).json"
& .\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_debian_tracker `
  --inventory work/a88-daily-1201/a88-inventory-08b11382ce92-20261204T060001371026Z.json `
  --tracker work/a88-debian-tracker-1201/20261204/tracker-http1.json `
  --tracker-sha256 5d34973152f079ec92845a2ffdab5b5efcd76305dabf653d7d2e0ac94287e028 `
  --output $out
```

### Xác định phạm vi CVE-2023-45853 trên gói nhị phân

**Ngày 04/12/2026 (UTC+7)** đối chiếu riêng phạm vi thành phần. Snapshot Tracker ngày 01/12 vẫn ghi `open` với `zlib` Bookworm, đồng thời ghi `nodsa_reason=ignored` vì `contrib/minizip` không được build. Trang Debian tra lại ngày 04/12 xác nhận CVE thuộc MiniZip. Debian Bookworm đóng gói thư viện MiniZip là `libminizip1` từ nguồn `minizip`. Bản báo cáo nguồn 01/12 và 04/12 giữ nguyên phép đếm **53/49/3** theo quy tắc đã khóa. [Debian Security Tracker](https://security-tracker.debian.org/tracker/CVE-2023-45853) · [Gói libminizip1 Bookworm](https://packages.debian.org/bookworm/libminizip1)

Trên `08b11382ce92`, `dpkg-query` xác nhận `zlib1g:amd64` đang cài, gói nhị phân và nguồn `zlib` đều ở `1:1.2.13.dfsg-1+deb12u1`. Danh mục chính thức và `.deb` đã kiểm SHA-256 từ chỉ mục Bookworm Security cùng kê hai đường dẫn `libz.so.1`, `libz.so.1.2.13` và ba tệp tài liệu. SHA-256 của thư viện đang cài trùng bản trong `.deb` (`ace5150912a174a4db94f1f8a92e201ded2cce24b50d535ef4617cb569efbb93`). `dpkg -V` ghi thiếu hai tệp changelog. Kết luận giới hạn ở gói nhị phân đang kiểm và thư viện runtime đã đối chiếu. [Phiên bản amd64 do Debian công bố](https://packages.debian.org/bookworm/zlib1g) · [Danh sách tệp Debian](https://packages.debian.org/bookworm/amd64/zlib1g/filelist)

**Kết luận kỹ thuật:** `CVE-2023-45853` không áp dụng cho `zlib1g:amd64` phiên bản trên ở container lab, vì gói không chứa thành phần MiniZip bị ảnh hưởng. Kết luận áp dụng cho cấu phần phân phối đã kiểm. Nguồn cục bộ `work/a88-debian-tracker-1201/20261204/a88-zlib1g-minizip-scope-1204.json` lưu đường dẫn, phiên bản, phạm vi, giờ đọc và hash.

Trên đầu việc `1a57e315-eeb9-42e9-84ce-4a7dc021420c`, mở **Bằng chứng sau khắc phục** để tải biên nhận gốc `WEB-c754c18490a80adb7a2b717223c674bf`. Ngay bên dưới, **Tài liệu tham chiếu · 6** có bảng từng CVE, bản rà MiniZip, hai báo cáo Tracker và hai JSON kiểm kê gốc. Đã dùng Edge để tải cả bảy tệp, kiểm SHA-256 và xác nhận lần nộp trùng dùng lại tệp. API vẫn ghi **Chờ xác minh** (`AWAITING_VERIFICATION`) và lịch sử xác minh chưa có kết luận. Hồ sơ tham chiếu chỉ phục vụ đối chiếu. Phiên bản bộ bằng chứng đã gửi, biên nhận và lịch sử phê duyệt giữ nguyên. [Mở đầu việc zlib1g trên Edge](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707)

## Nộp vào hồ sơ A.8.8 và rà một gói

Ngày **01/12/2026 lúc 12:48 (UTC+7)**, đã nộp báo cáo vào control A.8.8 của đợt Linux lab 2911. Luồng nhập nguồn giới hạn 100.000 ký tự mỗi tệp. Hai phần giữ đủ 105 dòng, mỗi phần ghi vị trí, hash bản báo cáo đầy đủ và phạm vi **đối chiếu kiểm kê tại một thời điểm**. Bản báo cáo đầy đủ, bản kiểm kê và bản Tracker vẫn lưu cục bộ. [Mở đúng phát hiện A.8.8](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)

| Phần | Mã nguồn | SHA-256 tệp đã nộp |
| --- | --- | --- |
| 1 | `WEB-9c1580733fc5c1f422b4ba898e357ac9` | `2cf8efbd08a1f01498e7ef977c22600ab4a5e305eca2860662e44909a0e1e038` |
| 2 | `WEB-b0745a38230ce7ab3d5c00957649ea3f` | `8a57728e2b728309d65c3f139081a59dde58b50d84ccb9426b335e12e01648f7` |

Đã dùng API để kiểm tra hash, kiểm tra trước khi nộp, tải lại bản gốc và xác nhận lần chạy lại dùng đúng hai mã nguồn trên. Trên Edge, mở cùng phát hiện, tải cả hai tệp bằng nút **Bản gốc**, đọc JSON và xác nhận SHA-256 cùng phạm vi. Đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d` vẫn **REWORK**, giữ kết luận **Cải thiện một phần** và biên nhận ứng dụng mẫu trước đó.

| Gói cần rà | Dữ kiện và kết luận |
| --- | --- |
| `zlib1g:amd64` | Dòng 105 của bản kiểm kê ghi phiên bản nhị phân `1:1.2.13.dfsg-1`. Lần đọc lại `dpkg-query` xác nhận trạng thái `installed`, kiến trúc amd64 và gói nguồn `zlib` cùng phiên bản. Debian ghi đúng phiên bản Bookworm này bị ảnh hưởng bởi `CVE-2026-27171`. Debian công bố bản sửa `1:1.2.13.dfsg-1+deb12u1` và có gói nhị phân amd64 cùng mốc. Kết luận áp dụng ở cấp gói cài đặt. [CVE trên Tracker](https://security-tracker.debian.org/tracker/CVE-2026-27171) · [DLA-4951-1](https://security-tracker.debian.org/tracker/DLA-4951-1) · [Gói Debian amd64](https://packages.debian.org/bookworm/amd64/zlib1g) |
| `adduser` `3.134`, `base-passwd` `3.6.1`, `sysvinit-utils` `3.06-4` | Ba dòng vẫn **Chưa đủ dữ kiện**. Cần xác nhận từ Debian cho đúng gói nguồn `adduser`, `base-passwd`, `sysvinit` và bản phát hành Bookworm, gồm trạng thái ảnh hưởng, phạm vi phiên bản và mốc sửa nếu có. |

### Nháp cập nhật để duyệt

Nháp ban đầu `fed60ac3-99e4-407b-b636-af2db17a4e93` được lập ở trạng thái **Chờ duyệt kế hoạch**. Đích là container `08b11382ce92` cùng ID đầy đủ và image trong báo cáo. Phạm vi là `zlib1g:amd64` từ `1:1.2.13.dfsg-1` tới `1:1.2.13.dfsg-1+deb12u1` theo DLA-4951-1. [Mở mốc đang trình duyệt](#nháp-mới-trên-bộ-nguồn-hiện-hành)

- Ở lần rà ban đầu, `apt-cache policy` chỉ thấy phiên bản đang cài và `dpkg --verify` báo thiếu hai tệp changelog tài liệu. Kết quả kiểm chỉ mục, mô phỏng và phục hồi được ghi bên dưới.
- Phép đo dự kiến sau khi được duyệt và thực thi gồm phiên bản gói nhị phân và gói nguồn, kiến trúc, trạng thái cài, kiểm tra thư viện và dịch vụ phụ thuộc trên cùng tài sản. Lưu thời điểm, SHA-256 và biên nhận. Đến lúc bàn giao, phiên bản đo được vẫn là `1:1.2.13.dfsg-1`.
- Hồ sơ quét theo kỳ **02–05/12 lúc 13:00**, kỳ riêng **06/12 lúc 19:15** và hồ sơ vá OS trên VM tiếp tục theo dõi riêng. Ca VM còn chờ mã VM, quyền, mã bản vá, phiếu duyệt và checkpoint. Hai phần vừa nộp bổ sung căn cứ tình trạng gói tại một thời điểm.

### Kiểm tra trước khi trình duyệt cập nhật

Ngày **01/12/2026 lúc 12:54 (UTC+7)**, container gốc `08b11382ce92` báo Debian 12 Bookworm, kiến trúc amd64 và `zlib1g:amd64` đang cài ở `1:1.2.13.dfsg-1`. APT gốc đã khai báo `bookworm-security` trong `debian.sources` và có keyring Debian. Thư mục `/var/lib/apt/lists` trống. [Dockerfile](../lab_a8/Dockerfile) xóa chỉ mục sau bước dựng ảnh, vì vậy dữ liệu APT gốc chỉ có bản đang cài từ `/var/lib/dpkg/status`.

| Kiểm tra | Kết quả |
| --- | --- |
| Bản sao `a88-zlib-preflight-1201` (`ca06504bc056`) | Dùng đúng ảnh `sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db`. Hash cơ sở gói và cấu hình nguồn trùng container gốc. Làm mới chỉ mục trong thư mục tạm trên bản sao, không công bố cổng. |
| Nguồn ứng viên | `https://security.debian.org/debian-security bookworm-security/main amd64` cung cấp `1:1.2.13.dfsg-1+deb12u1`. APT xác minh `InRelease` với Debian archive keyring, chữ ký Bookworm hợp lệ và `gpgv` trả 0. Hash gói trong chỉ mục khớp trang Debian. [DLA-4951-1](https://security-tracker.debian.org/tracker/DLA-4951-1) · [Metadata gói amd64](https://packages.debian.org/bookworm/amd64/zlib1g/download) |
| Mô phỏng APT | `1 upgraded, 0 newly installed, 0 to remove`. Chỉ `zlib1g:amd64` thay đổi, `libc6 (>= 2.14)` đã được đáp ứng. Cơ sở gói trên bản sao giữ cùng SHA-256 sau mô phỏng. |
| Phục hồi thử | Container `a88-zlib-restore-check-1201` (`dbf740bf983e`) được dựng từ cùng ảnh với mạng tắt. Cơ sở gói khớp hash và phép nén/giải nén mẫu đạt. Container gốc vẫn `healthy`, hash cơ sở gói khớp, chỉ mục vẫn trống và phiên bản đang cài giữ nguyên. |
| Hồ sơ | Đã kiểm hash hai nguồn đã nộp và cập nhật nháp `fed60ac3-99e4-407b-b636-af2db17a4e93` qua lệnh `edit`, vẫn **Chờ duyệt kế hoạch**. Đầu việc trước vẫn **REWORK**. |

**Dòng trình duyệt** — Debian Bookworm lab `08b11382ce92` · `zlib1g:amd64` · `1:1.2.13.dfsg-1` → `1:1.2.13.dfsg-1+deb12u1` · Debian `bookworm-security/main` · **0 phụ thuộc thay đổi**.

Trước khi thực thi sau phê duyệt, ghi lại đích và cửa sổ triển khai, sao lưu dữ liệu và cấu hình bind mount liên quan, xác nhận lại mô phỏng chỉ đổi gói này. Nếu phải phục hồi từ ảnh gốc và dữ liệu đã lưu, container thay thế có ID mới và cần baseline riêng. Sau khi thực thi, đọc độc lập phiên bản nhị phân, gói nguồn, kiến trúc và trạng thái cài trên đúng target đã duyệt, so danh sách gói trước–sau, kiểm thư viện và tình trạng dịch vụ rồi lưu biên nhận. **Chưa áp dụng bản vá.**

Các log APT ngày 01/12 nằm trong thư mục lưu trữ `work/main-tuan8-1201/work/a88-debian-tracker-1201/`. Bộ Tracker ở thư mục gốc dùng các đầu vào trong khối lệnh trên. `zlib-apt-simulate.log` có SHA-256 `511a43f8bfcfa691c60c8562cc2f7264d8c4c608aaa77113ab12389f64bbb9ac`. Tệp `zlib-bookworm-security-InRelease` có SHA-256 `b5bae8d1dc84356167874eff9e07ff74a7ae7d7f730f73427a56891b61c24096`. Kết quả chỉ dùng cho gói trên container lab. Hồ sơ vá OS trên VM và lịch thu kiểm kê được theo dõi riêng.

### Kiểm lại trước khi Toàn duyệt

- Đã đọc lại container `08b11382ce92`. Phiên bản đang cài và SHA-256 của cơ sở gói khớp đầu vào mô phỏng, chỉ mục trên container gốc vẫn trống. Trên bản sao tắt mạng, `gpgv` xác minh `InRelease` bằng keyring Debian, SHA-256 của chỉ mục amd64 khớp giá trị trong tệp đã ký. Chạy lại `apt-get -s` cho kết quả **1 gói nâng, 0 gói thêm, 0 gói gỡ**. Log cục bộ tại `zlib-offline-recheck-2199858/recheck.log` trong cùng thư mục lưu trữ ngày 01/12.
- Hai mã nguồn đã lưu trong DB nhưng API tải bản gốc trả HTTP 404 do hai tệp còn nằm trong kho của worktree. Đã khôi phục đúng hai tệp có SHA-256 khớp vào kho của backend tại cổng 8000. API trả HTTP 200 và Edge tải được cả hai bằng nút **Bản gốc**. Kết quả kiểm nằm trong `recheck-originals-2199858.json` và `kiem-tra-edge-a88-2199858.json` cùng thư mục minh chứng. Giữ nguyên mã nguồn, nháp **Chờ duyệt** và đầu việc trước **REWORK**.
- Nháp `fed60ac3-99e4-407b-b636-af2db17a4e93` lưu lịch sử kiểm trước. Chuyên viên xem xét nháp mới trên mốc nguồn hiện hành ở phần cuối hồ sơ. Ca vá OS trên VM vẫn chờ quản lý lab cấp mã VM, quyền truy cập, mã bản vá, phiếu duyệt và checkpoint. [Mở phát hiện cũ](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)

### Kiểm trạng thái phê duyệt và điều kiện thực thi

Lúc **19:32 ngày 01/12/2026 (giờ Việt Nam)**, API cổng 8000 trả đúng nháp `fed60ac3-99e4-407b-b636-af2db17a4e93` ở trạng thái **Chờ duyệt**, lịch sử chưa có sự kiện `approve` và chưa có người thực hiện hoặc hạn. Cổng 57628 dùng bộ hồ sơ demo cô lập và không chứa đầu việc này.

- Bộ nguồn hiện hành đã khác mốc nguồn của phát hiện. Luồng phê duyệt hiện tại yêu cầu chuyên viên lập phát hiện trên mốc nguồn hiện hành trước khi duyệt. Thao tác A.8.8 đã đăng ký chỉ thay ứng dụng mẫu `iso-demo-inventory`. Ca nâng gói Debian cần quy trình lab được phép cho đúng gói và tài sản.
- Đã đọc lại đúng container `08b11382ce92`. Container healthy, `zlib1g:amd64` vẫn ở `1:1.2.13.dfsg-1`, SHA-256 cơ sở gói khớp mốc lưu. Cả hai nguồn đã nộp tải được và khớp hash. Chữ ký Debian và hash chỉ mục khớp. APT trên bản sao tắt mạng tiếp tục báo **1 nâng, 0 thêm, 0 gỡ**. Bản sao phục hồi từ ảnh gốc có cùng hash cơ sở gói và kiểm nén/giải nén đạt.
- Trạng thái thực thi là **Chưa chạy**. Chưa có biên nhận cập nhật, mã nguồn đo sau hoặc kết luận xác minh cho nháp này. Biên bản trước thực thi `zlib-preexecution-status-1201.json` nằm trong thư mục lưu trữ ngày 01/12. Đầu việc cũ `82fe9cee-ccba-4606-a2e0-c2e70152082d` vẫn **REWORK**. Kỳ kiểm kê và ca vá OS trên VM được theo dõi riêng.

### Nháp mới trên bộ nguồn hiện hành

Tại cổng 8000, bộ nguồn của phát hiện cũ có 1 tệp. Bộ hiện hành có 6 tệp. Nguồn cũ giữ nguyên mã và SHA-256, rubric giữ nguyên. Năm nguồn bổ sung làm mốc bằng chứng thay đổi. API vẫn đối chiếu mốc này khi duyệt.

| Nguồn bổ sung | Vai trò |
| --- | --- |
| `WEB-2c408716b50408e37e611a04b666634a` | Biên nhận ứng dụng mẫu `iso-demo-inventory`. |
| `WEB-d755782d3355988b69fce1647d8b5abf`, `WEB-440b397e35f5d03faf2775e62147402a` | Bản kiểm kê gốc và lượt kiểm kê lại của lab. |
| `WEB-9c1580733fc5c1f422b4ba898e357ac9`, `WEB-b0745a38230ce7ab3d5c00957649ea3f` | Hai phần đối chiếu Debian 01/12, căn cứ trực tiếp của nháp nâng gói. |

Đã lập phát hiện `6a61e24e-0779-4342-8fcd-7c39697b9707` và nháp **`1a57e315-eeb9-42e9-84ce-4a7dc021420c`** bằng luồng Tư vấn & khắc phục. Nháp **Chờ duyệt kế hoạch**, có đủ sáu mã nguồn và hash trên mốc mới. Trong phát hiện và lý do của nháp có ghi lại mã phát hiện và nháp trước để truy lịch sử. [Mở phát hiện mới](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707) · [Mở phát hiện trước](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)

**Phạm vi duyệt** — Debian 12 Bookworm amd64 lab `08b11382ce92` · `zlib1g:amd64` · thực đo `1:1.2.13.dfsg-1` → đề xuất `1:1.2.13.dfsg-1+deb12u1` · Debian `bookworm-security/main` · mô phỏng **1 nâng, 0 thêm, 0 gỡ**. Lần đọc lại xác nhận ID, image, sức khỏe container và hash cơ sở gói vẫn khớp biên bản APT và thử phục hồi.

#### Thực hiện thủ công sau khi duyệt

1. Chuyên viên mở nháp mới, chọn người vận hành lab, hạn hoàn thành và ghi phạm vi gồm ID đầy đủ, gói, hai phiên bản, cửa sổ thực hiện và phương án phục hồi trước khi bấm **Duyệt và giao thực hiện**. Người vận hành đối chiếu bản duyệt đã lưu với mốc nguồn và tình trạng đích ngay trước thao tác. Dừng khi bất kỳ thông tin nào đã thay đổi.
2. Trên bản sao cô lập, người vận hành xác minh lại chỉ mục còn hiệu lực bằng Debian archive keyring. Khóa đúng tệp `.deb` amd64 và đối chiếu SHA-256 trong chỉ mục đã ký. Giữ container đích ở cấu hình mạng hiện tại. Trước khi áp dụng, bảo toàn dữ liệu và cấu hình bind mount liên quan, lưu danh sách toàn bộ gói và thử mô phỏng APT với phiên bản chính xác, chế độ chỉ nâng gói đã cài và cấm gỡ gói. Phải còn đúng một gói nâng, không thêm hoặc gỡ gói nào.
3. Người có quyền dùng quy trình APT đã duyệt của lab với gói đã xác minh. Ghi người chạy, cửa sổ thực tế, log và mã thoát. Nếu cần phục hồi theo quy trình đã duyệt, dùng ảnh gốc đã thử và dữ liệu đã lưu. Container dựng lại có ID mới phải lập mốc riêng. Nút **Chạy cập nhật ứng dụng mẫu** chỉ dùng trong ca `iso-demo-inventory`.
4. Đọc lại bằng `dpkg-query` từ một lượt riêng trên cùng ID. Ghi phiên bản nhị phân và gói nguồn, kiến trúc, trạng thái cài, chênh lệch danh sách gói, health và phép thử nén/giải nén. Lưu số đo thực tế kể cả khi khác dự kiến.
5. Biên nhận JSON ghi mã đợt, phát hiện, đầu việc và thông tin sự kiện duyệt gồm người duyệt, giờ duyệt. Kèm ID/image, nguồn chỉ mục và SHA-256 gói, thời điểm và SHA-256 của phép đo trước–sau, log thực thi và mã thoát. Người vận hành nộp trong **Hồ sơ bằng chứng A.8.8** của đúng đợt, rồi mở nháp đã giao để **gắn mã nguồn**, hoàn thành các bước và **gửi xác minh**. Chuyên viên xác minh độc lập đối chiếu cùng đích và phạm vi gói trước khi ghi kết luận.

Edge mở đúng phát hiện mới ở cổng 8000, hiển thị nút duyệt, tải được hai bản gốc khớp SHA-256 và mở lại đúng phát hiện sau khi tải lại trang. Thẻ nâng gói dùng luồng thực hiện thủ công. Phát hiện cũ vẫn mở được với đầu việc **REWORK**.

Minh chứng lập nháp trong thư mục lưu trữ ngày 01/12 gồm `zlib-source-delta-1201.json`, `zlib-rebind-target-1201.log`, `zlib-followup-1201.json` và `zlib-followup-edge-1201.json`. Lịch kiểm kê, đầu việc **REWORK** và hồ sơ vá OS trên VM tiếp tục theo dõi riêng.

### Biên nhận nâng một gói đã duyệt ngày 01/12

API cổng 8000 ghi phê duyệt lúc **19:43:51 giờ Việt Nam** cho đúng đầu việc `1a57e315-eeb9-42e9-84ce-4a7dc021420c`, giao Trần Văn Toàn. Mốc nguồn, rubric, hồ sơ đợt, ID đầy đủ và image của container `08b11382ce92` đều trùng mốc duyệt. Khóa SHA-256 của kế hoạch trong biên nhận. [Mở đầu việc](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707)

| Mốc | Kết quả trong cùng container |
| --- | --- |
| Trước lúc 19:48:58 | `zlib1g:amd64` ở `1:1.2.13.dfsg-1`, trạng thái `installed`. Container `healthy`, mạng `none`. |
| Kiểm nguồn và phục hồi | Tệp `.deb` khớp SHA-256 `ad9f1ea0537a32c9eaecc619563a9db596a5dee33afce8393b1083f22d301e1d` từ chỉ mục Bookworm Security đã xác minh chữ ký. Ảnh phục hồi cục bộ `sha256:e28b986cd960b0aec9ce39e9babd28b51769d93d75b69c4c14d3e7e9485e66f6` khớp hash cơ sở gói trước cập nhật và chạy thử nén/giải nén đạt trên bản sao. |
| Áp dụng lúc 19:49:52 | Mô phỏng trên đích báo **1 nâng, 0 thêm, 0 gỡ**. APT đọc tệp `.deb` cục bộ với danh sách kho trống trong lab ngoại tuyến, chạy đúng một lần trên đích và trả mã **0**. |
| Đo lại lúc 19:49:53 | `dpkg-query` độc lập đọc `1:1.2.13.dfsg-1+deb12u1` ở gói nhị phân và gói nguồn. So toàn bộ danh sách dpkg chỉ thấy `zlib1g:amd64` đổi phiên bản. Phép thử nén/giải nén đạt, container vẫn `healthy` và mạng `none`. |

Biên nhận JSON mang mã nguồn **`WEB-c754c18490a80adb7a2b717223c674bf`**, SHA-256 `e6e07a23e973e0d49a45c22bd405ee366655b0f96362982cee7ead160dd56f67`. Đã nộp vào A.8.8 và gắn đúng đầu việc, API tải lại khớp từng byte. Edge hiển thị nguồn đã gắn, tải đúng bản gốc và hiển thị nút gửi xác minh. Biên nhận đã kiểm SHA-256 được lưu cục bộ tại `work/a88-debian-tracker-1201/zlib-approved-execution-1201/a88-zlib1g-before-after-1201.json` từ dự án gốc. Hai phép đo và log thực thi ngày 01/12 nằm ở thư mục lưu trữ.

API ngày 03/12 trả **Chờ xác minh** (`AWAITING_VERIFICATION`), chưa có bản ghi kết luận. Người xác minh dùng biên nhận có nguồn đã gắn để đối chiếu. Kết quả kỹ thuật chỉ xác nhận cập nhật một gói trên container lab. Lịch kiểm kê, ca vá OS trên VM và đầu việc **REWORK** cũ giữ mốc riêng.
