# Tuần 9 — Hoàn thiện thẩm định và hồ sơ bảo vệ

- **Thời gian** — 07/12/2026–13/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái** — Đang thực hiện. Đã nghiệm thu nhóm việc kỹ thuật tuần 9.
- **Cập nhật** — 08/12/2026.

## Việc đã làm và kết quả

| Ngày | Đã làm | Kết quả |
| --- | --- | --- |
| 07/12 | Rà biên nhận và tài liệu tham chiếu của `zlib1g`, đọc lại phiên bản trên container. Kiểm kho tiếp nhận và xuất SoA dự thảo từ API đợt chính. | Biên nhận và sáu tài liệu cùng khớp SHA-256. Gói vẫn ở phiên bản `1:1.2.13.dfsg-1+deb12u1` và đầu việc **Chờ xác minh**. Kho tiếp nhận có 56 manifest trống. SoA dự thảo còn **37/56** control thiếu nguồn ngoài preset, **0** thẩm định hiện hành và **0** quyết định áp dụng. [Hồ sơ gói](../docs/A88_DOI_CHIEU_DEBIAN_1201.md#biên-nhận-nâng-một-gói-đã-duyệt-ngày-0112) · [Nguồn cần bổ sung](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) |
| 08/12 | Chuẩn hóa cài mới và CI. Nghiệm thu bàn giao laptop, đào tạo A.6.3/A.6.8, chạy lại lượt gián đoạn và đo lại A.8.8. Cập nhật AC01–AC15. Phân tích 20 ca M4 lệch, sửa cổng rubric, đối chiếu trên bộ mới và bổ sung đoạn H08/H03 vào kịch bản 5 phút.<br>**Kiểm chứng bổ sung.** Thử cách diễn đạt tiếng Việt cho AC06 và kiểm tra lại lỗi viện dẫn H03.<br>**SoA trên lab.** Nghiệm thu A.8.13, A.8.15 và A.8.19 từ nguồn qua thẩm định, quyết định áp dụng đến SoA.<br>**Bảo vệ.** Rà lại nguồn đợt chính và hồ sơ A.8.8 REWORK. Chốt đường demo và chuẩn bị các tab Edge để diễn tập. | Clone sạch tải được báo cáo, CI và PostgreSQL đạt **3/3 job** và **8/8 bài**. Ca đào tạo ghi **1/3 → 3/3 ý** và chặn hoàn thành sớm. A.8.8 đo lại **1.1.0 ở 3/3 ca** sau duyệt mô phỏng, ca đo vẫn **1.0.0** giữ đầu việc mở. Mốc gốc M1–M4 **120/120 · 72/120 · 72/120 · 100/120**. M4 sau sửa đạt **120/120** khi hồi quy và **27/36 → 35/36** trên bộ mới. Đoạn demo 40 giây nối kết luận với hai trace, đã kiểm đường dẫn và **33 bài kiểm thử**. [Ca đào tạo](../docs/NGHIEM_THU_DAO_TAO_A63_A68.md) · [Benchmark](../docs/KIEM_CHUNG_M1_M4_TUAN_09.md) · [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) · [Bảng nghiệm thu](../docs/ACCEPTANCE.md)<br>**AC06 và H03.** Sau sửa AC06, đủ ý, thiếu một ý và diễn đạt tương đương đều **2/2** mỗi nhóm. Ba cặp cùng nghĩa được chấm nhất quán, ba câu mới đạt **3/3**. Lỗi H03 tái diễn **0/3** ở bộ có chủ đích và **0/5** ở bộ 36 ca mới, giữ mốc **35/36** của bộ trước. [AC06](../docs/NGHIEM_THU_DAO_TAO_A63_A68.md) · [Trace H03](../docs/KIEM_TRA_TAI_DIEN_H03_91223.md)<br>**SoA trên lab.** A.8.13 khôi phục đúng bản sao và khớp SHA-256. A.8.15 xác nhận sự kiện đến máy thu, ca đối chứng thiếu bản ghi tại đích. A.8.19 đối chiếu gói, danh mục và quyền ghi trong phạm vi thử. VERIFY sửa lỗi nhận danh mục hết hiệu lực, đạt **8/8** tiêu chí trên bốn ca cũ và **10/10** trên năm ca tổng hợp mới, so với **7/10** của Qwen gốc và VERIFY cũ. Dòng SoA của từng ca truy được nguồn, thẩm định và quyết định của vai trò thử. [A.8.13](../docs/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md) · [A.8.15](../docs/NGHIEM_THU_NHAT_KY_A815_1201.md) · [A.8.19](../docs/NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md)<br>**Bảo vệ và đợt chính.** Edge mở được A.8.8 từ ReAct đến biên nhận trước–sau và kết luận **Cải thiện một phần / REWORK**, cùng hai ca A.8.19 T01–T02 để đối chiếu thời điểm hết hạn. Đã xếp tab và chuẩn bị đồng hồ, chờ Toàn bấm giờ cả lời nói và thao tác. A.8.8 còn **0/2** nhãn độc lập hợp lệ, `zlib1g` vẫn **Chờ xác minh**. SoA đợt chính vẫn dự thảo, còn **37/56** control thiếu nguồn ngoài preset. [Kịch bản](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) · [Nguồn đợt chính](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) |

## Theo dõi công việc tuần 9

- [ ] Thu phiếu chấm độc lập cho hai tiêu chí A.8.8 của lượt `a8cb2edc`. [Quy trình nhận phiếu](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- [ ] Xác minh đầu việc `zlib1g` theo biên nhận và phép đo lại. Người có quyền ghi kết luận cho phạm vi một gói trên container Debian lab. [Hồ sơ gói và biên nhận](../docs/A88_DOI_CHIEU_DEBIAN_1201.md)
- [ ] Bổ sung bằng chứng cho A.8.8 đang **REWORK**. Cần lịch sử quét đúng phạm vi và hồ sơ vá OS gồm VM được cấp quyền, mã bản vá, phiếu duyệt và bằng chứng trước–áp dụng–sau. Kỳ 06/12 đã có bản kiểm kê gói trong lab dùng cảnh báo mô phỏng. [Bảng theo dõi và hồ sơ VM](../docs/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- [ ] Thu nguồn vận hành cho SoA dự thảo. Ưu tiên hồ sơ Nhân sự A.6.2, sao lưu và khôi phục A.8.13, log tại máy thu A.8.15, danh mục và hồ sơ quyền hoặc thay đổi A.8.19. [Yêu cầu theo bộ phận](../docs/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md)
- [ ] Diễn tập bảo vệ và ghi thời lượng thực tế gồm cả lời nói và thao tác. [Kịch bản 5 phút và minh chứng](../docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

## Đồng bộ GitHub

Các lượt push cùng buổi được gộp theo khoảng giờ UTC+7, làm tròn đến giờ. [GitHub Activity](https://github.com/ToanTranVan03/ISO27001-AI-Agent/activity)

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
| --- | --- | --- | --- | --- |
| 08/12 | Sáng, 08h–12h | Trần Văn Toàn | `main` | Cài sạch, CI, luồng React, đo lại A.8.8, AC01–AC15 và benchmark M4. [Commit](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/9c68acc...128e52c) |
| 08/12 | Tối, 19h–22h | Trần Văn Toàn | `main` | Kiểm AC06 và H03, nghiệm thu SoA lab, sửa VERIFY A.8.19, chốt đường demo và đồng bộ nhật ký. [Commit kỹ thuật](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/128e52c...61f690d) · [CI demo](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48075556195) |
