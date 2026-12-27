# Đối chiếu Lynis với AI Agent trên `iso-a8-lab` — 27/12/2026

**Trạng thái: ĐÃ CHẠY THẬT.** Lynis 3.1.7 quét trực tiếp container `iso-a8-lab`. Bằng chứng gốc nằm ở [lynis-report.dat](a8-validation-artifacts/lynis/lynis-report.dat), [lynis.log](a8-validation-artifacts/lynis/lynis.log) và [lynis-sha256.txt](a8-validation-artifacts/lynis/lynis-sha256.txt). Không có tệp nào được chỉnh tay.

## Lệnh tái lập và tài sản

```powershell
docker compose -f docker-compose.a8.yml up -d
docker cp <lynis-3.1.7.tar.gz> iso-a8-lab:/tmp/lynis-3.1.7.tar.gz
docker exec iso-a8-lab sh -c "cd /tmp && tar xzf lynis-3.1.7.tar.gz && chown -R 0:0 lynis-3.1.7"
docker exec iso-a8-lab sh -c "cd /tmp/lynis-3.1.7 && ./lynis audit system --quick --no-colors --logfile /tmp/lynis.log --report-file /tmp/lynis-report.dat"
```

| Mục | Giá trị |
| --- | --- |
| Container | `iso-a8-lab`, ID `17ee1ca0de92c664db68d9376a7de6850dc2c9a8aea3ed0b6c28f74f982290cc`, `network_mode: none` |
| Image | `iso-a8-live-lab:v2`, digest `sha256:dbbcc11904846d73b4da0faa50ca47785431feb823994a1ca2d6dd84f37dcb60` |
| Lynis | 3.1.7, tarball SHA-256 `48d829d0…04b95c5` tải trên host rồi `docker cp`; chưa có checksum độc lập từ nhà phát hành |
| Thời điểm | 2026-12-27 08:05:46–08:07:00 UTC; mã thoát 0 |
| `lynis-report.dat` | SHA-256 `8113fe8b8e0a9211e129a0ae37751dcb9363de8fefb5fb647aea05da0a2d4a93` |
| `lynis.log` | SHA-256 `20a39e5df86f1d2b8426e83faef9af1a5fd522f3e2f44f87d47856ebf34c4460` |
| Kết quả chung | Hardening index 62, 229 phép kiểm, 34 gợi ý, 1 cảnh báo |
| Lab không đổi | Băm toàn bộ tệp ở `/etc`, `/usr/local`, `/opt` và `dpkg-query -W` giống nhau trước/sau quét; tệp Lynis chỉ ở `/tmp` và đã xóa |

## Cách đo phía Agent

Phía Agent dùng **chính các collector cố định của repo** chạy chỉ đọc trên cùng container: `evidence_collectors.a8_live.collect_live` cho A.8.15 và A.8.19, và hai lệnh trong `evidence_collectors/a88_live_reads.py` (`dpkg-query` cho `base-files`/`dpkg`, `cat /etc/os-release`). Đây là dữ kiện và luật tất định, **không chạy Qwen** trong lượt này. Các profile `conforming`/`nonconforming` là fixture tổng hợp có sẵn trong lab, không phải trạng thái thật của hệ điều hành. Lượt kết luận A.8.8 đã nghiệm thu trước đó (`a8cb2edc…`) thuộc container Debian khác (`08b11382…`) nên không được trộn vào bảng này.

## Bảng đối chiếu 8 phép kiểm trên cùng tài sản

