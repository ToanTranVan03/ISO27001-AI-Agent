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

Nháp `fed60ac3-99e4-407b-b636-af2db17a4e93` đang **Chờ duyệt kế hoạch**. Đích là container `08b11382ce92` cùng ID đầy đủ và image trong báo cáo. Phạm vi là `zlib1g:amd64` từ `1:1.2.13.dfsg-1` tới `1:1.2.13.dfsg-1+deb12u1` theo DLA-4951-1.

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

Minh chứng cục bộ nằm trong `work/a88-debian-tracker-1201/` của worktree. `zlib-apt-simulate.log` có SHA-256 `511a43f8bfcfa691c60c8562cc2f7264d8c4c608aaa77113ab12389f64bbb9ac`. Tệp `zlib-bookworm-security-InRelease` có SHA-256 `b5bae8d1dc84356167874eff9e07ff74a7ae7d7f730f73427a56891b61c24096`. Kết quả chỉ dùng cho gói trên container lab. Hồ sơ vá OS trên VM và lịch thu kiểm kê được theo dõi riêng.

### Kiểm lại trước khi Toàn duyệt

- Đã đọc lại container `08b11382ce92`. Phiên bản đang cài và SHA-256 của cơ sở gói khớp đầu vào mô phỏng, chỉ mục trên container gốc vẫn trống. Trên bản sao tắt mạng, `gpgv` xác minh `InRelease` bằng keyring Debian, SHA-256 của chỉ mục amd64 khớp giá trị trong tệp đã ký. Chạy lại `apt-get -s` cho kết quả **1 gói nâng, 0 gói thêm, 0 gói gỡ**. Log cục bộ tại `work/a88-debian-tracker-1201/zlib-offline-recheck-2199858/recheck.log`.
- Hai mã nguồn đã lưu trong DB nhưng API tải bản gốc trả HTTP 404 do hai tệp còn nằm trong kho của worktree. Đã khôi phục đúng hai tệp có SHA-256 khớp vào kho của backend tại cổng 8000. API trả HTTP 200 và Edge tải được cả hai bằng nút **Bản gốc**. Kết quả kiểm nằm trong `recheck-originals-2199858.json` và `kiem-tra-edge-a88-2199858.json` cùng thư mục minh chứng. Giữ nguyên mã nguồn, nháp **Chờ duyệt** và đầu việc trước **REWORK**.
- Toàn hoặc chuyên viên có quyền mở phát hiện, tìm nháp `fed60ac3-99e4-407b-b636-af2db17a4e93`, so đích và dòng trình duyệt rồi dùng **Duyệt và giao thực hiện** khi đồng ý. Trước khi áp dụng, người thực hiện kiểm lại nguồn đang hiệu lực, cửa sổ thao tác và phương án phục hồi. Ca vá OS trên VM vẫn chờ quản lý lab cấp mã VM, quyền truy cập, mã bản vá, phiếu duyệt và checkpoint. [Mở đúng phát hiện A.8.8](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)

### Kiểm trạng thái phê duyệt và điều kiện thực thi

Lúc **19:32 ngày 01/12/2026 (giờ Việt Nam)**, API cổng 8000 trả đúng nháp `fed60ac3-99e4-407b-b636-af2db17a4e93` ở trạng thái **Chờ duyệt**, lịch sử chưa có sự kiện `approve` và chưa có người thực hiện hoặc hạn. Cổng 57628 dùng bộ hồ sơ demo cô lập và không chứa đầu việc này.

- Bộ nguồn hiện hành đã khác mốc nguồn của phát hiện. Luồng phê duyệt hiện tại yêu cầu chuyên viên lập phát hiện trên mốc nguồn hiện hành trước khi duyệt. Thao tác A.8.8 đã đăng ký chỉ thay ứng dụng mẫu `iso-demo-inventory`. Ca nâng gói Debian cần quy trình lab được phép cho đúng gói và tài sản.
- Đã đọc lại đúng container `08b11382ce92`. Container healthy, `zlib1g:amd64` vẫn ở `1:1.2.13.dfsg-1`, SHA-256 cơ sở gói khớp mốc lưu. Cả hai nguồn đã nộp tải được và khớp hash. Chữ ký Debian và hash chỉ mục khớp. APT trên bản sao tắt mạng tiếp tục báo **1 nâng, 0 thêm, 0 gỡ**. Bản sao phục hồi từ ảnh gốc có cùng hash cơ sở gói và kiểm nén/giải nén đạt.
- Trạng thái thực thi là **Chưa chạy**. Chưa có biên nhận cập nhật, mã nguồn đo sau hoặc kết luận xác minh cho nháp này. Lưu biên bản kiểm cục bộ tại `work/a88-debian-tracker-1201/zlib-preexecution-status-1201.json`. Đầu việc cũ `82fe9cee-ccba-4606-a2e0-c2e70152082d` vẫn **REWORK**. Kỳ kiểm kê và ca vá OS trên VM được theo dõi riêng.
