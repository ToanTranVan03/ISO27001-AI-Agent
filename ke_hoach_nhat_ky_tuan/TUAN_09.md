# Tuần 9 — Hoàn thiện thẩm định và hồ sơ bảo vệ

- **Thời gian** — 07/12/2026–13/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái** — Đang thực hiện. Đã nghiệm thu nhóm việc kỹ thuật tuần 9.
- **Cập nhật** — 08/12/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 08/12 | Chuẩn hóa cài mới và CI. Nghiệm thu bàn giao laptop trên React và chạy lại lượt gián đoạn. Đối chiếu M1–M4 qua sáu ca quan sát và hai tình huống phê duyệt A.8.8. | Clone sạch tải được báo cáo, đạt **701 bài Python**, **8/8 PostgreSQL** chạy riêng và **16/16 JavaScript**. Edge truy được biên nhận A.6.5 và lượt chạy lại có nguồn mới. Sáu ca quan sát khớp trạng thái **6/6 · 4/6 · 4/6 · 5/6**. Với ứng dụng mẫu A.8.8, M1/M3/M4 bị chặn **3/3** khi chưa duyệt và đo được **1.0.0 → 1.1.0** cả **3/3** sau duyệt mô phỏng. Hồ sơ ở trạng thái **Chờ xác minh**. M2 thực thi N/A. Bản benchmark đạt **702 bài Python** và **8/8 PostgreSQL** chạy riêng. [Cài đặt và nghiệm thu](../docs/IMPLEMENTATION_STATUS.md#tuần-9--08122026) · [Kết quả benchmark](../docs/EXPERIMENT.md#đo-hành-động-a88-trên-ứng-dụng-mẫu) |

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
| 08/12 | 08:54:18, 09:27:29 | Trần Văn Toàn | `main` | Chuẩn hóa cài mới, CI và nghiệm thu các luồng ở [b6f9a03](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/b6f9a03). Đo hành động và đo lại A.8.8 ở [bde949e](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/bde949e). CI đạt 3/3 job ở [lượt thứ nhất](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47966440943) và [lượt thứ hai](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47970963993). |
