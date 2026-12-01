# Tuần 8 — Hoàn thiện bằng chứng và chuẩn bị bảo vệ

- **Thời gian:** 30/11/2026–06/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** Đang thực hiện. Đã nghiệm thu luồng A.8.8 trong lab và đang bổ sung bằng chứng còn thiếu.
- **Cập nhật:** 01/12/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 30/11 | Nối A.8.19 vào cùng nút đánh giá và vòng lặp ReAct chính. Giới hạn công cụ theo từng bước và cho chọn lại tối đa một lần khi đề xuất sai. | Qwen thu trực tiếp phiên bản `base-files`. Báo cáo Edge viện dẫn đúng nguồn. Phiên bản khớp danh mục trong phạm vi một phép kiểm gói. Hồi quy Edge A.8.8/A.8.19 và **8/8 test PostgreSQL** chạy riêng đều đạt. [Báo cáo và trace](../docs/a8-results/a819-react-ui-1130.json) · [Kiểm thử](../docs/CHOT_BAO_VE_A88_A819_A816.md#ổn-định-chọn-công-cụ-và-tích-hợp-tuần-8) |
| 30/11 | Nối báo cáo ReAct A.8.8 với phát hiện và đầu việc khắc phục. Sửa điều hướng khi đổi tài khoản. | Edge mở lại đúng hồ sơ sau tải lại và khi đổi sang tài khoản có quyền. API chặn chạy công cụ trước duyệt. [Truy vết lượt nghiệm thu](../docs/CHOT_BAO_VE_A88_A819_A816.md#nối-lượt-react-với-nháp-khắc-phục-a88) |
| 30/11 | Nghiệm thu trên cùng hồ sơ Linux lab từ phê duyệt, cập nhật và đo lại đến gửi xác minh. | `iso-demo-inventory` đo được **1.0.0 → 1.1.0** trên cùng đích. Agent ghi `REQUEST_REVIEW`. Người xác minh ghi **Cải thiện một phần** và trả về **REWORK** vì còn thiếu bằng chứng quét định kỳ và vá OS. [Biên nhận](../docs/a8-results/a88-react-remediation-receipt-1130.json) · [PDF](../docs/a8-results/a88-react-remediation-verified-1130.pdf) · [Excel](../docs/a8-results/a88-react-remediation-verified-1130.xlsx) |
| 30/11 | Hoàn thiện kịch bản 5 phút, kiểm ZIP chấm mù và rà hồ sơ nguồn A.6.2. | Kịch bản có lời nói, thao tác, phương án dự phòng và ô ghi thời lượng. ZIP khớp SHA-256. Lượt Edge A.8.8 có **0/2 tiêu chí có nhãn chuyên gia hợp lệ**, tỷ lệ để trống. A.6.2 chờ hợp đồng hoặc phụ lục đã ký từ Nhân sự. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) · [Phiếu thu nguồn](../docs/PHIEU_THU_NGUON_38_2911.md) |
| 30/11 | Rà và công khai minh chứng lab cần cho buổi bảo vệ. | PDF, Excel và biên nhận tải từ GitHub khớp SHA-256. Lượt kiểm thử cục bộ mặc định đạt **587 test Python**, bỏ qua 8 test cần DB riêng. **CI Ubuntu và Windows đều đạt.** [Kết quả CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/46447304424) |
| 01/12 | Chốt kịch bản 5 phút theo cùng hồ sơ ReAct A.8.8 đến xác minh. Rà minh chứng, gói chấm mù và thư mục tiếp nhận nguồn. | Trace, biên nhận, PDF và Excel khớp mã truy vết. Kịch bản trình bày **Cải thiện một phần / REWORK**. Hai bộ chấm độc lập đang **0/2** và **0/4**. Chưa có nguồn mới trong 56 manifest tiếp nhận. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) · [Đầu vào còn chờ](../docs/CHOT_BAO_VE_A88_A819_A816.md#đã-xong--minh-chứng--còn-chờ-ai) |
| 01/12 | Rà sáu nguồn lab của A.8.13, A.8.15 và A.8.19. Chuẩn bị hồ sơ theo tiêu chí và xuất lại SoA dự thảo. | Sáu nguồn đọc được và khớp hash. Đã chỉ ra phần bao phủ và đầu vào từng control còn thiếu. Cả ba chờ người đánh giá và quyết định áp dụng. A.6.2 vẫn chờ Nhân sự, A.8.8 vẫn **0/2**. [Bàn giao thẩm định](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) |
| 01/12 | Kiểm lại phiếu trả về, manifest tiếp nhận và trạng thái SoA trước khi thẩm định. | A.8.8 vẫn **0/2** nhãn hợp lệ, để trống số khớp và tỷ lệ. Ba control và A.6.2 chưa có nguồn mới. Fingerprint SoA khớp bản dự thảo nội bộ. Đã ghi đầu vào cần nhận và người phụ trách. [Hồ sơ bàn giao](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) |
| 01/12 | Codex chấm tham khảo gói hai tiêu chí A.8.8 và đối chiếu với đúng lượt Edge gốc. | Codex chấm **2/2**, cùng nhận định thiếu bằng chứng ở **2/2 căn cứ**. Agent chỉ có nhãn cấp control. Codex đã biết kết quả Agent, chấm chuyên gia vẫn **0/2**. SoA giữ dự thảo. [Bảng đối chiếu AI](../docs/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex) |
| 01/12 | Thêm kết luận, căn cứ và phần nguồn thiếu theo từng tiêu chí A.8.8 trong báo cáo lượt Agent. | Lượt Edge mới lưu **Chưa đủ bằng chứng** cho cả hai tiêu chí. Cổng rubric chặn đề xuất sai về vá OS, Qwen sửa ở lần thử lại. Hồi quy Edge A.8.19 đạt. [Nghiệm thu](../docs/NGHIEM_THU_KET_LUAN_TIEU_CHI_A88.md) |
| 01/12 | Khóa gói chấm mù và thử nhận phiếu cho lượt A.8.8 mới. | Ba nguồn gốc và rubric khớp SHA-256. CLI nhận fixture hợp lệ và loại phiếu sai hash. Chưa có phiếu thật, **0/2 tiêu chí có nhãn hợp lệ**, tỷ lệ để trống. [Giao chấm và đối chiếu](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| 01/12 | Chạy bù bộ kiểm thử PostgreSQL trên DB cô lập và rà phiếu A.8.8 trả về. | **8/8 bài đạt**, không lỗi hoặc bỏ qua. ZIP khớp SHA-256, chấm độc lập vẫn **0/2 nhãn hợp lệ** và tỷ lệ để trống. [Lệnh chạy và kết quả](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql) |
| 01/12 | Chạy bù PostgreSQL tại `7061fd2` và rà minh chứng cho demo 5 phút trên mã `106584e`. | **8/8 bài đạt**. Đối chiếu báo cáo Edge, biên nhận, PDF và Excel theo mã lượt. Đã chốt trang kết quả, còn chờ thời lượng diễn tập, kiểm chứng vá OS trên VM thật và phiếu độc lập **0/2**. [Kiểm thử](../docs/CHOT_BAO_VE_A88_A819_A816.md#kiểm-thử-postgresql-bản-demo) · [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) |
| 01/12 | Truy vết A.8.13 và thêm kiểm tra biên nhận gắn đúng bản sao, tài sản, đối tượng và thời điểm. | **4/4 ca Docker** khớp rubric lab. Khôi phục sai bị ghi không đạt ở tiêu chí, thiếu biên nhận trả chưa đủ bằng chứng. SoA giữ dự thảo. [Biên bản và minh chứng](../docs/NGHIEM_THU_KHOI_PHUC_A813_1201.md) |
| 01/12 | Truy nguyên lệch seal A.8.15 và đối chiếu log nguồn với biên nhận trên container thu riêng. | **3/3 ca Docker** khớp dự kiến. Hai sự kiện gửi khớp biên nhận, ca chỉ có log cục bộ ghi thiếu bằng chứng giao nhận. Hồi quy A.8.13 **4/4**. [Biên bản và minh chứng](../docs/NGHIEM_THU_NHAT_KY_A815_1201.md) |
| 01/12 | Đối chiếu danh mục A.8.19 với phiên bản gói thực đo và thử quyền ghi của hai tài khoản lab. | **4/4 ca Docker** khớp dự kiến, gồm danh mục hết hiệu lực và tài khoản ngoài phạm vi có quyền ghi. Đã cập nhật bàn giao ba control. SoA vẫn dự thảo. [Biên bản và minh chứng](../docs/NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md) |
| 01/12 | Nộp sáu nguồn lab của A.8.13, A.8.15 và A.8.19 qua Edge, lưu thẩm định và quyết định áp dụng thử. | SoA 56 dòng ở trạng thái dự thảo, 53 dòng còn chặn. Edge **1/1** và PostgreSQL **8/8** đạt. [Biên bản và SoA](../docs/NGHIEM_THU_SOA_BA_CONTROL_1201.md) |
| 01/12 | Nộp biên nhận khôi phục mới cho A.8.13 và kiểm tra lại bằng tài khoản xác minh thử. | Số dòng chặn **55 → 56 → 55** khi thẩm định mất hiệu lực theo bộ nguồn rồi được cập nhật. Kết luận lưu trước và sau đều **Chưa đủ bằng chứng**. Edge đạt cả ca mới và ca hồi quy. [Bảng trước–sau](../docs/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md) |
| 01/12 | Chốt trang bảo vệ, đối chiếu minh chứng và chạy bù PostgreSQL tại `b32b024`. | **8/8 bài đạt** trên DB cô lập. Trang đầu mối có kịch bản 5 phút, báo cáo ReAct, ca đối chiếu và chặn sai, SoA dự thảo và đầu vào còn chờ. [Trang bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md) |
| 01/12 | Kiểm lại bộ giao chấm A.8.8, đường demo Edge và báo cáo dự phòng. | ZIP đúng nguồn và phiếu trống. Hiện có **0/2 nhãn độc lập hợp lệ**. Edge mở đúng hồ sơ **REWORK**, các tệp dự phòng khớp hồ sơ. **11 bài kiểm thử** giao chấm và kiểm kê đạt. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) |
| 01/12 | Rà chỉ đọc đợt chính và chuẩn bị kỳ kiểm kê 06/12. | Docker khớp baseline. Đợt chính vẫn **37/56 thiếu nguồn ngoài preset**, **56** chờ quyết định áp dụng và **0** thẩm định hiện hành. Chờ hồ sơ A.6.2, A.8.13, A.8.15 và A.8.19 từ chủ nguồn. [Bảng bàn giao](../docs/CHOT_BAO_VE_A88_A819_A816.md#đã-xong--minh-chứng--còn-chờ-ai) |
| 01/12 | Thu thêm một lượt A.8.8 và chuẩn bị lịch kiểm kê hằng ngày riêng. | Đo **105 mục gói** trên đúng container lúc **12:25**, lưu JSON và SHA-256. Lượt thử dùng cảnh báo mô phỏng. Chuỗi ngày bắt đầu **02/12 lúc 13:00**, kỳ Chủ nhật **06/12 lúc 19:15** giữ nguyên. [Bản thu và lịch thử](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#chuỗi-kiểm-kê-hằng-ngày-trong-lab) |
| 01/12 | Chạy thử tiếp nhận hồ sơ vá OS và rà nguồn cho sáu control ưu tiên. | Connector đọc **3/3 tệp fixture**, **4/4 test đạt**. Hyper-V chờ cấp quyền và hồ sơ vá. Sáu control chưa có nguồn mới, đã ghi yêu cầu cụ thể cho chủ nguồn. SoA dự thảo, chấm độc lập A.8.8 **0/2**, demo chờ số đo nói và thao tác. [Yêu cầu nguồn](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md#yêu-cầu-nguồn-ưu-tiên-ngày-0112) |

## Kiểm chứng tự động trên ca lab

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 01/12 | Khóa sáu ca mô phỏng và chạy Qwen qua LangGraph cho hai tiêu chí A.8.8. | Khớp **11/12**, báo thiếu đúng **5/5**, báo thiếu nhầm **0/7**. Hai đề xuất sai ở cùng tiêu chí vá OS bị chặn. Chấm độc lập vẫn **0/2**. [Bảng kết quả, lệnh chạy và trace](../docs/KIEM_CHUNG_TU_DONG_A88_LAB_1201.md) |
| 01/12 | Truy vết A88-LAB-06 và truyền riêng biên nhận, phép đo sau và kết quả kiểm tính hợp lệ vào Qwen. | Ca 06 trả đúng **Không đạt** ngay lần đầu. Bộ sáu ca chạy lại khớp **10/12**, hai tiêu chí chuyển rà. Bốn ca mới khớp **7/8**, một tiêu chí chuyển rà. [Bảng trước–sau và kết quả ca mới](../docs/KIEM_CHUNG_SUA_A88_LAB_06_1201.md) |
| 01/12 | Dùng rubric chốt trực tiếp tiêu chí A.8.8 khi hồ sơ thiếu, sai đích hoặc còn mâu thuẫn. Chạy lại hai bộ đã khóa và Edge. | Ca 06 vẫn đúng. Qwen lần đầu khớp **7/7** và **5/5**. Rubric chốt **5** và **3** tiêu chí. Pipeline khớp **12/12** và **8/8**, Edge tải báo cáo thành công. [Kết quả hồi quy và trace](../docs/HOI_QUY_THIEU_BANG_CHUNG_A88_1201.md) |

## Theo dõi công việc tuần 8

- [x] Nghiệm thu luồng phê duyệt, cập nhật, đo lại và xác minh trên cùng hồ sơ ReAct A.8.8 trong đợt Linux lab. Kết luận **Cải thiện một phần**, đầu việc chuyển về **REWORK** để bổ sung bằng chứng. [Kết quả và báo cáo trước–sau](../docs/CHOT_BAO_VE_A88_A819_A816.md#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)
- [ ] Thu nguồn cho 37 control còn thiếu, thay nguồn A.6.2 và hoàn thiện thẩm định, quyết định áp dụng, phê duyệt SoA. [Điều kiện duyệt](../docs/DIEU_KIEN_DUYET_SOA_56.md)
- [ ] Chốt rubric và thu phiếu chấm độc lập cho hai bộ A.8.8. Xác nhận mô hình đối chứng và quyền sử dụng bộ bốn ca trước khi chạy.
- [ ] Thu kiểm kê kỳ **06/12/2026 lúc 19:15 giờ Việt Nam**. Ca vá OS chờ VM được cấp quyền, mã bản vá và phiếu duyệt. Khi đủ bằng chứng, gửi xác minh lại đầu việc A.8.8 đang REWORK. [Hồ sơ lab](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Diễn tập trọn 5 phút và ghi thời lượng thực tế gồm lời nói và thao tác. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

## Đồng bộ GitHub

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
| --- | --- | --- | --- | --- |
| 30/11 | 20:36, 20:52, 22:10, 22:19 | Trần Văn Toàn | `main` | Đồng bộ A.8.19 và ổn định ReAct (`fbf04fd`), tài liệu bảo vệ (`b82a686`), nghiệm thu A.8.8 kèm báo cáo và biên nhận (`6f2602f`), chuẩn hóa nhật ký tuần 8 (`39436db`). |
| 01/12 | 08:17 | Trần Văn Toàn | `main` | Đồng bộ kịch bản bảo vệ và kết quả rà gói chấm, hồ sơ nguồn tuần 8 (`9c6390c`). |
| 01/12 | 10:05 | Trần Văn Toàn | `main` | Đồng bộ bản demo tuần 8, kiểm chứng A.8.8 và nghiệm thu lab A.8.13, A.8.15, A.8.19 (`97a7166`). |
