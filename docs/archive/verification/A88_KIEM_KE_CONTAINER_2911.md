# Bằng chứng A.8.8 · Lượt kiểm kê đầu tiên trên container

Đợt **ABC Linux Lab – ReAct A88 acceptance 2911** · `781f9732-aab8-46ec-9399-d2f51d201d9e`. Phát hiện `5b87815a-fe78-40bd-9a95-cbdc395f302e`. Đầu việc `82fe9cee-ccba-4606-a2e0-c2e70152082d` vẫn `REWORK`.

| Việc đã kiểm | Kết quả và điều kiện còn chờ |
| --- | --- |
| Môi trường thử | Có container Docker `iso-a8-lab` tài sản `08b11382ce92`, Debian 12. Không xác định được VM Linux riêng đã được cấp quyền thực hiện ca bản vá. Môi trường WSL tìm thấy là `docker-desktop`. Không dùng môi trường đó làm đích vá. |
| Kiểm kê và đối chiếu cảnh báo | Lượt thu thực tế lúc **19:16:49 +07 ngày 29/11/2026**. Probe A.8.8 đọc **105 gói** qua `dpkg-query` 1.21.23. Danh mục một cảnh báo tổng hợp có mã `LAB-ADVISORY-001-NOT-A-CVE`, khớp một gói/phiên bản. Bản xuất lưu hash image, probe, danh mục và kết quả gốc. Phép thử chỉ bao phủ container và cảnh báo mô phỏng. |
| Tính định kỳ | Mốc đầu trong hồ sơ này. Cờ bật probe không chứng minh lịch sử. Toàn và IT/ATTT cần cung cấp chính sách tần suất, lịch cấu hình và các biên nhận chạy cùng phạm vi theo kỳ. Có thể đề xuất thu hàng tuần vào giờ cố định rồi chốt với IT/ATTT trước khi áp dụng. |
| Bản vá OS | Bản kiểm kê hiện có thuộc container và chỉ phục vụ tham khảo. Bước đang chờ là người vận hành cung cấp **đích VM được phép thử kèm mã gói/bản vá và phiếu duyệt**. Sau đó mới thu bộ trước–thực thi–sau trên cùng VM. |

Đã nộp bản xuất mới thành nguồn **`WEB-d755782d3355988b69fce1647d8b5abf`** trong control A.8.8 của đúng đợt, với ghi chú liên kết phát hiện. Kiểm tra nhập xác nhận đọc được và SHA-256 tải lại khớp `8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3`. Nguồn kiểm kê có mã riêng. Biên nhận ứng dụng mẫu 1.0.0 → 1.1.0 và lần xác minh **Cải thiện một phần** vẫn còn nguyên.

Hồ sơ chưa đủ để gửi lại cho hai tiêu chí. Khi có báo cáo quét theo kỳ và bộ bản vá OS, Toàn nộp từng nguồn vào đúng A.8.8. Tú mở cùng phát hiện, bấm **Mở tiêu chí và bằng chứng để thẩm định**, đọc từng nguồn mới và lưu kết luận trong phạm vi chứng minh được. Báo cáo cuối cập nhật sau lần xác minh mới.

[Bản xuất kiểm kê gốc](../../../work/a88-container-inventory-initial-2911.json) · [Mở phát hiện trong đợt Linux lab](http://127.0.0.1:8001/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=5b87815a-fe78-40bd-9a95-cbdc395f302e)
