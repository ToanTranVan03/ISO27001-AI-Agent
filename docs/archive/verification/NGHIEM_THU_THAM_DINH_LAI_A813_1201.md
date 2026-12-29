# A.8.13 · Thẩm định lại khi bộ nguồn thay đổi

## Chốt hai cặp tệp trên SoA lab · 11/12/2026

[Mở hồ sơ lab hiện tại](http://127.0.0.1:53450/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976), DB thử `iso_acceptance_99c8d87ae8b5`. Đã bổ sung hai tài liệu `a813-conforming-pair.json` và `a813-mixed-pair.json` qua cùng luồng React. Mỗi gói giữ đủ byte cặp tệp, hash từng artifact, mã bản sao và hai biên nhận. Từ dòng SoA → Bổ sung → Thẩm định đã lưu → Bản gốc mở được đúng hai ca; Edge tải lại và kiểm hash thành công. Các tài khoản/quyết định là dữ liệu thử, người thẩm định khác người ghi tính áp dụng. [Bảng nguồn, hash, giải thích khác biệt lịch sử và lệnh chạy lại](../../DOI_CHIEU_KHOI_PHUC_A813_1211.md).

SoA lab có 5 nguồn viện dẫn, thẩm định hiện hành **Chưa đủ bằng chứng** cho phạm vi vận hành, vẫn dự thảo và chặn phê duyệt toàn đợt. Kết luận kỹ thuật của phép thử tệp riêng: conforming Tuân thủ, mixed Tuân thủ một phần. Hai capture cũ không có biên nhận ghép bản sao; không tự sửa kết luận lịch sử của đợt chính. **79 Python liên quan**, frontend lint và **1/1 Edge/PostgreSQL thử** đạt. Hiện vật tại `work/a813-closeout-1211/`, ngoài Git; dữ liệu đợt chính giữ nguyên.

## Hồ sơ mở trực tiếp · 08/12/2026

Lượt Edge trên DB thử `iso_acceptance_91f30bca4dd4` dùng cặp biên nhận Docker đã lưu cho tệp mẫu `lab-business-records`. Đã đối chiếu tài sản **27188ef438ce**, mã bản sao **93cc71dc-14b6-4098-8a27-d6c0c17bbaf0** và mã lần khôi phục **94763835-70e9-46ed-80d8-72d07ed89b93**. Sao lưu lúc 09:47:46.930567 và khôi phục lúc 09:47:46.931063 ngày 01/12, giờ Việt Nam. Hai tệp 22 byte chứa chuỗi mẫu `enterprise-backup-v2` kèm xuống dòng. SHA-256 của bản sao, tệp khôi phục và seal đều khớp `1f288f4b30e86e7c818ed91db0c54ea2bf71299cf467a7752c234228be2cb88f`. Đối chiếu toàn vẹn trên [báo cáo Docker gốc](../../a8-results/a813-backup-restore-lab-1201.json).

| Vật chứng | Mã nguồn trong DB thử |
| --- | --- |
| Biên nhận sao lưu gốc | `WEB-21b64a91a294b9a20fa65e694ed12b88` |
| Biên nhận khôi phục gốc | `WEB-1c6b2b610b78d0b050acccea99c5134f` |
| Biên nhận đọc lại cùng bản sao trong thư mục cô lập | `WEB-fcc7f5269e00b2e530653ede3d1ba17c` |

Đã nộp hai biên nhận gốc qua React và dùng biên nhận thứ ba để kiểm tra thẩm định cũ chuyển sang cần rà lại. Tài khoản xác minh thử lưu thẩm định mới, khác tài khoản admin thử ghi quyết định **Áp dụng**. Trên SoA xuất từ Edge, dòng A.8.13 có thẩm định hiện hành **Chưa đủ bằng chứng** cho phạm vi vận hành. Lọc **Đủ điều kiện hồ sơ**, tìm A.8.13 rồi bấm **Bổ sung** để mở lại cả hai bản ghi và tải hai biên nhận gốc. Đã kiểm hash của hai tệp tải lại. SoA vẫn là dự thảo với 55 dòng còn chặn, và API từ chối yêu cầu phê duyệt với HTTP 409.

Đợt chính tại cổng 8000 có ba nguồn lab A.8.13. API và truy vấn DB chỉ đọc khớp mã nguồn và hash. Kho tiếp nhận A.8.13 có manifest trống, đợt chính chưa có thẩm định hiện hành hoặc quyết định áp dụng cho control này. IT vận hành cần cung cấp log sao lưu và biên bản thử khôi phục cùng hệ thống, kèm căn cứ RPO/RTO.

[Mở hồ sơ lab trên máy chạy](http://127.0.0.1:62315/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976). Bản SoA đầy đủ và biên bản kiểm để ở `work/a813-soa-demonstration-1208/browser/`. Dùng tài khoản thử `release_admin`, mở mật khẩu bằng tài khoản Windows đã tạo phiên. Kho DPAPI của lượt này nằm trong thư mục DB thử. Commit chỉ lưu mã runner, kiểm thử và kết quả tóm tắt.

```powershell
python -X utf8 run_isolated_acceptance.py --execute --a813-soa-revalidation --keep-a813-soa --output work/a813-demo-rerun/acceptance.json --artifact-dir work/a813-demo-rerun/browser
$demo = Get-Content work/a813-demo-rerun/acceptance.json -Raw -Encoding utf8 | ConvertFrom-Json
$sealed = (Get-Content "work/$($demo.database)/a813-access.dpapi" -Raw).Trim()
([Net.NetworkCredential]::new('', (ConvertTo-SecureString $sealed)).Password | ConvertFrom-Json).release_admin
```

Kiểm thử liên quan đạt **107 bài pytest**, **1/1 kịch bản Edge** và frontend lint. Runner xác nhận số bản ghi ở các bảng chính được theo dõi giữ nguyên. Mốc mã trước khi tích hợp kiểm thử là `88ed212`.

## Lượt thẩm định lại ngày 01/12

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

- [Bảng truy vết Edge/API](../../a8-results/a813-review-revalidation-1201.json) giữ ba dòng trích từ SoA, SHA-256 của từng bản SoA đầy đủ, mã và SHA-256 của hai nguồn, cùng mã phản hồi duyệt.
- [Biên nhận khôi phục mới](../../a8-results/a813-new-restore-receipt-1201.json) · [Biên nhận runner](../../a8-results/a813-review-revalidation-receipt-1201.json) · [Báo cáo lab gốc](../../a8-results/a813-backup-restore-lab-1201.json).
- Bản SoA đầy đủ `a813-soa-initial.json`, `a813-soa-stale.json`, `a813-soa-final.json` và ảnh `a813-stale-review.png`, `a813-current-review.png` nằm trong `work/iso_acceptance_03147019efa5/` trên máy chạy.

Lượt đầu phát hiện giao diện chỉ báo cần rà lại mà chưa cho đọc nội dung thẩm định cũ. Lượt kế tiếp bắt được trường hợp có thể xuất SoA trước khi tải xong dữ liệu mới sau khi lưu. Đã bổ sung khối **Thẩm định đã lưu** và khóa nút xuất trong khi cập nhật. Quy tắc đánh dấu thẩm định và cổng phê duyệt phía server được tái sử dụng.

```powershell
python -X utf8 run_isolated_acceptance.py --execute --a813-soa-revalidation --output work/a813-soa-revalidation-rerun.json
python -X utf8 run_isolated_acceptance.py --execute --three-control-soa --output work/three-control-soa-regression-rerun.json
```

Ca A.8.13 và hồi quy ba control đều đạt trên Edge. Cả hai DB thử đã dọn, bộ đếm bảng chính của runner giữ nguyên. Pytest đạt 655 bài, 8 bài PostgreSQL cần DSN riêng bỏ qua trong lượt mặc định. Frontend lint và build đạt, build có cảnh báo kích thước bundle.
