# Tuần 9 — Hoàn thiện thẩm định và hồ sơ bảo vệ

- **Thời gian** — 07/12/2026–13/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái** — Đang thực hiện. Đã nghiệm thu nhóm việc kỹ thuật tuần 9.
- **Cập nhật** — 08/12/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 08/12 | Chuẩn hóa cài mới và CI. Nghiệm thu luồng laptop, đào tạo A.6.3/A.6.8, chạy lại lượt gián đoạn và đo lại A.8.8. Chốt AC01–AC15. Phân tích 20 ca M4 lệch, sửa cổng rubric và đối chiếu trên bộ mới. | Clone sạch tải được báo cáo, CI đạt 3/3 job và PostgreSQL đạt 8/8. Ca đào tạo giữ hai lần trả lời trên một hồ sơ, **1/3 → 3/3 ý**, và chặn hoàn thành sớm. A.8.8 đo lại **1.1.0 ở 3/3 ca** sau duyệt mô phỏng. Ca công cụ báo thành công sai đo được **1.0.0** và giữ đầu việc mở. Mốc gốc M1–M4 **120/120 · 72/120 · 72/120 · 100/120**. M4 sau sửa đạt **120/120** khi hồi quy, bộ 36 ca mới tăng **27/36 → 35/36**. [Ca đào tạo](../docs/NGHIEM_THU_DAO_TAO_A63_A68.md) · [Benchmark](../docs/KIEM_CHUNG_M1_M4_TUAN_09.md) · [Bảng nghiệm thu](../docs/ACCEPTANCE.md) |

## Theo dõi công việc tuần 9

- [ ] Thu phiếu chấm độc lập cho hai tiêu chí A.8.8 của lượt `a8cb2edc`. [Quy trình nhận phiếu](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- [ ] Xác minh đầu việc `zlib1g` theo biên nhận và phép đo lại. Người có quyền ghi kết luận cho phạm vi một gói trên container Debian lab. [Hồ sơ gói và biên nhận](../docs/A88_DOI_CHIEU_DEBIAN_1201.md)
- [ ] Bổ sung bằng chứng cho A.8.8 đang **REWORK**. Cần lịch sử quét đúng phạm vi và hồ sơ vá OS gồm VM được cấp quyền, mã bản vá, phiếu duyệt và bằng chứng trước–áp dụng–sau. Kỳ 06/12 đã có bản kiểm kê gói trong lab dùng cảnh báo mô phỏng. [Bảng theo dõi và hồ sơ VM](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Thu nguồn vận hành cho SoA dự thảo. Ưu tiên hồ sơ Nhân sự A.6.2, sao lưu và khôi phục A.8.13, log tại máy thu A.8.15, danh mục và hồ sơ quyền hoặc thay đổi A.8.19. [Yêu cầu theo bộ phận](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md)
- [ ] Diễn tập bảo vệ và ghi thời lượng thực tế gồm cả lời nói và thao tác. [Kịch bản 5 phút và minh chứng](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

## Đồng bộ GitHub

Giờ ghi theo UTC+7 từ [GitHub Activity](https://github.com/ToanTranVan03/ISO27001-AI-Agent/activity).

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
| --- | --- | --- | --- | --- |
| 08/12 | 08:54:18, 09:27:29, 10:04:47, 10:19:56, 10:26:24, 10:43:51, 10:47:43 | Trần Văn Toàn | `main` | Cài sạch và CI [b6f9a03](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/b6f9a03), đo hành động A.8.8 [bde949e](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/bde949e), đào tạo React [35564e0](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/35564e0), mở rộng benchmark [14c1d81](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/14c1d81), chốt AC01–AC15 [a6bf0a0](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/a6bf0a0), truy vết 20 ca [c118f7e](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/c118f7e) và sửa cổng M4 [96eb9af](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/96eb9af). [CI đào tạo](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47975939746) · [CI benchmark](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47977963495) · [CI bản sửa M4](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47981590463) |
