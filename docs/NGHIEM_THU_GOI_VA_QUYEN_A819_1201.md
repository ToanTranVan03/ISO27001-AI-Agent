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
