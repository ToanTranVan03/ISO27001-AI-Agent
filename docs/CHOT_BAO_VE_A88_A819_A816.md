# Nhóm 11 · Trang kết quả bảo vệ

[Kịch bản 5 phút](#kịch-bản-5-phút) · [Nhật ký tuần 7](../ke_hoach_nhat_ky_tuan/TUAN_07.md)

| Minh chứng | Kết quả và phạm vi |
| --- | --- |
| **A.8.8 · ReAct qua React** | Lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` đọc nguồn đã lưu, chọn hai phép đọc trực tiếp trên container Debian `08b11382ce92` và xuất báo cáo cùng mã lượt. Hai nguồn LIVE có thời điểm, mã tài sản và SHA-256. Kết luận **Chưa đủ bằng chứng** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Đồ thị **19,360 s**, thao tác Edge sau đăng nhập **22,711 s**. [Báo cáo gốc](a8-results/a88-react-ui-acceptance-2911.json) |
| **A.8.19 · Đối chiếu kỹ thuật** | **3/3** tình huống khớp ở phép kiểm một gói `base-files`. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Tham chiếu dùng `dpkg-query` kết hợp so danh mục. Chưa tổng hợp cấp control. [Báo cáo hai bên](a8-results/a819-debian-comparison-2911/comparison.json) |
| **A.8.16 · Cổng rubric** | Hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng đề xuất thiếu bằng chứng. Rubric xác định hai tiêu chí được thử không đạt. Cổng lưu `RubricConclusionMismatch` và để trống kết luận. [Bảng truy vết](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Chấm chuyên gia · Edge A.8.8** | **0/2 tiêu chí có nhãn hợp lệ**, tỷ lệ để trống. ZIP đã xác minh hash, rubric và hai dòng phiếu trống. `Goi-doi-chieu-A88-cung-tai-san-2911.zip` (file local) |
| **Lịch sử nghiên cứu** | **214/216 lượt trên 108 ca** khớp đáp án thiết kế. **AI tham khảo 4/4** thuộc bộ bốn ca A.8.8 khác, với điều kiện Codex đã xem kết quả máy. [Bảng kết quả lịch sử](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |

## A.8.19 · Bảng đã kiểm với báo cáo gốc

Ba ca dùng cùng bản sao Debian `9ba9bb4b1851`. Hash trạng thái gói và OS giữ nguyên qua lượt đo. Đã đối chiếu hash danh mục đã khóa, mã tài sản, phiên bản thực đo, mã nguồn Agent viện dẫn và kết quả của cả hai bên.

| Tình huống | Phiên bản cài | Phiên bản duyệt | Agent / tham chiếu | Toàn đồ thị | Lệnh đọc qua Docker |
| --- | --- | --- | --- | ---: | ---: |
| Được duyệt | `12.4+deb12u15` | `12.4+deb12u15` | Đạt / Đạt | 7,875 s | 0,109 s |
| Ngoài danh mục | `12.4+deb12u15` | `12.4+deb12u14` | Không đạt / Không đạt | 3,094 s | 0,094 s |
| Thiếu danh mục | `12.4+deb12u15` | Thiếu | Chưa đủ bằng chứng / Chưa đủ bằng chứng | 3,078 s | 0,063 s |

Hai cột thời gian đo các đoạn khác nhau. Báo cáo chỉ trình bày thời gian từng bên trong phạm vi đo tương ứng. [Quy tắc ánh xạ và lệnh chạy lại](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md)

## Kịch bản 5 phút

1. **0:00–0:30** — Mở đúng đợt A.8.8 và nêu đích Linux đã khóa.
2. **0:30–2:15** — Bấm đánh giá, theo dõi mã job, đọc hai lần thu thêm trong trace rồi mở báo cáo theo đúng mã. Chỉ hai mã LIVE và giải thích vì sao A.8.8 còn thiếu bằng chứng.
3. **2:15–3:30** — Mở bảng A.8.19, trình bày ba tình huống và mẫu số 3/3, 1/1, 0/2. Nêu rõ đây là phép kiểm một gói.
4. **3:30–4:30** — Mở A.8.16. Chỉ hai dữ kiện Qwen đã đọc, quy tắc rubric và lỗi hệ thống lưu khi chặn.
5. **4:30–5:00** — Đọc riêng ba kết quả: 214/216 khớp thiết kế, 3/3 kỹ thuật A.8.19, 0/2 nhãn chuyên gia A.8.8. Nếu lab hoặc Ollama không sẵn sàng, mở báo cáo Edge gốc và lần lượt chỉ các phần đã lưu.

Còn chờ phiếu chấm độc lập, bằng chứng quét định kỳ và hồ sơ vá OS trên VM. Kết quả A.8.19 đã đo kỹ thuật bằng Debian. Lynis/OpenSCAP chưa có lượt đo tương đương.

**Hồi quy sau thay đổi LangGraph:** Edge đạt trên đợt PostgreSQL cô lập. Lượt mới `10feae20-5623-41ce-aa40-a4c2c8f3e55b` thu hai nguồn LIVE, mở và tải đúng báo cáo theo mã lượt. Đồ thị 19,032 giây, thao tác Edge 20,821 giây. Kết luận vẫn **Chưa đủ bằng chứng**. Runner đã dọn DB thử, số bản ghi các bảng được theo dõi trong DB chính giữ nguyên. [Báo cáo hồi quy](a8-results/a88-edge-after-a819-2911.json) · [Biên nhận](a8-results/a88-edge-after-a819-receipt-2911.json)
