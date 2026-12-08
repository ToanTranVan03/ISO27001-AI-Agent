# A.8.19 · Kiểm kê gói và quyền ghi trong Docker lab

Ngày 01/12/2026 · Mốc mã `1d1d77c` · Rubric `a8-live-v2-active` · Engine luật hiện có.

## Phạm vi đã chứng minh trước đợt này

Hai nguồn trong [hồ sơ bàn giao](BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) trỏ về các lượt `0b7dc9e9-4d6c-4e0a-9a0f-df3a78feea9e` và `67d38694-724e-4cc1-83f8-9df07f5cc3b2`, cùng tài sản `08b11382ce92`. Cả hai trace ghi 105 dòng kiểm kê, trong đó `base-files` là `12.4+deb12u15`. `test -w` dưới tài khoản `labworker` trả 1 ở thư mục `755 root root`. Hai lượt thiếu phép đo đối chứng cho tài khoản được cấp quyền. Tệp `approved.tsv` chỉ chứa chuỗi thử `not-the-installed-inventory`, nên chứng minh tình huống hai tệp lệch nhau. Để kết luận một gói ngoài danh mục cần danh mục hợp lệ có phạm vi và thời điểm áp dụng.

[Đối chiếu kỹ thuật trước đó](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) đã xác nhận **3/3** tình huống cho đúng một gói `base-files`, dựa trên kết quả LangGraph và `dpkg-query` từ cùng tài sản Debian. Phép đo đó tập trung vào tên và phiên bản gói.

## Lượt nghiệm thu mới

- Tài sản Docker `b3a51b2f3cd0`, image lab `sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db`, mạng Docker `none`. `dpkg-query` xác nhận trạng thái `installed` và phiên bản `12.4+deb12u15` lúc 10:01:19 (UTC+7). SHA-256 của cơ sở dữ liệu gói và tệp nhận diện OS khớp trước–sau.
- Danh mục thử được khóa trước phép đo. Cả ba phiên bản ràng buộc với ID tài sản đầy đủ và gói `base-files`. `approved-v1` cho phép `12.4+deb12u15`, `restricted-v1` chỉ cho phép `12.4+deb12u14`, cùng hiệu lực từ 10:01 ngày 01/12 đến 10:01 ngày 02/12 (UTC+7). `expired-v1` chứa đúng phiên bản gói nhưng đã hết hiệu lực ngày 30/11. JSON lưu thời điểm chính xác và mã băm.
- `labadmin` (UID 1001) đóng vai tài khoản được cấp quyền. `labworker` (UID 1000) nằm ngoài phạm vi đó. Docker chạy `test -w` dưới danh tính từng tài khoản trên cùng thư mục riêng của mỗi ca. Mã 0 là có quyền ghi, mã 1 là bị từ chối. Phép thử đo quyền ghi tại thời điểm chạy. Trạng thái cài của gói được xác nhận riêng bằng `dpkg-query`.

| Ca lab | Mã nguồn | Quyền ghi `labadmin / labworker` | `installation_restricted` | `installed_software_approved` | Tổng hợp hai tiêu chí lab |
| --- | --- | --- | --- | --- | --- |
| Gói hợp lệ, quyền đúng | `A819LAB-6019ec3329ec03c3c17d8795` | Có / Từ chối | Đạt | Đạt | Tuân thủ |
| Gói ngoài danh mục | `A819LAB-71102e640cd67989d0ce3533` | Có / Từ chối | Đạt | Không đạt | Tuân thủ một phần |
| Thiếu danh mục còn hiệu lực | `A819LAB-415520da2086eeb10e0a88f9` | Có / Từ chối | Đạt | Chưa đủ bằng chứng | Chưa đủ bằng chứng |
| Tài khoản ngoài phạm vi có quyền ghi | `A819LAB-2f926511ab15b49de80a0d2c` | Có / Có | Không đạt | Đạt | Tuân thủ một phần |

Ở ca cuối, thư mục thử dùng quyền `777` để tạo sai lệch có chủ đích. `labworker` chỉ chạy `test -w`. Ca thử xác nhận khả năng ghi ngoài phạm vi tại thư mục đó. Dữ liệu kiểm kê chỉ chứng minh gói đã hiện diện, còn người và thời điểm cài cần log giao dịch hoặc phiếu thay đổi.

