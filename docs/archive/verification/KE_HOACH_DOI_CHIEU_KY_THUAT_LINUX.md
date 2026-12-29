# Kiểm tra tương đương trước khi chạy đối chiếu Linux

Mốc `9b50688`. Giữ nguyên lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` và gói chấm hai tiêu chí. Đã tính lại SHA-256 của [báo cáo Edge](../../a8-results/a88-react-ui-acceptance-2911.json) và [ZIP giao chấm độc lập](../../../work/Goi-doi-chieu-A88-cung-tai-san-2911.zip), đều khớp mốc đã lưu.

## Chốt ánh xạ theo rubric hiện có

Lynis là ứng viên cho đối chiếu **dữ kiện kiểm kê gói** vì có thể ghi các gói cài đặt vào báo cáo. OpenSCAP cần nội dung SCAP/OVAL hoặc profile phù hợp. Các nguồn tham khảo chỉ xác nhận khả năng công cụ. [CISOfy về kiểm kê gói](https://cisofy.com/info/audit-software-packages/) · [OpenSCAP Base](https://www.open-scap.org/tools/openscap-base/)

| Tiêu chí ứng viên | Agent cần dữ kiện gì | Khả năng đối chiếu và quyết định mẫu số |
| --- | --- | --- |
| A.8.8 · `inventory_scan_enabled` trong rubric live | Cờ job quét bật **và** truy vấn dpkg thành công, có inventory. | Báo cáo gói Lynis có thể đối chiếu phần inventory. Thiếu phép kiểm cùng cờ job quét của lab. Loại tiêu chí đầy đủ. |
| A.8.8 · `no_critical_lab_advisory_match` trong rubric live | Tên và phiên bản gói đối chiếu với đúng danh mục cảnh báo tổng hợp. | Kết quả cảnh báo hệ điều hành của công cụ không dùng cùng danh mục và quy tắc. Loại tiêu chí. |
| A.8.19 · `software_inventory_verified` / `installed_software_approved` (S07) | Kiểm kê và căn cứ phê duyệt phần mềm. Rubric live A.8.19 yêu cầu danh mục thực khớp danh mục đã phê duyệt và phép kiểm quyền ghi riêng. | Có thể kiểm tra sự hiện diện của cùng gói ở cấp dữ kiện nếu báo cáo thực có tên/phiên bản. Cần khóa danh mục phê duyệt và phép kiểm tương ứng trước khi tính ở cấp tiêu chí hoặc control. |

Hai tiêu chí của gói Edge là **quét định kỳ** và **hồ sơ vá OS**. Báo cáo kiểm kê một thời điểm thiếu cả lịch sử định kỳ lẫn cặp đo trên cùng VM và biên nhận vá. Các dòng trên là rà khả năng mở lượt mới, chưa dùng để tính kết quả Edge hoặc tuyên bố đáp ứng ISO.

## Kết quả rà môi trường

Docker trả đúng container `08b11382ce92`, image `sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db`, đang chạy. `command -v lynis` và `command -v oscap` đều không tìm thấy. Windows vẫn từ chối `Get-VM` vì thiếu quyền, nên chưa xác minh được VM khác đã cấp quyền. Đồ thị hiện đăng ký phép đọc trực tiếp cho đúng ID container và đợt A.8.8 gốc. Bản sao có ID khác cần được định danh và cấp phạm vi riêng.

**Mức khớp kỹ thuật:** 0 tiêu chí đủ ánh xạ. **Control đúng/sai:** 0 control đủ căn cứ. **Báo thiếu đúng/nhầm:** chưa có tham chiếu kỹ thuật tương đương. **Thời gian:** chưa đo công cụ đối chiếu. Chưa tạo bản sao hoặc cài công cụ vì chưa chốt được phép kiểm tương đương đủ tiêu chí. Không có báo cáo Lynis/OpenSCAP hay trace Agent mới.

Để chạy tiếp, chốt ít nhất một phép kiểm tương đương đầy đủ cùng một hiện trạng. Với A.8.19, cần danh mục phần mềm phê duyệt của đợt và một phép kiểm kỹ thuật đối chiếu danh mục đó trên bản sao được cấp quyền. Nếu mục tiêu chỉ là đối chiếu dữ kiện hiện trạng tên/phiên bản gói, có thể chốt riêng phép đo cấp dữ kiện và mẫu số riêng trước khi tạo bản sao. Lượt mới cần cố định ID, image, profile, SHA-256 dữ liệu so sánh và ghi trạng thái trước–sau hai lần đọc.

**Chấm chuyên gia Edge:** 0/2 nhãn hợp lệ, tỷ lệ để trống. **Lịch sử:** 214/216 lượt và AI 4/4 tiếp tục báo riêng.
