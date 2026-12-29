# Bàn giao QA trước bảo vệ

Nền `4dafa36`, nhánh `qa/pre-defense-final`. [Biên bản đầy đủ](../archive/verification/QA_PRE_DEFENSE_FINAL.md).

## Tệp công khai

| Tệp | Nội dung và giới hạn |
| --- | --- |
| [summary.json](summary.json) | 53 nhóm: 49 PASS, 1 PARTIAL, 3 BLOCKED; không là tỷ lệ hoàn thành đồ án |
| [business-function-matrix.csv](business-function-matrix.csv) | Từng nhóm, trạng thái, nguồn mới/dùng lại và đường minh chứng |
| [role-route-matrix.csv](role-route-matrix.csv) | Vai trò, route mẫu, status và số request; không có token/body/định danh người thật |
| [api-route-matrix.csv](api-route-matrix.csv) | 125 khai báo route; 116 thao tác bảo vệ và 9 đường công khai |
| [56-control-matrix.csv](56-control-matrix.csv) | 56 mã, hai job mỗi mã, source/hash tổng hợp và giới hạn phép thử |
| [ui-element-inventory.csv](ui-element-inventory.csv) | 51 component, 219 khai báo button; kiểm kê source, không phải click coverage |
| [validation.json](validation.json) | Kết quả test/check của lượt chốt; phân biệt dùng lại với chạy mới |

Các mã job/source và hash trong ma trận được tạo từ dữ liệu tổng hợp. DB thử đã dọn. CSV này không chứa hồ sơ vận hành hoặc phiếu chuyên gia.

## Tái lập từ source

Cài dependency/dev, frontend và Playwright theo README gốc. Docker cần bật cho PostgreSQL/Edge thử; model cục bộ chỉ cần cho ca `--real-model`.

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_qa_handover.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_qa_handover.py tests/test_qa_observation.py tests/test_qa_provider_failure.py
```

Các lệnh chạy Edge/DB nằm ở mục 8 của biên bản. Chọn thư mục đầu ra mới. Không tái dùng DB chính hoặc nhận thư mục `work/` cũ làm điều kiện chạy test.

## Minh chứng cục bộ không đưa lên Git

Tại máy nghiệm thu, mở `work/qa-pre-defense-final/index.html`: JSON tải về, ảnh, receipt, PDF/Excel và manifest SHA-256. Các cột `evidence` trỏ `work/` là đường cục bộ, không phải link tải từ GitHub. Không đánh giá link đó là artifact đã publish. Các tham chiếu `docs/defense/` là archive công khai có sẵn; giữ nguyên lịch sử.

Nhánh QA không đổi main hoặc dữ liệu đợt chính. Chưa có nhãn chuyên gia mới: AC06 0/27, A.8.8 0/2. Checklist giữ 11/15 PASS. Không bấm giờ diễn tập của Toàn.
