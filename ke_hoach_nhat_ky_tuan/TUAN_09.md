# Tuần 9 — Hoàn thiện thẩm định và hồ sơ bảo vệ

- **Thời gian** — 07/12/2026–13/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái** — Đang thực hiện. Đã nghiệm thu nhóm việc kỹ thuật tuần 9.
- **Cập nhật** — 08/12/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 08/12 | Chuẩn hóa cài mới, bổ sung CI tích hợp, nghiệm thu bàn giao laptop trên React và chạy lại lượt gián đoạn. Tách dự đoán M2 và M3, chạy bộ đối chiếu M1–M4. | Tái hiện 10 lỗi nạp module với hướng dẫn cũ. Bản cài mới đạt **701 bài Python**, **8/8 PostgreSQL** chạy riêng và **16/16 JavaScript**. Edge tải được báo cáo trên DB trắng, kiểm đúng biên nhận A.6.5, giữ lượt gián đoạn và dẫn tới một lượt chạy lại có nguồn mới. Sáu ca tổng hợp chỉ đo quan sát. M1–M4 khớp trạng thái **6/6 · 4/6 · 4/6 · 5/6**. Đo hành động và xác minh sau hành động còn mở. GitHub Ubuntu và Windows đạt ở HEAD `9c68acc`. CI tích hợp của diff còn chờ. [Ca lệch](../docs/EXPERIMENT.md#ca-lệch-trong-bộ-sáu-ca) [Kết quả và lệnh chạy lại](../docs/IMPLEMENTATION_STATUS.md#tuần-9--08122026) · [AC01–AC15](../docs/ACCEPTANCE.md) |

## Theo dõi công việc tuần 9

- [ ] Thu phiếu chấm độc lập cho hai tiêu chí A.8.8 của lượt `a8cb2edc`. [Quy trình nhận phiếu](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- [ ] Xác minh đầu việc `zlib1g` theo biên nhận và phép đo lại. Người có quyền ghi kết luận cho phạm vi một gói trên container Debian lab. [Hồ sơ gói và biên nhận](../docs/A88_DOI_CHIEU_DEBIAN_1201.md)
- [ ] Bổ sung bằng chứng cho A.8.8 đang **REWORK**. Cần lịch sử quét đúng phạm vi và hồ sơ vá OS gồm VM được cấp quyền, mã bản vá, phiếu duyệt và bằng chứng trước–áp dụng–sau. Kỳ 06/12 đã có bản kiểm kê gói trong lab dùng cảnh báo mô phỏng. [Bảng theo dõi và hồ sơ VM](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Thu nguồn vận hành cho SoA dự thảo. Ưu tiên hồ sơ Nhân sự A.6.2, sao lưu và khôi phục A.8.13, log tại máy thu A.8.15, danh mục và hồ sơ quyền hoặc thay đổi A.8.19. [Yêu cầu theo bộ phận](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md)
- [ ] Diễn tập bảo vệ và ghi thời lượng thực tế gồm cả lời nói và thao tác. [Kịch bản 5 phút và minh chứng](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

## Đồng bộ GitHub

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
| --- | --- | --- | --- | --- |
