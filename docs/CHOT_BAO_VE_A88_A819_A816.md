# Nhóm 11 · Trang kết quả bảo vệ

[Kịch bản 5 phút](#kịch-bản-5-phút) · [Nhật ký tuần 8](../ke_hoach_nhat_ky_tuan/TUAN_08.md)

| Minh chứng | Kết quả và phạm vi |
| --- | --- |
| **A.8.8 · ReAct qua React** | Lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` đọc nguồn đã lưu, chọn hai phép đọc trực tiếp trên container Debian `08b11382ce92` và xuất báo cáo cùng mã lượt. Hai nguồn LIVE có thời điểm, mã tài sản và SHA-256. Kết luận **Chưa đủ bằng chứng** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Đồ thị **19,360 s**, thao tác Edge sau đăng nhập **22,711 s**. [Báo cáo gốc](a8-results/a88-react-ui-acceptance-2911.json) |
| **A.8.19 · Đối chiếu kỹ thuật** | **3/3** tình huống khớp ở phép kiểm một gói `base-files`. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Tham chiếu dùng `dpkg-query` kết hợp so danh mục. Chưa tổng hợp cấp control. [Báo cáo hai bên](a8-results/a819-debian-comparison-2911/comparison.json) |
| **A.8.19 · ReAct qua React** | Lượt Edge `c35d3acc-e41a-42d8-a960-1ab7d1797073`. Qwen2.5:7b chọn đọc danh mục đã khóa rồi chọn đo `base-files` trực tiếp. Phiên bản `12.4+deb12u15` khớp danh mục. Kết quả chỉ áp dụng cho tiêu chí đại diện của một gói. [Báo cáo và trace](a8-results/a819-react-ui-1130.json) |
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
3. **2:15–3:30** — Mở báo cáo A.8.19, chỉ quyết định đọc danh mục, phép đọc LIVE và hai mã viện dẫn. Nói “Phiên bản gói khớp danh mục. Đây là một tiêu chí đại diện”. Chuyển sang bảng ba tình huống của runner, chỉ 3/3, 1/1 và 0/2.
4. **3:30–4:30** — Mở A.8.16. Chỉ hai dữ kiện Qwen đã đọc, quy tắc rubric và lỗi hệ thống lưu khi chặn.
5. **4:30–5:00** — Đọc riêng ba kết quả: 214/216 khớp thiết kế, 3/3 kỹ thuật A.8.19, 0/2 nhãn chuyên gia A.8.8. Nếu lab hoặc Ollama không sẵn sàng, mở báo cáo Edge gốc và lần lượt chỉ các phần đã lưu.

Còn chờ phiếu chấm độc lập, bằng chứng quét định kỳ và hồ sơ vá OS trên VM. Kết quả A.8.19 đã đo kỹ thuật bằng Debian. Lynis/OpenSCAP chưa có lượt đo tương đương.

**Hồi quy 29/11:** Lượt Edge `10feae20-5623-41ce-aa40-a4c2c8f3e55b` thu hai nguồn LIVE, mở và tải báo cáo cùng mã lượt. Đồ thị 19,032 giây, thao tác Edge 20,821 giây. [Báo cáo](a8-results/a88-edge-after-a819-2911.json) · [Biên nhận](a8-results/a88-edge-after-a819-receipt-2911.json)

## Nghiệm thu ngày 30/11

- Lượt A.8.19 thành công từ nút **Agent đánh giá hồ sơ đã thu**. Thu nguồn **0,157 s**, đồ thị **16,984 s**, mở và tải báo cáo **0,459 s**, thao tác Edge sau đăng nhập **18,524 s**. Các khoảng đo lồng nhau. Kịch bản 5 phút gồm cả lời trình bày, thời gian Edge chỉ đo thao tác tự động. [Biên nhận](a8-results/a819-react-ui-receipt-1130.json)
- Lượt đầu chọn công cụ chưa được cấp trong bước hiện hành, dừng an toàn và ghi thiếu bằng chứng. Bản sửa giới hạn hướng dẫn theo bước hiện hành và chuyển thông tin danh mục đã khóa cho Qwen. [Trace lần đầu](a8-results/a819-react-ui-first-attempt-1130.json)
- Hồi quy A.8.8 lần đầu chạy đồng thời với A.8.19. Qwen đề nghị một công cụ ngoài danh sách sau phép đo gói, hệ thống chặn. Khi chạy riêng, lượt `5896c5ac-9896-458b-9aa9-600eb5344ca6` thu đủ hai nguồn LIVE và tải đúng báo cáo. Đồ thị **19,937 s**, Edge sau đăng nhập **21,811 s**. Cả hai lần giữ kết luận **Chưa đủ bằng chứng**. [Lần đầu](a8-results/a88-react-regression-first-attempt-1130.json) · [Lần chạy riêng](a8-results/a88-react-regression-1130.json) · [Biên nhận](a8-results/a88-react-regression-receipt-1130.json)
- Năm test fixture kiểm phiên bản khớp, ngoài danh mục, đề xuất trái rubric, thiếu danh mục và chặn sai đợt/sai tài sản. Toàn bộ pytest chạy với bộ phụ thuộc CI đã có: **578 đạt, 8 bỏ qua** vì phiên này thiếu biến kết nối riêng cho nhóm test PostgreSQL. Hai lượt Edge vẫn dùng FastAPI và PostgreSQL thử thật. Frontend lint và build đạt, build có cảnh báo kích thước bundle.
- Đọc trace theo thứ tự `read_configuration` → `live_a819_package` → đề xuất Qwen → cổng kiểm tra phiên bản và viện dẫn. Hai nguồn trong báo cáo gồm danh mục `WEB-f45da753263383b4e54e4edf2ae1720d` và phép đo `LIVE-A819-32da3e23df428d511dd1`.
- Đợt chạy dùng PostgreSQL thử được dọn sau khi tải báo cáo. Mở JSON đã lưu để trình bày ngoại tuyến. Lệnh dưới đây tự tạo đợt mới và mở Edge khi có Docker lab đúng tài sản, PostgreSQL cục bộ, Ollama Qwen2.5:7b và frontend đã build. Dùng tên đầu ra mới mỗi lần.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --headed --output work/a819-edge-demo-new.json
```

- Chấm chuyên gia của lượt Edge A.8.8 gốc vẫn **0/2**. Người chấm nhận ZIP có đúng ba tệp nguồn, rubric, manifest và phiếu trống. SHA-256 `55d7de1b650e43d09367192db87255fbd1fd1b21bad6d60f32da80d69988e844`. Chỉ gửi ZIP, giữ trang kết quả cho buổi trình bày.
- Hai tiêu chí gốc đều thiếu bằng chứng theo kết luận Agent. Các chỉ số khớp chuyên gia, phát hiện thiếu đúng, báo thiếu nhầm và thời gian người chấm chờ phiếu hợp lệ. Bộ bốn ca A.8.8 trước đó có hồ sơ riêng.
- Mốc trao đổi dùng tin nhắn giảng viên để chốt vòng lặp LangGraph chính, đối chiếu cùng đối tượng và demo 5 phút. Hai bản chép Thoại 045 và chieu281126 giúp xác định phần cần trình bày. Tên thiết bị và mô hình đối chứng trong các đoạn nghe chưa rõ vẫn cần xác nhận.
- Toàn thu kỳ kiểm kê **06/12/2026 lúc 19:15 (UTC+7)** theo phạm vi đã xác nhận. Các lượt ngoài lịch giữ riêng với nguồn cảnh báo mô phỏng. Quản lý lab cung cấp VM, mã bản vá và phiếu duyệt trước khi thử vá OS. Khi đủ bằng chứng, Toàn gửi lại và Tú thẩm định. [Hồ sơ REWORK](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- Phạm vi 56 control dùng ma trận hiện hành. 37 control cần nguồn ngoài preset và A.6.2 cần hồ sơ điều khoản lao động có nội dung đọc được từ chủ hồ sơ nhân sự. Các chủ nguồn theo từng control được liệt kê trong gói yêu cầu. Người phụ trách ghi quyết định áp dụng và thẩm định trước khi duyệt SoA. [Nguồn cần bổ sung](YEU_CAU_NGUON_56_HIEN_HANH.md) · [SoA dự thảo](a8-results/soa56-defense-draft-2911.json)
