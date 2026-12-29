# Tuần 7 — Từ đánh giá đến khắc phục và xác minh

- **Thời gian:** 23/11/2026–29/11/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** Đã tổng kết. Các việc còn chờ chuyển sang tuần 8.
- **Cập nhật:** 30/11/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 25–26/11 | Rà liên kết hồ sơ, hành động và báo cáo. Bổ sung quản lý nhiều doanh nghiệp, các kỳ đánh giá riêng và nhập nguồn theo lô. | Đồng bộ dữ liệu theo đúng đợt và quyền truy cập. Đã kiểm ma trận 56 control và 10 tình huống với Qwen. |
| 27–28/11 | Tích hợp chọn lọc nhánh Tú và Khoa, nối đầu việc với luồng nhân viên và phân vai duyệt, thực hiện, xác minh. | Bàn giao laptop chặn mã tài sản sai, A.6.5 còn thiếu hồ sơ cắt quyền. MFA lab từ chối đăng nhập thiếu yếu tố thứ hai sau khi bật chính sách. [Bàn giao](../docs/NGHIEM_THU_BAN_GIAO_A65.md) · [MFA](../docs/archive/reports/DEMO_MFA_LAB.md) |
| 27–29/11 | Nghiệm thu cập nhật ứng dụng mẫu trên Linux và xuất báo cáo trước–sau. | Cùng đích đo **1.0.0 → 1.1.0**. Tú ghi **Cải thiện một phần**, đầu việc ở **REWORK** vì còn thiếu hồ sơ quét định kỳ và vá OS. [Biên bản](../docs/archive/verification/NGHIEM_THU_REACT_A88_LINUX.md) |
| 28–29/11 | Rà nguồn và SoA đợt chính, chạy lại bộ lịch sử và truy vết kết luận A.8.16. | Khớp đáp án thiết kế **214/216 lượt trên 108 ca**. Cổng rubric chặn hai lượt trái tiêu chí của cùng một ca A.8.16. Bộ bốn ca A.8.8 có đối chiếu AI **4/4**, chờ **4 nhãn độc lập**. [Kết quả A.8](../docs/archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) · [Ma trận và SoA](../docs/archive/reports/CHOT_BON_DAU_VAO_BAO_VE_A8.md) |
| 29/11 | Đưa ReAct vào LangGraph chính, thu thêm nguồn trực tiếp và nghiệm thu React → báo cáo trên Edge. | Lượt A.8.8 tải báo cáo đúng mã và có hai nguồn LIVE. **19,360 giây** chạy đồ thị, **22,711 giây** thao tác Edge. Kết luận **Chưa đủ bằng chứng**, bộ chấm riêng có **0/2 nhãn chuyên gia**. [Biên bản Edge](../docs/archive/verification/NGHIEM_THU_REACT_EDGE_A88.md) |
| 29/11 | Đối chiếu Agent và `dpkg-query` kết hợp so danh mục trên cùng bản sao Debian. | A.8.19 khớp **3/3 ca ở một phép kiểm gói**, báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. [Bảng đối chiếu](../docs/DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) |
| 29/11 | Chốt kịch bản bảo vệ 5 phút, kiểm liên kết GitHub và chạy hồi quy Edge. Sửa CI để build React trước pytest. | Hồ sơ bảo vệ đã đồng bộ tại `80fd3c7`. Hồi quy Edge đạt. Bản sửa CI `a0040ff` đạt **573 test** trên bản sao sạch, 8 test PostgreSQL bỏ qua ở lượt này. [Hồ sơ bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md) |

## Việc chuyển tiếp sang tuần 8

- [ ] Thu nguồn cho 37 control thiếu, thay bản A.6.2 và hoàn thiện thẩm định, quyết định áp dụng, phê duyệt SoA. [Điều kiện duyệt](../docs/archive/development/DIEU_KIEN_DUYET_SOA_56.md)
- [ ] Chốt rubric và thu nhãn chuyên gia cho hai bộ A.8.8. Xác nhận mô hình đối chứng và quyền dùng bộ bốn ca trước khi chạy.
- [ ] Thu kiểm kê theo lịch **06/12/2026 lúc 19:15 giờ Việt Nam**. Ca vá OS chờ VM được cấp quyền, mã bản vá và phiếu duyệt để lưu nguồn trước–thực thi–sau.
- [ ] Diễn tập bảo vệ theo kịch bản 5 phút và kiểm tra báo cáo trình chiếu.

## Đồng bộ GitHub

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
| --- | --- | --- | --- | --- |
| 25/11 | 12:03 | Trần Văn Toàn | `main` | Đồng bộ hồ sơ và kiểm thử. |
| 26/11 | 21:05, 21:20 | Lê Đoàn Văn Tú | `Tu/Tuan7` | Tạo nhánh và đẩy phần yêu cầu đánh giá, báo cáo. |
| 27/11 | 07:20–10:23 | Trần Văn Toàn | `ToanTuan7` | Tích hợp luồng nhân viên và các ca khắc phục. |
| 28/11 | 00:22 | Lê Đăng Khoa | `KhoaTuan7` | Tạo nhánh có mẫu luyện tập và danh mục công cụ. |
| 28/11 | 11:18 | Trần Văn Toàn | `ToanTuan7` | Đồng bộ tích hợp Khoa và nghiệm thu A.8.8. |
| 29/11 | 10:30–10:32 | Trần Văn Toàn | `main`, `ToanTuan7` | Đồng bộ kiểm chứng A.8 và ReAct Linux. |
| 29/11 | Khoảng 19:49–19:58 | Trần Văn Toàn | `main` | Cập nhật hồ sơ VM và workflow CI. |
| 29/11 | Tối | Trần Văn Toàn | `main`, `ToanTuan7` | Đồng bộ bản bàn giao `80fd3c7`. |
| 29/11 | Khoảng 21:34 | Trần Văn Toàn | `main` | Đồng bộ bản sửa CI và nhật ký tuần 7–8. |
