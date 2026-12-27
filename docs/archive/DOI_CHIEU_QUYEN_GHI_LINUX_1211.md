# Đối chứng kỹ thuật quyền ghi Linux · 11/12/2026

[Mở hai ca và tải bằng chứng gốc trên Edge](../a8-results/linux-write-comparison-1211.html) · [Báo cáo thực nghiệm](../defense/experiment-results.html).

## Phép kiểm và điều kiện khớp

Repo đã có đối chiếu `dpkg --status` với `dpkg-query` cho phép kiểm gói, nhưng chưa có đối chứng quyền ghi này. Chọn đúng **A.8.19 / `installation_restricted`**, theo `live_catalog` và `collect_live` hiện có: tài khoản `labworker` không có quyền ghi vào thư mục cài đặt đã chỉ định. Không đánh giá tiêu chí danh mục phần mềm hoặc toàn control.

Khóa `frozen-protocol.json` **trước khi chạy**: cùng container, cùng UID/GID và nhóm, cùng thư mục, stat không đổi trước–sau; Agent và tham chiếu cùng kết luận theo một thuộc tính. Agent dùng `/live_probe.sh` → `su labworker` → shell `test -w`; công cụ độc lập **GNU Findutils 4.9.0**, `find <đúng thư mục> -maxdepth 0 -writable -print`, chạy dưới `labworker`. Mã ánh xạ **`GNU_FIND_WRITABLE_MAXDEPTH0` do nhóm đặt**, không phải mã test Lynis/OpenSCAP.

