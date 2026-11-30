# Tuần 8 — Hoàn thiện bằng chứng và chuẩn bị bảo vệ

- **Thời gian:** 30/11/2026–06/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** Đang thực hiện các việc chuyển tiếp từ tuần 7.
- **Cập nhật:** 30/11/2026.

## Việc đã làm và kết quả

- **30/11 · Đã làm:** Nối A.8.19 vào nút đánh giá và vòng lặp ReAct chính, kiểm thử hồi quy A.8.8. **Kết quả:** Qwen thu phiên bản `base-files` trực tiếp, báo cáo Edge viện dẫn đúng nguồn. Phép kiểm một gói khớp danh mục. [Báo cáo và trace](../docs/a8-results/a819-react-ui-1130.json)
- **30/11 · Đã làm:** Cập nhật kịch bản bảo vệ và kiểm tra ZIP chấm mù. **Kết quả:** Đã đo hai lượt thao tác Edge. A.8.8 còn chờ 2 nhãn chuyên gia. [Trang kết quả](../docs/CHOT_BAO_VE_A88_A819_A816.md)
- **30/11 · Đã làm:** Giới hạn lựa chọn công cụ theo bước, thêm một lần chọn lại và kiểm thử trước tích hợp. **Kết quả:** Edge A.8.8/A.8.19 và 8/8 test PostgreSQL đạt. Kịch bản có lời nói, thao tác và ô ghi thời lượng diễn tập. [Kiểm thử và tích hợp](../docs/CHOT_BAO_VE_A88_A819_A816.md#ổn-định-chọn-công-cụ-và-tích-hợp-tuần-8)
- **30/11 · Đã làm:** Kiểm lại ZIP và phiếu A.8.8, hoàn thiện bản lời nói 5 phút và rà nguồn A.6.2. **Kết quả:** ZIP khớp hash, chờ 2 nhãn chuyên gia. Kịch bản có đoạn lược khi quá giờ. A.6.2 chờ hợp đồng hoặc phụ lục đã ký từ Nhân sự. [Hồ sơ bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) · [Yêu cầu nguồn A.6.2](../docs/PHIEU_THU_NGUON_38_2911.md#rà-nguồn-thay-thế-a62-ngày-30112026)
- **30/11 · Đã làm:** Rà bốn tài liệu tuần 8 và phạm vi chia sẻ minh chứng. **Kết quả:** Phiếu thu nguồn dẫn tới ma trận và SoA dự thảo trong repo. ZIP dành cho người chấm và hồ sơ Nhân sự lưu riêng. [Phiếu thu nguồn](../docs/PHIEU_THU_NGUON_38_2911.md)
- **30/11 · Đã làm:** Nối báo cáo ReAct A.8.8 với phát hiện và nháp khắc phục. **Kết quả:** Edge mở lại đúng hồ sơ sau tải lại, API chặn chạy khi chưa duyệt, PDF/Excel có mã truy vết. Lượt mới dừng chờ chuyên viên duyệt. [Lượt nghiệm thu](../docs/CHOT_BAO_VE_A88_A819_A816.md#nối-lượt-react-với-nháp-khắc-phục-a88)
- **30/11 · Đã làm:** Tái hiện A.8.8 qua Edge và giữ đợt Linux lab để tiếp tục. **Kết quả:** Đã đối chiếu mã lượt, phát hiện, đầu việc trong PDF/Excel. Ba tài khoản theo vai trò đã kiểm tra. Hồ sơ đang chờ chuyên viên duyệt. [Hồ sơ giữ lại](../docs/CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)
- **30/11 · Đã làm:** Mở lại đầu việc trên Edge, đối chiếu phê duyệt qua API và PostgreSQL, xuất PDF/Excel. **Kết quả:** Hai tệp khớp ba mã và nguồn 1.0.0. Lúc 21:29, hồ sơ vẫn ở phiên bản 1, chưa lưu duyệt hoặc người thực hiện. Chờ chuyên viên xác nhận giao việc trên đúng đợt lab. [Hướng dẫn thao tác](../docs/CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)

## Việc chuyển tiếp từ tuần 7

- [ ] Diễn tập trọn 5 phút và ghi thời lượng thực tế. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)
- [x] Duyệt, thực hiện, đo lại và xác minh trên cùng hồ sơ ReAct A.8.8 trong đợt lab riêng. Ứng dụng mẫu lên 1.1.0, người xác minh ghi **Cải thiện một phần** và trả đầu việc về REWORK để bổ sung bằng chứng. [Kết quả và báo cáo trước–sau](../docs/CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)
- [ ] Chốt rubric và thu phiếu chấm độc lập cho hai bộ A.8.8. Xác nhận mô hình đối chứng và quyền sử dụng bộ bốn ca trước khi chạy.
- [ ] Thu kiểm kê kỳ **06/12/2026 lúc 19:15 giờ Việt Nam**. [Hồ sơ lab](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Ca vá OS chờ VM được cấp quyền, mã bản vá và phiếu duyệt. [Hồ sơ lab](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Bổ sung nguồn cho 37 control, thay nguồn A.6.2 và hoàn thiện thẩm định, quyết định áp dụng, phê duyệt SoA. [Điều kiện duyệt](../docs/DIEU_KIEN_DUYET_SOA_56.md)

[Nhật ký tuần 7](TUAN_07.md)
