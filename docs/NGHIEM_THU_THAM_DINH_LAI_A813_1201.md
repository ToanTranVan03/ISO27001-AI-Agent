# A.8.13 · Thẩm định lại khi bộ nguồn thay đổi

Ngày 01/12/2026 · Mốc ban đầu `4d2ae70` · Edge, React, FastAPI và PostgreSQL thử `iso_acceptance_03147019efa5`.

Đợt seed `7f7c009b-bdcd-5b33-934e-15251ad2c976` nằm trong DB thử và kho bản gốc riêng. Tài khoản thử `release_admin` lưu thẩm định đầu tiên và quyết định áp dụng. Tài khoản thử `release_a813_reviewer`, có vai trò xác minh trong đợt, thẩm định lại. Tất cả quyết định và kết luận trong ca này là dữ liệu thử.

## Kết quả trước và sau

| Mốc | Bằng chứng và viện dẫn | Thẩm định A.8.13 | SoA 56 dòng |
| --- | --- | --- | --- |
| Ban đầu | Báo cáo lab gốc `WEB-b3c8a74f00fcdd9ac3059aaeac33dc5d` được viện dẫn ở cả hai tiêu chí. | **Chưa đủ bằng chứng**, thẩm định hiện hành. | Dự thảo, 55 dòng còn chặn. |
| Sau nộp biên nhận mới và tải lại | Bộ nguồn giữ bản cũ và `WEB-f7ff431ad5f0d47b207b3c4150c85db8`. Thẩm định đã lưu vẫn viện dẫn bản cũ. | Hiển thị kết luận cũ và căn cứ, đánh dấu **Cần rà lại**. SoA lưu kết luận cũ trong `human_review`, đặt `human_review_current: false` và dùng trạng thái **Chưa đánh giá** ở cột kết quả hiện hành. | Dự thảo, 56 dòng còn chặn. A.8.13 có chặn `review_missing`. |
| Sau xác minh lại và tải lại | Tiêu chí sao lưu viện dẫn bản cũ. Tiêu chí khôi phục viện dẫn cả hai bản. | **Chưa đủ bằng chứng**, thẩm định hiện hành do tài khoản xác minh thử ghi. Lịch sử có cả hai lần thẩm định. | Dự thảo, 55 dòng còn chặn và rubric chưa duyệt. Nút duyệt bị khóa, API trả **409** khi yêu cầu duyệt. |

Biên nhận mới là phép đọc lại tệp từ bản sao lab đã lưu trong thư mục chạy thử cô lập. Biên nhận giữ liên kết tới tài sản trong hồ sơ gốc `27188ef438ce`, bản sao `93cc71dc-14b6-4098-8a27-d6c0c17bbaf0` và đối tượng `lab-business-records`. Mã lần thử `a9077413-de7a-4b6d-a377-d03eacf0035f`, đo lúc 11:17:49 (UTC+7). SHA-256 đầu vào và đầu ra đều là `1f288f4b30e86e7c818ed91db0c54ea2bf71299cf467a7752c234228be2cb88f`. IT vận hành còn cần cung cấp log sao lưu theo kỳ, biên bản khôi phục tại đúng hệ thống và căn cứ RPO/RTO.

## Minh chứng và chạy lại

- [Bảng truy vết Edge/API](a8-results/a813-review-revalidation-1201.json) giữ ba dòng trích từ SoA, SHA-256 của từng bản SoA đầy đủ, mã và SHA-256 của hai nguồn, cùng mã phản hồi duyệt.
- [Biên nhận khôi phục mới](a8-results/a813-new-restore-receipt-1201.json) · [Biên nhận runner](a8-results/a813-review-revalidation-receipt-1201.json) · [Báo cáo lab gốc](a8-results/a813-backup-restore-lab-1201.json).
- Bản SoA đầy đủ `a813-soa-initial.json`, `a813-soa-stale.json`, `a813-soa-final.json` và ảnh `a813-stale-review.png`, `a813-current-review.png` nằm trong `work/iso_acceptance_03147019efa5/` trên máy chạy.

Lượt đầu phát hiện giao diện chỉ báo cần rà lại mà chưa cho đọc nội dung thẩm định cũ. Lượt kế tiếp bắt được trường hợp có thể xuất SoA trước khi tải xong dữ liệu mới sau khi lưu. Đã bổ sung khối **Thẩm định đã lưu** và khóa nút xuất trong khi cập nhật. Quy tắc đánh dấu thẩm định và cổng phê duyệt phía server được tái sử dụng.

```powershell
python -X utf8 run_isolated_acceptance.py --execute --a813-soa-revalidation --output work/a813-soa-revalidation-rerun.json
python -X utf8 run_isolated_acceptance.py --execute --three-control-soa --output work/three-control-soa-regression-rerun.json
```

Ca A.8.13 và hồi quy ba control đều đạt trên Edge. Cả hai DB thử đã dọn, bộ đếm bảng chính của runner giữ nguyên. Pytest đạt 655 bài, 8 bài PostgreSQL cần DSN riêng bỏ qua trong lượt mặc định. Frontend lint và build đạt, build có cảnh báo kích thước bundle.
