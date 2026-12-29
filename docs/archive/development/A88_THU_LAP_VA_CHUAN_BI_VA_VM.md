# A.8.8 · Thu lại kiểm kê container và chuẩn bị hồ sơ vá VM

Mốc đối chiếu `16db49b` · đợt ABC Linux Lab – ReAct A88 acceptance 2911 · đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d`. [Mở phát hiện](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e).

| Mốc | Phạm vi và giá trị sử dụng |
| --- | --- |
| 29/11/2026 19:16:49 UTC+7 | Kiểm kê gói thật trên Docker Debian 12, tài sản `08b11382ce92`, profile `mixed`. Nguồn đã nộp `WEB-d755782d3355988b69fce1647d8b5abf`. [Mốc gốc](../verification/A88_KIEM_KE_CONTAINER_2911.md). |
| 29/11/2026 19:21:52 UTC+7 | Chạy thử bằng phép đo mới trên cùng container, cùng image, probe và danh mục cảnh báo. Kết quả đối chiếu dùng cảnh báo mô phỏng. Bản thử cách mốc gốc khoảng 5 phút, lưu cục bộ phục vụ kiểm tra công cụ. |
| Các `scanner.log` tìm được | Nằm trong các bộ replay, ứng viên hoặc regression. Thiếu liên kết đủ căn cứ với lịch chạy của tài sản và đợt này. |

## Lệnh thu lặp lại

Chạy từ thư mục gốc với Docker lab đang hoạt động. Đổi `collection` thành `smoke` khi thử công cụ.

```powershell
python -m evidence_collectors.a88_repeat_inventory --baseline work/a88-container-inventory-initial-2911.json --output-dir work/a88-repeat-2911 --purpose collection
```

Tệp JSON và sidecar SHA-256 được đặt theo múi giờ UTC và thời điểm quan sát. Công cụ kiểm tra hash nguồn gốc trước khi đọc, dùng ID container đầy đủ để gọi probe, đối chiếu asset, image, phiên bản công cụ và hash danh mục. Đổi container hoặc danh mục cần lập mốc mới. Mỗi báo cáo vẫn cần đối chiếu với lịch độc lập để xác định tính định kỳ.

**Lịch Toàn xác nhận ngày 29/11/2026** — Toàn phụ trách kiểm kê gói trên tài sản Docker Debian 12 `08b11382ce92`, profile `mixed`, theo đúng phạm vi và nguồn cảnh báo trong baseline `work/a88-container-inventory-initial-2911.json`. Nguồn cảnh báo là dữ liệu mô phỏng của lab (`LAB-ADVISORY-001-NOT-A-CVE`). Lịch là mỗi Chủ nhật lúc **19:15 giờ Việt Nam (UTC+7)**. [Kết quả kỳ riêng ngày 06/12](#kỳ-riêng-ngày-06122026)

### Kỳ riêng ngày 06/12/2026

**Rà đầu vào ngày 08/12/2026.** API đợt lab tại cổng 8000 vẫn ghi đầu việc mẫu **REWORK** trong phát hiện `5b87815a-fe78-40bd-9a95-cbdc395f302e`. Kho tiếp nhận đợt chính vẫn trống. Chưa thấy đầu vào mới về lịch sử quét đúng phạm vi hoặc hồ sơ vá OS được phép sử dụng để chuẩn bị gửi xác minh lại. Kỳ 06/12 chỉ ghi kiểm kê gói Debian lab với danh mục cảnh báo mô phỏng.

> **Gửi IT/ATTT.** Nhờ cung cấp chính sách tần suất quét đang hiệu lực và các báo cáo quét gốc đúng kỳ, cùng mã tài sản, phạm vi, công cụ và nguồn cảnh báo. Ghi lý do kỳ nào bị lỡ nếu có.

> **Gửi quản lý lab.** Nhờ xác nhận VM được phép sử dụng, mã VM, mã bản vá và phiếu duyệt đúng đích. Khi đã thực hiện, nộp phép đo trước, biên nhận áp dụng và phép đo sau trên cùng VM, kèm mốc giờ và SHA-256 của từng tệp.

Nộp nội bộ trong mục **Đọc tiêu chí & bổ sung bằng chứng** của A.8.8. Người xác minh chỉ xem xét lại sau khi đủ nguồn cho từng tiêu chí. [Mở A.8.8 đợt chính](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976) · [Mở phát hiện REWORK trong lab](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)

Tác vụ Windows `ISO27001-A88-Inventory-20261206` được đặt chạy một lần lúc **19:15:00 UTC+7**. Tác vụ dùng Python trong `.venv`, chạy từ `D:/AI_Agent_ISO27001` và cần phiên Windows đã đăng nhập cùng Docker Desktop và container `iso-a8-lab` đang hoạt động.

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_daily_inventory --schedule 2026-12-06 collect
& .\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_daily_inventory --schedule 2026-12-06 status
```