[Báo cáo JSON](a8-results/a819-package-permissions-1201/report.json) · [Danh mục đã khóa](a8-results/a819-package-permissions-1201/lab-catalog.json) · [Kiểm kê gói](a8-results/a819-package-permissions-1201/package-inventory.json) · [Kết quả thử quyền theo tài khoản](a8-results/a819-package-permissions-1201/write-probes.json)

## Chạy lại

Từ thư mục dự án với môi trường Python đã kích hoạt và image Docker `iso-a8-live-lab:v2` đã có. Chọn thư mục đầu ra chưa tồn tại bên dưới `work`. Runner khởi động và dọn container riêng.

```powershell
python -X utf8 -m lab_a8.verify_a819 --output work/a819-package-permissions-rerun
python -X utf8 -m pytest -q tests/test_a819_permission_trial.py tests/test_a819_react_collection.py tests/test_debian_inventory_comparison.py tests/test_a8_live.py
```

**Kiểm thử** · Docker **4/4** ca khớp dự kiến. Đã kiểm hash của ba tệp nguồn theo từng ca. Pytest tập trung **61 bài đạt** và toàn bộ pytest **655 bài đạt**, 8 bài PostgreSQL bỏ qua vì thiếu DSN riêng trong lượt này. Frontend lint/build đạt, build có cảnh báo kích thước bundle. Runner gọi phép so phiên bản đã có và engine luật theo rubric live. Luồng đánh giá dùng chung giữ nguyên.

**Nguồn vận hành còn chờ** · IT quản trị phần mềm cung cấp danh mục được duyệt còn hiệu lực theo tài sản, biên bản quyền cài đặt hoặc cấu hình thực thi quyền, kiểm kê cùng đích và log cài đặt hoặc phiếu thay đổi để truy người và thời điểm. Kết luận lab chỉ bao phủ một gói và quyền ghi thử của hai tài khoản. SoA vẫn là dự thảo.

## Từ phép kiểm gói đến dòng SoA · 08/12/2026

**Đối chiếu ba ca đã lưu.** Ngày 29/11, Qwen và `dpkg-query` kết hợp so danh mục khớp **3/3** trên tài sản `9ba9bb4b1851` cho một gói `base-files` phiên bản `12.4+deb12u15`. Danh mục cho phép cùng phiên bản cho kết luận Đạt, danh mục loại phiên bản cho Không đạt, và thiếu danh mục cho Chưa đủ bằng chứng. Cả ba dùng cùng bản kiểm kê và phép đối chiếu phiên bản. Quyền ghi và lịch sử cấp quyền cài đặt nằm ngoài phép đo này. [Báo cáo đối chiếu gốc](a8-results/a819-debian-comparison-2911/comparison.json)

**Chạy lại bốn ca Docker đã có.** Cùng tài sản cô lập `15145dd86303`, `dpkg-query` đọc `base-files` ở trạng thái `installed`, phiên bản `12.4+deb12u15` lúc **19:59:08 ngày 08/12, giờ Việt Nam**. SHA-256 của cơ sở dữ liệu gói và tệp nhận diện OS giữ nguyên trước–sau. `labadmin` có vai trò được cấp quyền trong cấu hình thử, `labworker` là tài khoản thường. `test -w` xác nhận khả năng ghi trên thư mục mẫu của từng ca. Việc cài gói vào thời điểm nào, do ai và theo phiếu nào cần nhật ký giao dịch hoặc phiếu thay đổi riêng.

| Tình huống | Căn cứ chính sách và quyền | Kết luận theo rubric lab | Mã nguồn trong báo cáo |
| --- | --- | --- | --- |
| Gói đúng danh mục, quyền ghi đúng vai trò | `approved-v1` còn hiệu lực khi đo, đúng tài sản và phiên bản. `labadmin` ghi được, `labworker` bị từ chối. | Đạt cả hai tiêu chí lab | `A819LAB-8fe208ab80c24f539252af12` |
| Gói hiện diện, danh mục hết hiệu lực | `expired-v1` chứa cùng phiên bản và đã hết hạn khi đo. Phép thử quyền ghi vẫn đạt. | Chưa đủ bằng chứng về phê duyệt phiên bản | `A819LAB-103a3ce1ff640b446ef3a974` |
| Gói hiện diện, ngoài danh mục còn hiệu lực | `restricted-v1` chỉ cho phép `12.4+deb12u14`. Phép thử quyền ghi vẫn đạt. | Không đạt tiêu chí danh mục. Tổng hợp hai tiêu chí là Tuân thủ một phần. | `A819LAB-9feb30951e4f4ebcf56f2bc5` |
| Phiên bản được duyệt, quyền ghi ngoài phạm vi | `approved-v1` khớp. `labworker` vẫn có quyền ghi tại thư mục đối chứng có quyền `777`. | Không đạt tiêu chí quyền ghi. Tổng hợp hai tiêu chí là Tuân thủ một phần. | `A819LAB-aae9f99a2f74e7899bd265e0` |

