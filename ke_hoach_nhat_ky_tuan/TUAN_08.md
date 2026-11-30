# Tuần 8 — Hoàn thiện bằng chứng và chuẩn bị bảo vệ

- **Thời gian:** 30/11/2026–06/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** Đang thực hiện các việc chuyển tiếp từ tuần 7.
- **Cập nhật:** 30/11/2026.

## Việc đã làm và kết quả

- **30/11 · Đã làm:** Nối A.8.19 vào nút đánh giá và vòng lặp ReAct chính, kiểm thử hồi quy A.8.8. **Kết quả:** Qwen thu phiên bản `base-files` trực tiếp, báo cáo Edge viện dẫn đúng nguồn. Phép kiểm một gói khớp danh mục. [Báo cáo và trace](../docs/a8-results/a819-react-ui-1130.json)
- **30/11 · Đã làm:** Cập nhật kịch bản bảo vệ và kiểm tra ZIP chấm mù. **Kết quả:** Đã đo hai lượt thao tác Edge. A.8.8 còn chờ 2 nhãn chuyên gia. [Trang kết quả](../docs/CHOT_BAO_VE_A88_A819_A816.md)
- **30/11 · Đã làm:** Giới hạn lựa chọn công cụ theo bước, thêm một lần chọn lại và kiểm thử trước tích hợp. **Kết quả:** Edge A.8.8/A.8.19 và 8/8 test PostgreSQL đạt. Kịch bản có lời nói, thao tác và ô ghi thời lượng diễn tập. [Kiểm thử và tích hợp](../docs/CHOT_BAO_VE_A88_A819_A816.md#ổn-định-chọn-công-cụ-và-tích-hợp-tuần-8)

## Việc chuyển tiếp từ tuần 7

- [ ] Diễn tập kịch bản 5 phút, kiểm tra đường dẫn và báo cáo trình chiếu. Theo dõi CI sau khi bản sửa được push. [Hồ sơ bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md)
- [ ] Chốt rubric và thu phiếu chấm độc lập cho hai bộ A.8.8. Xác nhận mô hình đối chứng và quyền sử dụng bộ bốn ca trước khi chạy.
- [ ] Thu kiểm kê kỳ **06/12/2026 lúc 19:15 giờ Việt Nam**. Ca vá OS chờ VM được cấp quyền, mã bản vá và phiếu duyệt. [Hồ sơ lab](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Bổ sung nguồn cho 37 control, thay nguồn A.6.2 và hoàn thiện thẩm định, quyết định áp dụng, phê duyệt SoA. [Điều kiện duyệt](../docs/DIEU_KIEN_DUYET_SOA_56.md)

[Nhật ký tuần 7](TUAN_07.md)