Dòng `collect` là lệnh của tác vụ đã đặt. Dùng `status` để kiểm tra kết quả. Kỳ riêng áp dụng cửa sổ **19:00–19:30 UTC+7** quanh mốc 19:15, gồm cả hai đầu mốc. Một bản được xếp **Đúng kỳ** khi có mục đích `collection`, đúng thời điểm, tài sản và phạm vi baseline, có dữ liệu gói đọc được, khớp SHA-256 và là bản hợp lệ duy nhất đã được chấp nhận cho kỳ đó. Kết quả JSON và tệp `.sha256` vào `work/a88-repeat-2911`, log tác vụ vào `work/a88-repeat-2911/task-20261206.log`.

Kiểm tra chuẩn bị ngày 05/12 xác nhận đúng container, image, hash probe và phiên bản công cụ. Lệnh đọc thử trả **105 dòng gói**. Chạy lại **21 bài kiểm thử** ngày 06/12 đều đạt, gồm ca đúng mốc, hai biên cửa sổ, trước giờ, sau giờ, nhầm mốc 13:00 và thu trùng.

| Kỳ dự kiến (UTC+7) | Giờ thu thực tế (UTC+7) | Mã tài sản | Báo cáo | Trạng thái |
| --- | --- | --- | --- | --- |
| 06/12/2026 19:15 | 06/12/2026 19:15:03.409570 | `08b11382ce92` | `a88-inventory-08b11382ce92-20261206T121503409570Z.json` | **Đúng kỳ** · 105 dòng gói · SHA-256 khớp. |

Tác vụ tự chạy và trả mã thoát **0**. Task Scheduler ghi `LastRunTime` **19:15:15 (UTC+7)**. Phân loại ở bảng dùng thời điểm quan sát trong JSON. Đã tính lại SHA-256 của JSON gốc và đối chiếu sidecar, kết quả `02e21b987ca4546ab320d593fbd5c35e6a52b0575b9d9fd7db5d653ad3431889`. JSON, sidecar và log gốc `task-20261206.log` ở `work/a88-repeat-2911/`.

So với bản thu **05/12**, cùng container có **105 dòng ở mỗi mốc**, **0 gói thêm, 0 gói bớt, 0 gói đổi phiên bản**. `zlib1g:amd64` vẫn là `1:1.2.13.dfsg-1+deb12u1`, đã kiểm tra lại chỉ đọc bằng `dpkg-query`. Đây là kỳ riêng của kiểm kê gói Debian trong lab với danh mục cảnh báo mô phỏng `LAB-ADVISORY-001-NOT-A-CVE`. Chuỗi thử 02–05/12 giữ kết quả **2/4 kỳ hợp lệ**.

## Chuỗi kiểm kê hằng ngày trong lab

Ngày **01/12/2026 lúc 12:25:37 (UTC+7)**, bộ thu chỉ đọc lấy **105 dòng phiên bản gói** từ đúng container Debian `08b11382ce92` bằng `dpkg-query 1.21.23`, profile `mixed`. ID container, image, công cụ, hash probe và hash baseline khớp. Danh mục mô phỏng có mã `LAB-ADVISORY-001-NOT-A-CVE` và SHA-256 `eb1f2a22e83f8345d8318527c1d194e31663b0bba702daf4795885ef3a706bb8`.