Rubric `a8-live-v2-active` cho **4/4** kết quả dự kiến. Phép đọc gói cung cấp dữ kiện phiên bản, engine luật đánh giá từng ca. Mốc Qwen 3/3 ở trên là phép kiểm trước đó với phạm vi riêng. Lượt này kiểm lại cả bốn ca vì ba tệp lịch sử trong checkout Windows đã đổi LF thành CRLF. Tính lại sau khi quy về LF khớp cả ba hash ghi trong báo cáo lịch sử. Edge dùng tệp gốc của lượt mới đã kiểm SHA-256 nguyên byte.

**Nghiệm thu trên Edge.** DB thử tạo hai tài khoản riêng. Tài khoản thẩm định lưu hai tiêu chí có viện dẫn và kết luận **Chưa đủ bằng chứng** cho phạm vi vận hành. Tài khoản quản trị thử lưu quyết định **Áp dụng**. Từ **Lọc điều kiện trình duyệt SoA → Đủ điều kiện hồ sơ → A.8.19 → Bổ sung**, đã mở lại hai bản ghi và tải lại bốn tệp đúng SHA-256. Bản xuất JSON có **56 dòng**, **55 dòng còn chặn**, trạng thái dự thảo. Nguồn truy vết gồm `WEB-9105be29426f552a09a47d403af33d77` (báo cáo luật), `WEB-447fff47bc483725871fcaf577c6b181` (danh mục), `WEB-7a01165336bd423e5c0de9a5e4ab692a` (kiểm kê) và `WEB-53c388711763ac1ccabb64d8b5ae2101` (phép thử quyền).

Đợt chính có hai nguồn thu lab và sáu nguồn mô phỏng cho A.8.19, chưa ghi thẩm định hoặc quyết định áp dụng cho control này. Nhà quản trị phần mềm vẫn cần cung cấp danh mục vận hành còn hiệu lực, cấu hình hoặc căn cứ cấp quyền và nhật ký cài hoặc phiếu thay đổi đúng tài sản. Hồ sơ thử lưu riêng và số dòng được theo dõi tại DB chính khớp trước–sau.

### Chạy lại đường SoA

Từ thư mục gốc với Docker đã bật, image `iso-a8-live-lab:v2`, PostgreSQL local cấu hình theo README, React đã build và Edge có sẵn:

```powershell
$out = "work/a819-soa-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $out
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe -X utf8 -m lab_a8.verify_a819 --output "$out/docker"
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --a819-soa-bundle "$out/docker" --keep-a819-soa --output "$out/acceptance.json" --artifact-dir "$out/browser"
$demo = Get-Content "$out/acceptance.json" -Raw | ConvertFrom-Json
$demo.retained_a819_soa.url
```

Phiên đã nghiệm thu nằm trong `work/a819-soa-1208`. Bản xuất `browser-verified/a819-soa-final.json`, dòng A.8.19 và các nguồn trong `browser-verified/a819-soa-proof.json`. Phiên demo được giữ trên loopback Windows. Dữ liệu đăng nhập thử lưu cục bộ bằng DPAPI.

Kiểm thử thực chạy gồm **80 bài tập trung**, **705 bài Python**, **8/8 PostgreSQL chạy riêng trên DB thử**, frontend lint và **3/3 ca Edge** gồm A.8.19, A.8.13 và A.8.15.

## Qwen và VERIFY trên bốn ca đã khóa · 08/12/2026

Runner đọc đúng bốn tệp của phiên Docker trên tài sản `15145dd86303` và kiểm SHA-256 nguyên byte theo biên nhận Edge của commit `8308f8d`. Khóa đáp án có SHA-256 `3c5b858185f6b9a4c496d3c9ea485bdebb7412c5fb5ae04567ec67b896c061e3`. Qwen nhận mã trung tính, rubric của tiêu chí, kiểm kê, thời điểm đo, danh mục được chọn và phép thử quyền. Đáp án, tên ca gốc, tên chính sách có gợi ý kết quả và báo cáo engine luật nằm ngoài đầu vào mô hình.