| # | Phép kiểm | Lynis (báo cáo thật) | AI Agent (collector chỉ đọc) | Nhận xét |
| --- | --- | --- | --- | --- |
| 1 | Hệ điều hành, cấu hình OS (A.8.8) | `Debian 12`; kernel `6.18.54.1-microsoft-standard-WSL2`; `vm=1`; **`container=0`** | `/etc/os-release`: Debian GNU/Linux 12 (bookworm) | **Trùng** về bản Debian. Lynis rộng hơn (kernel, loại ảo hóa) nhưng nhận sai môi trường là không phải container. |
| 2 | Kiểm kê gói (A.8.8, A.8.19) | `installed_packages=105`, `package_manager=dpkg` | `dpkg-query -W` cho 105 dòng; `base-files 12.4+deb12u15`, `dpkg 1.21.23` | **Trùng** nguồn dữ kiện (cùng CSDL dpkg). |
| 3 | Gói được phê duyệt (A.8.19) | Không có phép so với danh mục phê duyệt | `installed.tsv` so `approved.tsv`: `installed_software_approved` = true (profile conforming), false (nonconforming) | **Agent làm khác**: gắn hồ sơ phê duyệt của tổ chức; Lynis không biết danh mục này. |
| 4 | Hạn chế quyền cài đặt (A.8.19) | Không có phép kiểm tương đương; chỉ liệt kê 9 tệp SUID và 3 SGID | Tài khoản `labworker` không ghi được thư mục cài: `installation_restricted` = true (mode `755`), false (mode `777`, nonconforming) | Mục tiêu khác nhau; không so điểm số trực tiếp. |
| 5 | Cập nhật vá (A.8.8) | `PKGS-7394` thiếu `apt-show-versions`; `PKGS-7420` chưa tự động áp bản nâng cấp; `PKGS-7410` không thấy gói kernel; không quét gói có lỗ hổng | Chỉ đọc phiên bản `base-files`, `dpkg`; không có hồ sơ phê duyệt vá cho container này nên không kết luận đạt | **Trùng ở kết luận thận trọng**: cả hai không chứng minh được vá đủ. Agent đòi thêm mã tài sản, phê duyệt, biên nhận và đo lại; Lynis chỉ gợi ý công cụ. |
| 6 | Ghi nhật ký (A.8.15) | `LOGG-2130` chưa có syslog daemon; `LOGG-2138` klogd không chạy; `ACCT-9628` auditd không chạy; có cấu hình `logrotate` | `application.log` kèm SHA-256 và mode không cho nhóm/khác ghi: `audit_logs_enabled`/`logs_integrity_protected` = true/true (conforming), false/false (nonconforming) | **Phạm vi khác**: Lynis xét dịch vụ log của hệ điều hành; Agent xét một log ứng dụng và niêm phong toàn vẹn. Kết quả không mâu thuẫn. |
| 7 | Xác thực và mật khẩu (cấu hình OS) | `AUTH-9262` thiếu module kiểm độ mạnh mật khẩu; `AUTH-9286` tuổi mật khẩu chưa đặt (`-1`); `AUTH-9328` umask 022; 2 tài khoản bị khóa; `ssh_daemon_running=0` | Không nằm trong ba collector đã chạy (A.8.5 có probe riêng nhưng chưa chạy) | **Chỉ Lynis** trong lượt này. Phần mạnh nhất của Lynis: kiểm tra hardening hệ điều hành. |
| 8 | Toàn vẹn tệp và truy vết (A.8.15, SoA) | `FINT-4350` chưa có công cụ toàn vẹn tệp; `PKGS-7370` chưa có `debsums` | Hash SHA-256 gắn từng nguồn, VERIFY loại viện dẫn ngoài tập nguồn, kết luận truy ngược về hồ sơ/SoA | **Agent làm khác**: xâu chuỗi nguồn → kết luận → SoA. Lynis cho danh sách rà soát, không lưu quyết định áp dụng. |

## Điều rút ra

- **Trùng khớp:** nhận diện Debian 12 và kiểm kê 105 gói trùng tuyệt đối vì cùng đọc CSDL `dpkg`; cả hai đều không kết luận đạt về vá khi thiếu bằng chứng vá.
- **Lynis rộng hơn:** nhiều cấu hình hardening mà Agent chưa kiểm (mật khẩu, umask, giao thức mạng lạ, auditd, đồng bộ giờ, công cụ toàn vẹn).
- **Agent làm khác:** đối chiếu với danh mục phê duyệt của tổ chức, niêm phong băm của log, vòng VERIFY, và truy vết về SoA.
- Hai công cụ bổ sung cho nhau; không công cụ nào thay thế công cụ kia.

## Giới hạn

- Một tài sản, một lần quét; không phải kiểm toán hay chứng nhận ISO.
- Container dùng chung kernel WSL2 nên Lynis nhận `container=0` và thiếu `ps`, `ss`, `ip` (xem các `exception_event` trong report); điểm 62 chỉ mô tả image lab này, không có giá trị so sánh với máy chủ thật.
- Lynis 3.1.7 báo cũ hơn 6 tháng; tarball chưa có checksum độc lập từ nhà phát hành.
- Phía Agent là collector tất định trên fixture có chủ đích, không dùng Qwen và không phải độ chính xác mô hình.