- Bản gốc cục bộ `work/a88-daily-1201/a88-inventory-08b11382ce92-20261201T052537359690Z.json` có SHA-256 `843c73cd5407d5f44fd5be39ee48335a90b7790630a4c3b2f34042fe92ee70b4`, khớp tệp `.sha256`.
- Đã chuẩn bị manifest tại `work/a88-daily-1201/intake-review-only/781f9732-aab8-46ec-9399-d2f51d201d9e/A.8.8/manifest.json`. Connector kiểm được **1 nguồn, 0 lỗi**. Đây là hồ sơ để rà một phép đo ngoài lịch, lưu cục bộ ngoài kho nộp vào ứng dụng. Baseline truy về phát hiện `5b87815a-fe78-40bd-9a95-cbdc395f302e`.
- Các `scanner.log` tìm thấy thuộc bộ replay hoặc ca ứng viên đã dựng. Hai lượt thu lặp ngày 29/11 được ghi mục đích `smoke`. Lượt 01/12 cũng là `smoke`, chưa có chuỗi đúng kỳ đủ căn cứ.

Chuỗi thử riêng `A88-DAILY-1201` dự kiến thu lúc **13:00 (UTC+7), từ 02/12 đến 05/12/2026**. Mỗi kỳ chấp nhận một báo cáo trong khoảng 12:45–13:15. Các kỳ 03/12, 04/12 và 05/12 dùng tác vụ Windows riêng, mỗi tác vụ chạy một lần. Kỳ Chủ nhật **06/12 lúc 19:15** tiếp tục dùng `work/a88-repeat-2911` tại thư mục gốc của dự án theo lịch đã chốt.