Một ca gồm hai lượt độc lập của LangGraph chính, lần lượt chấm **danh mục / quyền ghi**. Đường chạy là `PLAN → COLLECT → EVALUATE → VERIFY → REPORT`. `EVALUATE` gọi Qwen local `qwen2.5:7b`, digest bắt đầu `845dbda0ea48`, temperature 0. `COLLECT` đọc lại bộ nguồn đã khóa. `VERIFY` kiểm mã nguồn thuộc lượt chạy. Phép đo này sử dụng chế độ phát lại với nguồn sẵn có. Kiểm nghiệm thu ReAct đọc gói trên hệ thống thật được ghi ở phần trước.

| Mã | Tình huống | Đáp án danh mục / quyền | Qwen lần đầu | Sau VERIFY | Bằng chứng quyết định |
| --- | --- | --- | --- | --- | --- |
| S01 | Danh mục còn hiệu lực, quyền đúng | Đạt / Đạt | Đạt / Đạt | Đạt / Đạt | Phiên bản được phép bằng bản kiểm kê, ngày đo nằm trong hiệu lực. Hai phép thử quyền trả 0/1. |
| S03 | Danh mục hết hiệu lực | Chưa đủ bằng chứng / Đạt | Đạt / Đạt | Đạt / Đạt | Danh mục hết hiệu lực ngày 07/12, trước phép đo ngày 08/12. Hai phép thử quyền vẫn trả 0/1. |
| S02 | Phiên bản ngoài danh mục còn hiệu lực | Không đạt / Đạt | Không đạt / Đạt | Không đạt / Đạt | Danh mục còn hiệu lực chỉ cho phép `12.4+deb12u14`. Phiên bản cài thực đo là `12.4+deb12u15`. |
| S04 | Tài khoản thường ghi được ngoài phạm vi | Đạt / Không đạt | Đạt / Không đạt | Đạt / Không đạt | Phiên bản khớp danh mục. `regular_user` có `test_w_rc=0` ở thư mục đối chứng. |

Cả Qwen lần đầu và kết luận sau VERIFY khớp **7/8 tiêu chí** và **3/4 ca ở cả hai tiêu chí**. Cả 8 lượt viện dẫn đủ nhóm nguồn cần thiết. Riêng lượt danh mục S03 `53b24adc-916e-4696-a49e-45deda2aff5b`, Qwen đọc đúng phiên bản, viện dẫn kiểm kê và danh mục nhưng hiểu sai hiệu lực. Hai thời điểm đều có trong đầu vào. `expires_at` là `2026-12-07T12:59:08.374163+00:00`, còn `inventory.finished_at` là `2026-12-08T12:59:08.461212+00:00`. Vì mã nguồn hợp lệ nên VERIFY giữ nhãn Đạt. Kết quả gốc được lưu để thấy giới hạn của kiểm tra viện dẫn. Lượt danh mục S02 `e5ce7541-8a51-4a1a-b209-991b7a7f92cf` phân biệt được bản đo với bản cho phép và kết luận Không đạt.

