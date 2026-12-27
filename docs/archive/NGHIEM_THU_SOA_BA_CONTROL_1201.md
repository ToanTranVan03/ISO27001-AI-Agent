# Nghiệm thu SoA dự thảo từ ba hồ sơ lab

Ngày 01/12/2026 · Edge → React → FastAPI → PostgreSQL thử `iso_acceptance_320de24f935b`. Đợt seed trong DB thử có mã `7f7c009b-bdcd-5b33-934e-15251ad2c976`. UUID seed trùng đợt mặc định, nhưng DB và kho bản gốc tách riêng. Runner đã dừng API thử, xóa DB thử và ghi nhận số dòng ở các bảng chính được theo dõi trước và sau bằng nhau.

Tài khoản thử `release_admin` dùng quyền thẩm định và quyền quản lý quyết định áp dụng qua hai biểu mẫu riêng. Cả hai bản ghi đều ghi rõ dữ liệu thử. Ca đại diện là `conforming` cho A.8.13/A.8.15 và `approved` cho A.8.19. Báo cáo gốc giữ nguyên byte, gồm mã tài sản và thời điểm chính xác. Trường thời gian trên giao diện lưu đến phút, còn ghi chú giữ giờ đo đầy đủ. Edge tải lại sáu tệp gốc và kiểm SHA-256 trước khi thẩm định từng tiêu chí.

| Control | Nguồn thử | Phần còn cần xác nhận trên hệ thống vận hành |
| --- | --- | --- |
| A.8.13 | `WEB-fce3ca11f06113eac85321dd06e800e8` | IT vận hành cung cấp log sao lưu theo kỳ, biên bản khôi phục đúng hệ thống và căn cứ RPO/RTO. |
| A.8.15 | `WEB-e405588b4f363c0fbaff39f7f0cd6b9a` | IT/SOC cung cấp trạng thái dịch vụ log, cấu hình đích, bản nhận sự kiện và chính sách lưu giữ. |
| A.8.19 | `WEB-cd3751cdbf351933e88a75e2cbfea108`, `WEB-231d908f8832bc80310d6dbab4a0df30`, `WEB-aa940b8a182742692cdd917297e046ae`, `WEB-77ab4ce3ef570302765b125dbb5947bb` | IT quản trị phần mềm cung cấp danh mục được duyệt còn hiệu lực, cấu hình quyền, kiểm kê cùng tài sản và log cài đặt hoặc phiếu thay đổi. |

Cả ba dòng đã lưu kết luận thẩm định thử **Chưa đủ bằng chứng** cho phạm vi vận hành và quyết định thử **Áp dụng**, kèm lý do và kế hoạch. SoA tải qua Edge có 56 dòng, 53 dòng còn chặn và rubric còn chờ phê duyệt. Nút duyệt bị khóa. [SoA dự thảo](../a8-results/soa-three-lab-controls-1201.json) · [Biên nhận chạy Edge](../a8-results/soa-three-lab-controls-receipt-1201.json)

Đường dẫn ghi nhận trong phiên thử dùng cổng `51938`. Sau khi runner dọn DB, dùng SoA đã lưu để đọc hồ sơ hoặc chạy lại để có cổng mới.

- `/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976`
- `/#view=scope56&control=A.8.15&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976`
- `/#view=scope56&control=A.8.19&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976`

## Chạy lại

Từ thư mục dự án với môi trường Python và `.env` local đã cấu hình, React đã build và Playwright có Edge.

```powershell
python -X utf8 run_isolated_acceptance.py --execute --three-control-soa --output work/three-control-soa-rerun.json
python -X utf8 -m alembic upgrade head
python -X utf8 -m pytest -v -ra tests/test_postgres.py
```

Hai lệnh PostgreSQL chạy riêng với ba DSN trỏ đến DB tạm `compliance_ai_test` trên container pgvector, dữ liệu tmpfs. Kết quả **8/8 đạt**. Lượt Edge đầu vấp thao tác đóng nhầm bảng thẩm định đã mở khi đổi control. Sau khi sửa bộ kiểm thử để chỉ mở bảng khi cần, Edge đạt **1/1**. Luồng ứng dụng dùng mã hiện có.