Với kỳ thu thủ công, chạy dòng PowerShell sau từ thư mục gốc `D:\AI_Agent_ISO27001` trong cửa sổ đã chốt. Nếu tác vụ có lỗi, chạy `status` để kiểm kết quả trước khi thử lại trong cửa sổ.

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m evidence_collectors.a88_daily_inventory collect
```

Lệnh lưu JSON gốc và tệp `.sha256` tại `work/a88-daily-1201` tính từ thư mục gốc. Lệnh in SHA-256 và bảng theo dõi sau khi lưu. Đổi `collect` thành `status` để đọc lại bảng và tính lại SHA-256 của từng tệp mà không cần bật Docker. Công cụ báo lỗi nếu Docker chưa sẵn sàng, container tắt, tài sản hoặc image khác baseline, hoặc kỳ này đã có báo cáo hợp lệ. Giờ đo lấy từ phép thu thực tế. Nếu bắt đầu trong cửa sổ nhưng giờ đo vượt cửa sổ, báo cáo được xếp **Ngoài lịch**.

| Kỳ dự kiến (UTC+7) | Giờ thu thực tế (UTC+7) | Mã tài sản | Báo cáo | Trạng thái khi kiểm |
| --- | --- | --- | --- | --- |
| — | 01/12/2026 12:25:37 | `08b11382ce92` | `a88-inventory-08b11382ce92-20261201T052537359690Z.json` | Ngoài lịch · 105 dòng gói · cảnh báo mô phỏng |
| 02/12/2026 13:00 | — | `08b11382ce92` | — | Đã lỡ kỳ, chưa có báo cáo hợp lệ. |
| 03/12/2026 13:00 | — | `08b11382ce92` | — | Đã lỡ kỳ. Tác vụ chạy lúc 13:00, mã thoát 1 vì container tắt. |
| 04/12/2026 13:00 | 04/12/2026 13:00:01 | `08b11382ce92` | `a88-inventory-08b11382ce92-20261204T060001371026Z.json` | Đúng kỳ · 105 dòng gói · cảnh báo mô phỏng · SHA-256 khớp. |
| 05/12/2026 13:00 | 05/12/2026 13:00:03 | `08b11382ce92` | `a88-inventory-08b11382ce92-20261205T060003120161Z.json` | Đúng kỳ · 105 dòng gói · cảnh báo mô phỏng · SHA-256 khớp. |

Log của tác vụ 03/12 ở `work/a88-daily-1201/task-20261203.log`. Ngày 04/12, phép kiểm lúc **12:57:19** đọc được 105 dòng trên đúng container. Tác vụ `ISO27001-A88-Inventory-20261204` tự chạy lúc **13:00:00** từ thư mục gốc và trả mã thoát **0**. Mở JSON gốc và tệp `.sha256` trong `work/a88-daily-1201/` xác nhận phép đo lúc **13:00:01.371026 (UTC+7)**, đúng tài sản và đúng cửa sổ. SHA-256 là `4eab850e2a3924c98509cafc8329414c8ac88be52b72985648d6a96c6c0cef3b`. Log gốc là `task-20261204.log`. Bản `task-20261204-readable.log` chỉ chuyển mã để đọc tiếng Việt.

So với bản ngoài lịch lúc **12:25:37 ngày 01/12** trên cùng container, cả hai báo cáo có **105 dòng gói**. Có **0 gói thêm, 0 gói bớt, 1 gói đổi phiên bản**. Dòng `zlib1g` trong phép kiểm kê đổi từ `1:1.2.13.dfsg-1` sang `1:1.2.13.dfsg-1+deb12u1`. Lệnh đọc riêng `dpkg-query -W zlib1g:amd64` xác nhận gói `amd64` ở phiên bản sau. Cả hai bản thu dùng cùng danh mục cảnh báo mô phỏng và có phạm vi kiểm kê gói Debian trên container lab. [Đối chiếu riêng với snapshot Debian Tracker](../../A88_DOI_CHIEU_DEBIAN_1201.md#đối-chiếu-kỳ-0412-trên-cùng-snapshot-tracker)

Tác vụ `ISO27001-A88-Inventory-20261205` tự chạy lúc **13:00:00 (UTC+7)** và trả mã thoát **0**. Phép đo lúc **13:00:03.120161 (UTC+7)** nằm trong cửa sổ, trên đúng container `08b11382ce92`. Tính lại SHA-256 từ JSON gốc cho kết quả `5f52e126d8e07b17650c15bfc0beb71c794bbca7fa1d8d07f80ae2059f18c453`, khớp tệp `.sha256` đi kèm. Log gốc ở `work/a88-daily-1201/task-20261205.log`, bản `task-20261205-readable.log` chỉ chuyển mã để đọc tiếng Việt.

Đối chiếu kỳ **04/12 → 05/12** trên cùng container và cùng danh mục cảnh báo mô phỏng `LAB-ADVISORY-001-NOT-A-CVE`. Cả hai bản có **105 dòng gói**, gồm **0 gói thêm, 0 gói bớt và 0 gói đổi phiên bản**. Dòng `zlib1g` ở hai bản đều là `1:1.2.13.dfsg-1+deb12u1`. Phép đọc riêng `dpkg-query -W zlib1g:amd64` sau kỳ thu xác nhận kiến trúc `amd64` và đúng phiên bản đó. Chuỗi thử 02–05/12 có **2/4 kỳ hợp lệ**, vào 04 và 05/12.

Bảng chuyển sang **Chờ thu** khi cửa sổ mở và chưa có báo cáo, đồng thời ghi chú nếu đã qua cửa sổ. Một báo cáo hợp lệ đo trong cửa sổ được ghi **Đúng kỳ**. Tệp trùng, sai tài sản hoặc sai hash được ghi **Bị loại**, kèm lý do. Chỉ dùng các lượt thực tế phù hợp để chứng minh tính định kỳ của kiểm kê gói lab. Tiêu chí quét lỗ hổng cần chính sách, báo cáo quét thực tế và nguồn cảnh báo phù hợp.

Báo cáo ngoài lịch ngày 01/12 lúc 12:25:37 có SHA-256 `843c73cd5407d5f44fd5be39ee48335a90b7790630a4c3b2f34042fe92ee70b4`, khớp tệp kiểm đi kèm. Bản kiểm kê ghi `zlib1g` phiên bản `1:1.2.13.dfsg-1` và danh mục mô phỏng `LAB-ADVISORY-001-NOT-A-CVE`. Chưa có phép đo đúng kỳ 02/12 để so phiên bản giữa hai bản thu.

Đã dùng báo cáo gốc 01/12 để chạy `status` và lệnh `collect` ngày 01/12 đã dừng ngoài cửa sổ trước khi thu. Các ca đúng kỳ, ngoài lịch, tệp trùng, SHA-256 sai, sai tài sản và sự cố Docker dùng fixture riêng. `python -m pytest -q tests/test_a88_daily_inventory.py tests/test_a88_repeat_inventory.py tests/test_os_patch_preflight.py` đạt **14/14**.

### Tiếp nhận hồ sơ vá OS ngày 01/12

Hyper-V vẫn từ chối liệt kê VM trong phiên đã kiểm tra. Quản lý lab cần cấp đường đọc và cung cấp **GUID/mã tài sản VM, OS/build, mã bản vá hoặc tên gói, phiếu duyệt và checkpoint phục hồi**. Hồ sơ thật chờ đủ đầu vào trước khi thu, áp dụng hoặc ghi kết luận mới.

Đã chạy CLI `os_patch_preflight` trên fixture `SYNTHETIC-VM`: ba tệp trước–áp dụng–sau có cùng VM và mã bản vá, thời gian đúng thứ tự, hash khớp. CLI xuất manifest và connector đọc **3/3 tệp mô phỏng, 0 lỗi**. [Định dạng hồ sơ](NOP_BANG_CHUNG_BAN_VA_A88.md). Kết quả cục bộ tại `work/a88-os-patch-intake-fixture-1201/preflight-result.json`. Kiểm thử `tests/test_os_patch_preflight.py` đạt **4/4**, gồm ca sai VM, sai trình tự, tệp bị đổi và thiếu phép đo độc lập. REWORK và biên nhận **1.0.0 → 1.1.0** đã lưu vẫn là mốc của hồ sơ xác minh.

## Phiếu đề nghị Toàn xác nhận ca vá hệ điều hành

**Chuẩn bị VM Debian riêng:** Toàn đã cho phép tạo VM thử nghiệm. Dịch vụ Hyper-V `vmms` đang chạy, nhưng `Get-VM` bị từ chối với tài khoản Windows hiện tại. Quản trị viên Windows có thể mở Hyper-V Manager bằng quyền quản trị để tạo VM hoặc cấp quyền qua nhóm cục bộ **Hyper-V Administrators**, sau đó đăng xuất và đăng nhập lại để cập nhật quyền. Tên và mã tài sản đề xuất là `A88-DEBIAN-VM-01`. Lưu GUID do Hyper-V cấp, mã tài sản, nguồn ISO Debian chính thức đã đối chiếu checksum có chữ ký và tên checkpoint trước vá. Dùng VM riêng trong mạng lab được phép.

Sau khi VM khởi động, ghi phiên bản Debian và gói đang cài, đối chiếu ứng viên từ kho bảo mật chính thức bằng `apt-cache policy <gói>` sau khi làm mới chỉ mục. Bàn giao mã VM, tên gói, phiên bản trước và phiên bản đích cùng căn cứ từ Debian để Toàn duyệt. Quyền tạo VM áp dụng cho khâu chuẩn bị. Bước cài bản cập nhật chờ phê duyệt riêng cho đúng VM và gói.

### Cấu hình bàn giao cho quản trị viên Windows

- Hyper-V Manager chạy với quyền quản trị → **New → Virtual Machine**. Cấu hình đề xuất: tên và mã tài sản `A88-DEBIAN-VM-01`, thế hệ 2, 2 vCPU, RAM 2 GiB, đĩa VHDX mới dung lượng động 20 GiB. Dùng switch lab đã được quản trị viên phê duyệt, cho phép VM đọc kho Debian. Dùng mẫu Secure Boot **Microsoft UEFI Certificate Authority** cho Linux.
- Dùng Debian stable amd64 netinst [từ Debian](https://www.debian.org/download). Lưu tên ISO, nguồn tải, kết quả xác minh chữ ký tệp checksum và SHA-512 của ISO trước khi gắn ảnh. [Hướng dẫn xác minh](https://www.debian.org/CD/verify).
- Sau khi cài và khởi động thành công, tạo checkpoint `A88-before-os-patch` và ghi GUID của VM cùng ID checkpoint. Quản trị viên mở console của đúng VM hoặc cấp đường truy cập chỉ đọc đã được phê duyệt cho VM đó.
- Phiên hiện tại đã kiểm lại: `vmms` chạy, `Get-VM` vẫn bị từ chối ngay cả ngoài sandbox. Không tìm thấy VirtualBox, VMware, QEMU hoặc Multipass trong PATH và các vị trí cài đặt chuẩn đã rà. WSL chỉ có `docker-desktop`. Chưa tạo VM, chưa có checkpoint hay tệp kiểm kê trên VM.
- Dòng chờ duyệt sau phép đo: **VM GUID / mã tài sản · tên gói · phiên bản đích**. Chỉ điền sau khi đối chiếu phiên bản đang cài với kho bảo mật chính thức trên đúng VM.

**Rà lại môi trường ngày 29/11/2026:** WSL chỉ liệt kê `docker-desktop`, Hyper-V từ chối quyền liệt kê VM và cấu hình repo chỉ có đích Windows minh họa đang tắt. Chưa xác minh được VM Linux được cấp quyền, mã gói hay phiếu duyệt. Bộ kiểm tra hồ sơ vá đạt 4 test. Chưa có bản kiểm kê trên VM để nộp.

Nguồn `WEB-440b397e35f5d03faf2775e62147402a` là kiểm kê ngoài lịch lúc 19:38:38 trên container Debian 12, dùng danh mục cảnh báo mô phỏng. Lưu riêng với hồ sơ vá OS và [kết quả kỳ theo lịch ngày 06/12](#kỳ-riêng-ngày-06122026). Kết luận **Cải thiện một phần** của Tú tiếp tục được lưu trong lịch sử đầu việc **REWORK**.

| Nội dung | Cần cung cấp |
| --- | --- |
| Đích lab | Mã VM và mã tài sản, OS/build, người vận hành, cách truy cập đọc đã cấp quyền và phạm vi thử. Docker hiện có chỉ cung cấp phép đo cấp container. |
| Bản vá | Mã KB/gói, phiên bản đích, nguồn phát hành, cửa sổ thao tác và yêu cầu khởi động lại. |
| Phê duyệt | Mã phiếu, người duyệt, giờ duyệt, thời hạn, snapshot và phương án phục hồi đã kiểm tra. |

Sau khi được cấp quyền đọc, IT lưu bản kiểm kê trước gồm mã VM, OS/build, gói và phiên bản đang cài, thời điểm có múi giờ. Khi được duyệt thao tác, IT dùng công cụ cập nhật được hỗ trợ và giữ biên nhận có mã phiếu, đích, gói, giờ và kết quả. Một lần đọc riêng trên cùng VM ghi phiên bản sau, trạng thái khởi động lại và tình trạng vận hành. Lưu ba nguồn gốc và SHA-256, rồi chạy `python -m evidence_collectors.os_patch_preflight <manifest.json>` theo [định dạng hồ sơ](NOP_BANG_CHUNG_BAN_VA_A88.md).

## Gửi lại

Giữ đầu việc ở **REWORK**. Sau khi có lịch sử quét phù hợp và đủ bộ trước–thực thi–sau trên VM, Toàn mở phát hiện và nộp riêng từng hồ sơ vào A.8.8. Ghi mã nguồn trong đầu việc bổ sung đúng tiêu chí liên kết về phát hiện, vì đầu việc cập nhật ứng dụng ràng buộc với biên nhận riêng. Khi đủ căn cứ, Toàn bấm **Gửi xác minh**, Tú mở **Mở tiêu chí và bằng chứng để thẩm định** rồi ghi kết luận. Xuất lại PDF/Excel sau lần xác minh mới.

## Kiểm chứng kỹ thuật

- Bản chạy thử: [JSON gốc](../../../work/a88-repeat-2911/a88-inventory-smoke-20261129T122152503984Z.json) và [SHA-256](../../../work/a88-repeat-2911/a88-inventory-smoke-20261129T122152503984Z.sha256). Đã tính lại hash và đối chiếu khớp.
- API của đúng đợt trả về ba nguồn A.8.8: kiểm kê Debian 12, nguồn phiên bản ban đầu và biên nhận cập nhật ứng dụng. Lịch sử đầu việc vẫn có kết luận `partial`.
- `python -m pytest -q tests/test_a8_live.py tests/test_a8_live_extended.py tests/test_os_patch_preflight.py`: 48 đạt.

## Xác nhận lịch và cấp quyền cho kỳ tiếp theo

Lượt cách mốc đầu khoảng 5 phút vẫn là kiểm thử chạy lại. Chỉ ghi minh chứng của kỳ sau khi có báo cáo thực tế theo lịch và đã đối chiếu thời điểm, tài sản, phạm vi cùng SHA-256. Dùng cùng thư mục đầu ra để phát hiện lượt trùng theo mã tài sản và thời điểm đo. Hồ sơ vá OS vẫn chờ xác nhận VM, mã bản vá và phê duyệt. Đầu việc giữ **REWORK** và kết luận của Tú vẫn là **Cải thiện một phần**.

### Phiếu điền cho Toàn hoặc quản lý lab

- Mã VM / mã tài sản / cách đối chiếu định danh lúc đăng nhập: …
- OS / build / công cụ quản lý gói: …
- Người vận hành và căn cứ cấp quyền đọc / phạm vi / thời hạn: …
- Mã bản vá hoặc gói / phiên bản đích / nguồn phát hành: …
- Mã phiếu duyệt / người duyệt / cửa sổ thao tác / yêu cầu khởi động lại: …
- Snapshot / phương án phục hồi đã thử / tiêu chí kiểm tra dịch vụ sau vá: …

Cấu hình `configs/lab.example.yaml` đang tắt và chỉ khai báo máy Windows ví dụ. Khi được xác nhận VM **Debian** và cấp quyền đọc, có thể dùng mẫu dưới đây trên console của chính VM. Đối chiếu mã tài sản và hostname với phiếu trước khi chạy. Thay các đối số bằng dữ liệu đã xác nhận, giữ nguyên gói và đích khi đổi `before` thành `after`. Lưu mỗi lượt vào thư mục hồ sơ lab của VM. Nếu VM dùng hệ điều hành khác, dùng công cụ kiểm kê phù hợp với hệ điều hành đã xác nhận.

```sh
# Arguments: asset ID, expected hostname, package, phase
sh -s -- '<asset-id>' '<expected-hostname>' '<package>' before <<'SH'
set -eu
[ "$(hostname)" = "$2" ] || { printf '%s\n' 'Wrong VM' >&2; exit 1; }
case "$4" in before|after) ;; *) exit 1;; esac
stamp=$(date -u +%Y%m%dT%H%M%S%NZ)
out="a88-${4}-${stamp}.txt"
set -C
{
  printf 'asset=%s\npackage=%s\n' "$1" "$3"
  date -u +%FT%TZ
  hostname
  cat /etc/os-release
  uname -r
  cat /proc/sys/kernel/random/boot_id
  dpkg-query --version
  if dpkg-query -W -- "$3"; then
    printf '%s\n' 'package_query=reported'
  else
    printf '%s\n' 'package_query=unavailable_or_absent'
  fi
} > "$out"
sha256sum "$out" > "$out.sha256"
SH
```

Đối chiếu phiên bản với mã bản vá đã duyệt, rồi ghi tình trạng khởi động lại và kiểm tra dịch vụ riêng. Mẫu lệnh chưa chạy trên VM vì chưa có đích được cấp quyền. Biên nhận thực thi vẫn phải do quy trình cập nhật được duyệt cung cấp.