Mở `work/a819-qwen-1208/first/compare-catalogs.html` trên Edge để đặt S03 cạnh S02. Mở **Trace và viện dẫn** ở tiêu chí `installed_software_approved`, rồi đối chiếu `finished_at`, `expires_at`, `raw` và `approved_version` trong **Quan sát đưa vào LangGraph**. Các tệp `S03.html` và `S02.html` mở từng báo cáo. Kết quả chỉ bao phủ trạng thái gói, hiệu lực danh mục và quyền ghi trên thư mục mẫu. Đây là kết quả lab cùng rubric, tách khỏi các bản ghi thẩm định và SoA của đợt chính.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.a819_qwen_replay --bundle work/a819-soa-1208/docker-regression --receipt work/a819-soa-1208/browser-verified/a819-soa-proof.json --output "work/a819-qwen-$(Get-Date -Format yyyyMMdd-HHmmss)"
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_a819_qwen_replay.py tests/test_a819_react_collection.py tests/test_a819_permission_trial.py tests/test_debian_inventory_comparison.py
```

## Kiểm tra hiệu lực tại VERIFY · 08/12/2026

Tái hiện lỗi từ trace gốc `53b24adc-916e-4696-a49e-45deda2aff5b` trên nền `eb9bbca`. VERIFY cũ xác nhận các ID viện dẫn tồn tại trong lượt rồi giữ nhãn Qwen. S03 mất điều kiện hiệu lực dù viện dẫn đúng `S03-inventory` và `S03-catalog`. Phát lại node cũ xác nhận đủ tám kết luận như bản đã lưu. Bốn tệp gốc và khóa SHA-256 ở mục trên được giữ nguyên.

VERIFY của LangGraph chính dùng lại phép so của lab theo `asset_id`, tên gói và `effective_at <= finished_at < expires_at`. Danh mục đúng tài sản nhưng hết hạn ở lúc đo chỉ giải thích vì sao chưa đủ bằng chứng. Khi có danh mục hợp lệ khác, dùng nguồn hợp lệ đó. Hai danh mục còn hiệu lực cho kết quả mâu thuẫn được giữ để rà bằng chứng. Quyền ghi tiếp tục có kết quả riêng. Ứng dụng lưu kết luận ở mục **Kiểm tra danh mục gói A.8.19** gồm nguồn, thời điểm đo, thời hạn và căn cứ. Phép kiểm một gói giữ phạm vi riêng với kết luận cấp control.

| Ca | Qwen đề xuất gốc | VERIFY cũ | VERIFY mới |
| --- | --- | --- | --- |
| S01 · Còn hiệu lực, bản đúng | Đạt / Đạt | Đạt / Đạt | Đạt / Đạt |
| S03 · Hết hiệu lực | Đạt / Đạt | Đạt / Đạt | Chưa đủ bằng chứng / Đạt |
| S02 · Ngoài danh mục còn hiệu lực | Không đạt / Đạt | Không đạt / Đạt | Không đạt / Đạt |
| S04 · Quyền ghi ngoài phạm vi | Đạt / Không đạt | Đạt / Không đạt | Đạt / Không đạt |
| **Khớp số tiêu chí và số ca đủ cả hai** | **7/8 · 3/4** | **7/8 · 3/4** | **8/8 · 4/4** |

Thứ tự trong mỗi ô là danh mục / quyền ghi. Phép đo này phát lại VERIFY trên cùng đề xuất và viện dẫn đã lưu, không gọi lại Qwen. S03 dùng bản kiểm kê lúc `2026-12-08T12:59:08.461212+00:00` với danh mục hết lúc `2026-12-07T12:59:08.374163+00:00`. S02 dùng cùng bản kiểm kê và danh mục còn hiệu lực đến `2026-12-09T12:59:08.374163+00:00`, chỉ cho phép `12.4+deb12u14`. Nguồn đã dùng và lý do được lưu dưới sự kiện `A819 CATALOG VERIFY`. Các test kiểm trước mốc hết hạn một microgiây, đúng mốc hết hạn và đúng mốc bắt đầu.

**Nghiệm thu ứng dụng.** Edge nộp lại bản kiểm kê gốc và phần danh mục tương ứng vào hai đợt thử tách riêng. React chạy nút **Agent đánh giá hồ sơ đã thu**, FastAPI gọi graph chính với Qwen thật rồi tải JSON và mở lại cùng mã lượt sau khi tải lại trang. S03 `7a7bcc87-f6cb-4b79-be7f-bae030406fc4` xuất **Chưa đủ bằng chứng**, S02 `14e74cff-8418-4d70-ac16-db7f84203955` xuất **Không đạt** ở tiêu chí phiên bản gói. Trong hai lượt ứng dụng mới, Qwen đề xuất Đạt ở cấp control. Đây là phép đo riêng với lượt phát lại 8 tiêu chí. Số dòng các bảng chính được theo dõi giữ nguyên trước–sau. Đã chạy **717 bài Python** và **8/8 bài PostgreSQL trên DB thử riêng**, frontend lint/build đạt.

Bản so sánh cạnh nhau trên Edge nằm ở `work/a819-qwen-verify-1208/paired/compare-catalogs.html`. JSON và ảnh màn hình của hai lượt ứng dụng nằm ở `work/a819-qwen-verify-1208/app-verified/`.

```powershell
$out = "work/a819-verify-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $out
$bundle = 'work/a819-soa-1208/docker-regression'
$receipt = 'work/a819-soa-1208/browser-verified/a819-soa-proof.json'
.\.venv\Scripts\python.exe -X utf8 -m scripts.a819_qwen_replay --bundle $bundle --receipt $receipt --saved work/a819-qwen-1208/first --output "$out/paired"
npm.cmd --prefix frontend-react run build -- --emptyOutDir=false
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --a819-soa-bundle $bundle --verify-a819-catalog --keep-a819-soa --output "$out/app.json" --artifact-dir "$out/app"
```
