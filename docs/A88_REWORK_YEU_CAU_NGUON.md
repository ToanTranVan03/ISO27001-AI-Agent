# A.8.8 · Yêu cầu bổ sung sau xác minh

**Đợt** ABC Linux Lab – ReAct A88 acceptance 2911 · `781f9732-aab8-46ec-9399-d2f51d201d9e`
**Phát hiện** `5b87815a-fe78-40bd-9a95-cbdc395f302e`
**Đầu việc** `82fe9cee-ccba-4606-a2e0-c2e70152082d` · **Cần thực hiện lại** (`REWORK`)
**Nguồn rà** API hồ sơ đợt và kho gói A.8.8, mốc `aa375ec`.

## Lần xác minh đã lưu

**Lê Đoàn Văn Tú · Cải thiện một phần · 18:30:08 ngày 29/11/2026 (UTC+7).**

> Đã đối chiếu nguồn WEB-2c408716b50408e37e611a04b666634a. Cùng một biên nhận ghi ứng dụng mẫu iso-demo-inventory trên cùng đích Linux lab ở phiên bản 1.0.0 trước cập nhật và 1.1.0 sau cập nhật. Kết quả đáp ứng yêu cầu phiên bản của ca lab. Tiêu chí quét lỗ hổng định kỳ và vá hệ điều hành vẫn cần bằng chứng riêng.

| Nguồn đã có | Đối tượng và thời điểm | Dữ kiện chứng minh |
| --- | --- | --- |
| `WEB-5db99a2b419b66f9970136c434415a03` · nguồn baseline | `iso-demo-inventory`, `781f9732-aab8-46ec-9399-d2f51d201d9e:linux_lab`; 10:06:11 ngày 29/11/2026 (UTC+7) | Bản thu ban đầu của ứng dụng mẫu, phiên bản 1.0.0. |
| `WEB-2c408716b50408e37e611a04b666634a` · biên nhận gắn đầu việc | Cùng ứng dụng và đích; 10:24:05 ngày 29/11/2026 (UTC+7) | Cặp đo 1.0.0 → 1.1.0, trạng thái chạy và SHA-256. |

Cả hai nguồn qua kiểm tra đọc nội dung và toàn vẹn. Chưa thấy báo cáo quét hoặc gói bản vá OS trong hồ sơ A.8.8 của đợt, thư mục nhập của đợt hay tệp bàn giao có tên phù hợp trong Downloads.

## Hai hồ sơ cần bổ sung

| Mục | Người cung cấp | Bằng chứng và tiêu chí nhận |
| --- | --- | --- |
| **Báo cáo quét lỗ hổng định kỳ** | Toàn điều phối. IT/ATTT phụ trách quét cung cấp bản xuất gốc. | Báo cáo quét và lịch hoặc lịch sử chạy chứng minh tính định kỳ theo chính sách. Ghi công cụ và phiên bản, thời điểm có múi giờ, mã VM/tài sản, phạm vi quét và kết quả từng lần. Đối chiếu đối tượng trong báo cáo với phạm vi đợt. Nếu báo cáo chỉ có một lần quét, ghi rõ phần chưa chứng minh được tính định kỳ. |
| **Hồ sơ bản vá hệ điều hành** | Toàn điều phối. IT vận hành lab cung cấp kiểm kê và biên nhận. | Kiểm kê trước, biên nhận cập nhật đã duyệt và phép đo sau trên cùng VM. Ghi mã VM/tài sản, hệ điều hành và build, mã bản vá/gói, giờ đo, trạng thái trước–sau, kết quả khởi động lại hoặc lý do không cần và tình trạng sau vá. Cần đối chiếu hash tệp gốc và mã phê duyệt. [Định dạng gói và lệnh kiểm tra](NOP_BANG_CHUNG_BAN_VA_A88.md) |

## Khi nhận được nguồn

1. Toàn mở [đúng phát hiện A.8.8](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e) và nộp mỗi hồ sơ riêng vào A.8.8, đúng đợt. Lưu hai mã nguồn mới, người cung cấp, mục tiêu và vị trí căn cứ trong tệp. Giữ biên nhận ứng dụng đã gắn.
2. Trước khi gửi lại, kiểm luồng gắn nguồn vào đầu việc. Hành động hiện tại có binding riêng cho ứng dụng mẫu; API gắn nguồn của hành động này yêu cầu biên nhận sau do công cụ lab tạo cho cùng hành động. Hồ sơ quét và bản vá OS cần được ghi ở hồ sơ control và có đường liên kết riêng trước khi dùng để gửi lại. Nếu cần đầu việc bổ sung riêng, gắn đúng tiêu chí và giữ dấu vết về phát hiện này.
3. Tú mở **Mở tiêu chí và bằng chứng để thẩm định**, đọc hai nguồn mới và lưu kết luận thực tế. Sau khi có kết luận mới, xuất lại PDF/Excel và kiểm tra cả lần **Cải thiện một phần** lẫn lần xác minh lại, với nguồn và phạm vi của từng lần.

[PDF mốc cải thiện một phần](../work/a88-bao-cao-sau-xac-minh-2911.pdf) · [Excel mốc cải thiện một phần](../work/a88-bao-cao-sau-xac-minh-2911.xlsx)

Ngày 01/12 đã nộp hai phần báo cáo đối chiếu Debian tại một thời điểm và lưu nháp cập nhật `zlib1g:amd64` chờ duyệt. Lịch sử kiểm tra theo kỳ và biên nhận vá OS trên VM vẫn còn chờ. [Mã nguồn, kết quả rà và nháp](A88_DOI_CHIEU_DEBIAN_1201.md#nộp-vào-hồ-sơ-a88-và-rà-một-gói)
