# A.8.8 · Thu lại kiểm kê container và chuẩn bị hồ sơ vá VM

Mốc đối chiếu `16db49b` · đợt ABC Linux Lab – ReAct A88 acceptance 2911 · đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d`. [Mở phát hiện](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e).

| Mốc | Phạm vi và giá trị sử dụng |
| --- | --- |
| 29/11/2026 19:16:49 UTC+7 | Kiểm kê gói thật trên Docker Debian 12, tài sản `08b11382ce92`, profile `mixed`. Nguồn đã nộp `WEB-d755782d3355988b69fce1647d8b5abf`. [Mốc gốc](A88_KIEM_KE_CONTAINER_2911.md). |
| 29/11/2026 19:21:52 UTC+7 | Chạy thử bằng phép đo mới trên cùng container, cùng image, probe và danh mục cảnh báo. Kết quả đối chiếu dùng cảnh báo mô phỏng. Bản thử cách mốc gốc khoảng 5 phút, lưu cục bộ phục vụ kiểm tra công cụ. |
| Các `scanner.log` tìm được | Nằm trong các bộ replay, ứng viên hoặc regression. Thiếu liên kết đủ căn cứ với lịch chạy của tài sản và đợt này. |

## Lệnh thu lặp lại

Chạy từ thư mục gốc với Docker lab đang hoạt động. Đổi `collection` thành `smoke` khi thử công cụ.

```powershell
python -m evidence_collectors.a88_repeat_inventory --baseline work/a88-container-inventory-initial-2911.json --output-dir work/a88-repeat-2911 --purpose collection
```

Tệp JSON và sidecar SHA-256 được đặt theo múi giờ UTC và thời điểm quan sát. Công cụ kiểm tra hash nguồn gốc trước khi đọc, dùng ID container đầy đủ để gọi probe, đối chiếu asset, image, phiên bản công cụ và hash danh mục. Đổi container hoặc danh mục cần lập mốc mới. Mỗi báo cáo vẫn cần đối chiếu với lịch độc lập để xác định tính định kỳ.

**Lịch đề xuất để Toàn và IT/ATTT xác nhận** — mỗi Chủ nhật lúc 19:15 UTC+7. Nếu công nhận lượt 29/11 làm mốc của bài thử container, lượt kế tiếp đề xuất **06/12/2026 lúc 19:15 UTC+7**. Chưa có chính sách xác nhận nên đây là ngày đề xuất. Muốn chứng minh tiêu chí quét định kỳ trên phạm vi đánh giá, cung cấp chính sách và lịch thực thi cùng báo cáo gốc qua các kỳ từ công cụ quét và nguồn cảnh báo phù hợp với phạm vi.

## Phiếu đề nghị Toàn xác nhận ca vá hệ điều hành

| Nội dung | Cần cung cấp |
| --- | --- |
| Đích lab | Mã VM và mã tài sản, OS/build, người vận hành, cách truy cập đọc đã cấp quyền và phạm vi thử. Docker hiện có chỉ cung cấp phép đo cấp container. |
| Bản vá | Mã KB/gói, phiên bản đích, nguồn phát hành, cửa sổ thao tác và yêu cầu khởi động lại. |
| Phê duyệt | Mã phiếu, người duyệt, giờ duyệt, thời hạn, snapshot và phương án phục hồi đã kiểm tra. |

Sau khi được cấp quyền đọc, IT lưu bản kiểm kê trước gồm mã VM, OS/build, gói và phiên bản đang cài, thời điểm có múi giờ. Khi được duyệt thao tác, IT dùng công cụ cập nhật được hỗ trợ và giữ biên nhận có mã phiếu, đích, gói, giờ và kết quả. Một lần đọc riêng trên cùng VM ghi phiên bản sau, trạng thái khởi động lại và tình trạng vận hành. Lưu ba nguồn gốc và SHA-256, rồi chạy `python -m evidence_collectors.os_patch_preflight <manifest.json>` theo [định dạng hồ sơ](NOP_BANG_CHUNG_BAN_VA_A88.md).

## Gửi lại

Giữ đầu việc ở **REWORK**. Sau khi có lịch sử quét phù hợp và đủ bộ trước–thực thi–sau trên VM, Toàn mở phát hiện và nộp riêng từng hồ sơ vào A.8.8. Ghi mã nguồn trong đầu việc bổ sung đúng tiêu chí liên kết về phát hiện, vì đầu việc cập nhật ứng dụng ràng buộc với biên nhận riêng. Khi đủ căn cứ, Toàn bấm **Gửi xác minh**, Tú mở **Mở tiêu chí và bằng chứng để thẩm định** rồi ghi kết luận. Xuất lại PDF/Excel sau lần xác minh mới.

## Kiểm chứng kỹ thuật

- Bản chạy thử: [JSON gốc](../work/a88-repeat-2911/a88-inventory-smoke-20261129T122152503984Z.json) và [SHA-256](../work/a88-repeat-2911/a88-inventory-smoke-20261129T122152503984Z.sha256). Đã tính lại hash và đối chiếu khớp.
- API của đúng đợt trả về ba nguồn A.8.8: kiểm kê Debian 12, nguồn phiên bản ban đầu và biên nhận cập nhật ứng dụng. Lịch sử đầu việc vẫn có kết luận `partial`.
- `python -m pytest -q tests/test_a8_live.py tests/test_a8_live_extended.py tests/test_os_patch_preflight.py`: 48 đạt.
