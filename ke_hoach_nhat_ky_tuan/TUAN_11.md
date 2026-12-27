# Tuần 11 — Hoàn thiện báo cáo và chuẩn bị nộp đồ án

- **Thời gian:** 21–27/12/2026 (thứ Hai–Chủ nhật).
- **Cập nhật:** 27/12/2026, giờ Việt Nam.
- **Mục tiêu:** Chốt báo cáo Word/PDF, slide thuyết trình, video và bộ source theo yêu cầu nộp bài.
- **Chuyển tiếp:** [Nhật ký tuần 10](TUAN_10.md). Giữ nguyên các kết quả và giới hạn nghiệm thu đã ghi; không coi việc nộp báo cáo là hoàn thành các AC còn thiếu.

## Theo dõi công việc

- [ ] Rà nội dung báo cáo đồ án, đối chiếu số liệu với minh chứng và phiên bản mã nguồn.
- [ ] Chỉnh trình bày Word: mục lục, số trang, bảng biểu, hình ảnh, tài liệu tham khảo và phụ lục.
- [ ] Xuất PDF, mở lại kiểm tra bố cục và nội dung.
- [ ] Chốt PowerPoint thống nhất với báo cáo, ghi rõ phạm vi mô phỏng và hạn chế.
- [ ] Kiểm tra video, phụ đề và các liên kết demo/minh chứng.
- [ ] Chuẩn bị bộ source và hướng dẫn chạy; loại thông tin đăng nhập, dữ liệu riêng và tệp tạm khỏi bộ nộp.
- [ ] Nộp báo cáo, slide và các tệp theo yêu cầu; lưu xác nhận nộp thực tế.

## Công việc và kết quả thực tế

Chỉ bổ sung khi có kết quả đã kiểm; chưa ghi nhận việc nộp bài hoặc thời lượng diễn tập.

| Ngày | Công việc đã hoàn thành | Tệp hoặc minh chứng |
| --- | --- | --- |
| 23/12 | Tách ba nhóm reader theo cấu trúc nguồn; bổ sung tóm tắt quan sát, thử lại có giới hạn và phản hồi thiếu nguồn sau VERIFY. React hiển thị lựa chọn và dữ kiện đã đọc. | [Kết quả và giới hạn](../docs/REACT_MULTITOOL_1223.md) |
| 23/12 | Nghiệm thu A.6.3 v3: 10 tình huống/11 lượt Edge với Qwen, 50 nhân viên/lượt; bổ sung đúng nguồn theo hash, đánh giá lại, xuất JSON/PDF/Excel và reload. Kiểm riêng điểm nhận thức theo chính sách nghiên cứu. | [Hướng dẫn A.6.3](../docs/archive/A63_AWARENESS_V3.md) |
| 23/12 | Chạy ba cấu hình trên 20 ca phát triển, phát lại và 20 snapshot held-out mới; held-out đều khớp 20/20 nhãn thiết kế. Stress v1 giữ 8/9, có một lỗi nhãn tham chiếu được ghi rõ. Không thấy đọc sau VERIFY trong bộ mới; không sửa số liệu cũ. | [Số liệu thực nghiệm](../docs/week11-multitool-summary.json) |
| 23/12 | Kiểm hash 56 báo cáo ABC cũ, bổ sung A.6.3 và kiểm lại viện dẫn A.8.28: phủ tích lũy 113/113 dòng có báo cáo mẫu. Xuất HTML, Markdown, Excel và hai video Full HD kèm SRT/lời thoại; giữ dữ liệu chi tiết ở work/. | [Ma trận và giới hạn](../docs/MA_TRAN_56_CONTROL.md); `work/week11-delivery-20261223/` |
| 27/12 | Tạo nhánh rà soát và merge `KhoaTuan11` vào `fix/phan-bien-2612` (chưa merge vào main). Đã chạy Lynis 3.1.7 thật trên `iso-a8-lab` (hardening index 62, 229 phép kiểm, bảng 8 phép kiểm đối chiếu Agent, [báo cáo](../docs/DOI_CHIEU_LYNIS_LAB_A8.md)); gói chấm ngoài nhóm sáu tiêu chí đã chuẩn bị, chưa có nhãn. Chạy Qwen trên 6 ca khó × 3 lượt: 0/18 đọc cố định, 6/18 ReAct một lượt, 6/18 ReAct thu lại; vòng thu lại 18/18, không tăng độ chính xác so với một lượt. | [Đối chứng và giới hạn](../docs/REACT_MULTITOOL_1223.md#pha-22--bộ-ca-khó-react-lặp-ba-lần--27122026); [gói A.8](../docs/a8-validation-artifacts/goi-cham-chuyen-gia-a8/); nhánh `fix/phan-bien-2612` |

Chuyên gia AC06 **0/27**, A.8.8 **0/2**, checklist **11/15 PASS** giữ nguyên.
Độ phủ báo cáo không phải tỷ lệ Đạt ISO. Chưa diễn tập bấm giờ hoặc ghi nhận nộp bài.

## Theo dõi nộp bài

| Hạng mục | Trạng thái | Ngày giờ nộp / xác nhận |
| --- | --- | --- |
| Báo cáo Word/PDF | Chờ nộp bản cuối; chưa ghi nhận nộp | — |
| Slide PowerPoint | Chờ nộp bản cuối; chưa ghi nhận nộp | — |
| Video demo | Chưa ghi nhận nộp | — |
| Source và hướng dẫn chạy | Chưa ghi nhận nộp | — |

## Đồng bộ GitHub

**23/12:** Đồng bộ main theo các nhóm ReAct, giao diện trace, A.6.3, hồi quy locator
và tài liệu tuần 11. Giữ log, phiếu, dữ liệu thử và video ngoài Git.
[GitHub Actions theo từng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions).