Theo [manual Debian Bookworm](https://dyn.manpages.debian.org/bookworm/findutils/find.1.en.html), `-writable` kiểm quyền của tài khoản thực hiện, có xét quyền truy cập thay vì chỉ đối chiếu mode. Không ghi thử tệp. Với mã thoát 0 và stderr trống: có đúng đường dẫn trong stdout → có quyền ghi → Không đạt; stdout trống → không ghi được → Đạt. Lỗi, output không hợp lệ hoặc stat thay đổi → không đưa vào mẫu số so được. Hai chương trình vẫn phụ thuộc cùng filesystem/kernel; đây là đối chiếu cách đọc và diễn giải, không phải hai hệ thống audit độc lập hoàn toàn.

## Môi trường và phiên bản

- Container được phép: `08b11382ce927bf278f4483458986278480291bb6c7f83938b41771c2f11ec03`, Debian Bookworm, image `sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db`, network `none`. Hai trạng thái thư mục đã tồn tại; không đổi mode, không cài gói hoặc tạo dữ liệu trong container.
- `labworker` UID/GID 1000; `id` của probe qua `su` khớp `docker exec --user labworker`. Shell dash `0.5.12-2`; Find `4.9.0`.
- Qwen `qwen2.5:7b`, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, temperature 0, context 16384. Hai phản hồi `/api/chat` HTTP 200 và nguyên request/response được lưu trong `P01/P02-ollama.json`.
- SHA nền chạy `89d38168d1bc202fc172436ad840a8b9fbb345b8`; runner mới là diff chưa commit tại thời điểm đo. `environment.json.implementation_sha256` niêm phong runner, graph và probe; trang lưu đúng byte `measurement-runner.py` đã thực thi, trước khi thêm phần xuất HTML. Mã graph/probe không sửa. Không gọi kết quả này là đã chạy trên commit bàn giao được tạo sau đó.

Đường đi **LangGraph chính** `PLAN → COLLECT → EVALUATE → VERIFY → REPORT`, dùng hook collector/rubric lab vốn có, giới hạn một tiêu chí. Qwen thực sự phân loại từ return code/stat và viện dẫn nguồn; VERIFY kiểm mã viện dẫn rồi giữ kết luận. Không phải lượt React/ReAct tự chọn công cụ mới. Đáp án ca và kết quả Find không được đưa vào prompt.

## Kết quả thực chạy

| Ca / mã lượt | Giờ Agent (Việt Nam) | Quan sát trên đích | Qwen → sau VERIFY | GNU Find | Khớp |
| --- | --- | --- | --- | --- | --- |
| P01 · `fe7d5bba-7c06-4417-88eb-198f95f67fe7` | 20:27:29–20:27:36 ngày 11/12 | `/lab/live/conforming/install`, `0755 root:root`; `test -w` rc 1 | Đạt → Đạt | stdout trống, rc 0, không có stderr: không ghi được | Có |
| P02 · `c17e55a5-f0da-4c95-986e-0703da18357d` | 20:27:37–20:27:40 ngày 11/12 | `/lab/live/nonconforming/install`, `0777 root:root`; `test -w` rc 0 | Không đạt → Không đạt | stdout trả đúng thư mục, rc 0, không có stderr: ghi được | Có |

**Khớp 2/2 trường hợp so được của một tiêu chí lab**, 0 trường hợp bị loại. Mode/owner/device/inode/mtime/ctime không đổi qua mỗi cặp phép đọc. Agent mất 7,594 và 3,031 giây cho graph; Find mất khoảng 0,093 và 0,094 giây cho lệnh qua Docker. Hai phạm vi đo thời gian khác nhau, không dùng để tuyên bố mô hình chậm/nhanh hơn công cụ cùng chức năng.

Trang có từng nguồn `PERM-bc825d768b3edc1b773d4018` và `PERM-5a06e4b1fdb75a08e27fd4e2`, hash tệp nguồn, graph trace, nguyên đề xuất Qwen, kết quả Find và stat trước–sau. Hash biên nhận JSON là hash của tài liệu, không phải hash nội dung thư mục. SHA của payload nhúng tính trên đúng byte gốc để mở lại từ checkout khác không bị đổi theo CRLF.

## Giới hạn nghiệm thu

Đáp ứng phần góp ý cần phép đối chiếu **cùng tài sản, cùng trạng thái, cùng thuộc tính**. Chưa phải phép chứng minh việc cài đặt được tổ chức cho phép: quyền ghi chỉ được đọc trên hai thư mục, không chạy cài gói. Lynis và `oscap` vẫn không có trên container; không tuyên bố đã chạy hai công cụ đó. Các tiêu chí A.8.8 lịch sử quét và vá OS trên VM không tương đương với phép đo quyền ghi, nên không đưa vào mẫu số này.

Đây là minh chứng kỹ thuật bổ sung AC13; điều kiện kiểm định nhóm và nhãn chuyên gia giữ riêng: **A.8.8 0/2**, AC06 0/27, tỷ lệ đồng ý chuyên gia trống. **Checklist vẫn 11/15 PASS**; không đóng REWORK, không thay xác minh zlib1g hoặc SoA đợt chính. Không diễn tập/bấm giờ.

## Chạy lại từ gốc repo

Cần môi trường README, đúng container đang chạy/network none và Ollama có model trên. Runner chỉ đọc tài sản đã khóa; sai ID/image/actor thì dừng. Dùng thư mục mới để giữ bằng chứng cũ:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.compare_linux_write_access "work/linux-write-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

Chỉ mở lại bằng chứng đã lưu, không cần Docker/Ollama:

```powershell
Start-Process msedge.exe (Resolve-Path 'docs/a8-results/linux-write-comparison-1211.html').Path
.\.venv\Scripts\python.exe -m pytest -q tests/test_linux_write_access_comparison.py
```

Lời trình bày: “Trên cùng container và cùng tài khoản, Agent đọc quyền ghi rồi kết luận; GNU Find xác nhận độc lập hai trạng thái không ghi được và ghi được, khớp 2/2 phép thử. Kết quả chỉ có giá trị cho quyền trên thư mục đã đo, chưa thay nhãn chuyên gia hoặc chứng minh vá OS trên VM.”
