# Nghiệm thu React → LangGraph → báo cáo A.8.8

Mốc trước khi sửa: `5b433b2`, `c13e97c`, [trace V4](../../a8-results/a88-react-lab-v4-2911.json).

**Đạt trên Edge.** Mã lượt **`032917c6-262d-4d02-af28-88ed8adfa387`** xuyên suốt từ thao tác bấm nút tới báo cáo ISO/IEC 27001:2022 theo control. React dùng FastAPI, PostgreSQL thử nghiệm riêng và Qwen2.5:7b thật. Đợt thử chỉ nạp một bản kiểm kê cũ của tài sản `08b11382ce92`. Artifact giữ bản thu, thời điểm, hash và mã tài sản. Runner xóa database thử sau khi chạy và số bản ghi của các bảng được theo dõi ở DB chính giữ nguyên.

| Bước LangGraph | Bằng chứng |
| --- | --- |
| `read_probe_receipts` | Đọc `WEB-d755782d3355988b69fce1647d8b5abf`. Chỉ cung cấp hiện trạng kiểm kê của container. |
| `live_package_versions` | Qwen chọn đọc tiếp, sinh `LIVE-A88-b9a1e48809249f38de5f`. |
| `live_os_configuration` | Qwen chọn đọc nhận diện Debian, sinh `LIVE-A88-8603d879ae3fe24b2790`. |
| Mở và tải báo cáo | React tải báo cáo của đúng mã lượt. Cả hai mã LIVE được viện dẫn. Test tính lại SHA-256 và kiểm mã tài sản cùng thời điểm từ dữ liệu bên dưới mỗi mã nguồn. |

Kết luận hiển thị **Chưa đủ bằng chứng** vì còn thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Báo cáo xuất không chứa nhận định về chậm hơn 7 ngày. Lỗi suy luận cũ phát sinh khi Qwen suy ra thời gian áp dụng từ kiểm kê và biên nhận ứng dụng, trong khi rubric yêu cầu mốc phát hành/áp dụng của bản vá OS. [Trace cũ V2](../../a8-results/a88-react-lab-v2-2911.json).

| Thời gian đo | Kết quả |
| --- | ---: |
| Thu nguồn, cộng thời gian ba công cụ | 0,328 giây |
| Đồ thị, gồm thu nguồn và suy luận | 19,360 giây |
| Mở báo cáo đến tải và đối chiếu tệp | 0,325 giây |
| Thao tác Edge từ mở đúng đợt tới kiểm báo cáo | 22,711 giây |

Tổng thời gian trên là thao tác tự động sau đăng nhập. Phần giải thích miệng dành riêng trong kịch bản 5 phút.

[Báo cáo JSON và trace](../../a8-results/a88-react-ui-acceptance-2911.json) · [Biên nhận runner](../../a8-results/a88-react-ui-receipt-2911.json).

## Đối chiếu cùng tài sản và phạm vi

[Ma trận từng phép đọc, mẫu số và mẫu tin nhắn mời chấm](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md).

[Bảng rà tương đương Lynis/OpenSCAP](KE_HOACH_DOI_CHIEU_KY_THUAT_LINUX.md). Trong phần kết quả của demo, trình bày phần kiểm kê gói có thể đối chiếu ở cấp dữ kiện và lý do hai tiêu chí hiện chưa có mẫu số kỹ thuật.

Khóa ba nguồn đã dùng trên tài sản `08b11382ce92`, phép đọc trực tiếp ngày 29/11/2026 khoảng 20:50 giờ Việt Nam và rubric nghiên cứu `a88-collab-rubric-v1` cho hai tiêu chí. Gửi riêng `Goi-doi-chieu-A88-cung-tai-san-2911.zip` (file local) cho người có chuyên môn chưa xem kết quả của lượt này. Gói SHA-256 `55d7de1b650e43d09367192db87255fbd1fd1b21bad6d60f32da80d69988e844`. Nhờ người chấm ghi kết luận từng tiêu chí, viện dẫn, lý do, giờ mở và khóa phiếu, cùng khai báo tiếp xúc kết quả.

| Chỉ số mới | Mẫu số và hiện trạng |
| --- | --- |
| Khớp chuyên gia | 0/2 tiêu chí có nhãn hợp lệ. Tỷ lệ để trống. |
| Control đúng/sai | 0/1 control đủ căn cứ đối chiếu. Chưa tính đúng/sai. |
| Báo thiếu đúng lúc và báo thiếu nhầm | Chưa có mục tham chiếu hợp lệ để xác định mẫu số cho cả hai. |
| Thời gian | Agent 19,360 giây trên lượt trên. Chấm tay sẽ tính từ mở gói đến khóa phiếu. Chưa đo thời gian người chấm. |

Chưa có bản chạy Lynis/OpenSCAP trên đúng container. Cần công cụ và profile chạy được trên môi trường cô lập được cấp quyền, kèm ánh xạ từng kiểm tra sang cùng tiêu chí. Kết quả lịch sử giữ riêng **214/216 lượt trên 108 ca** và **đối chiếu AI 4/4**.

## Demo 5 phút

Trong phần kết quả, mở [ba ca đối chiếu Debian A.8.19](../../DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) và nêu 3/3 ca khớp ở một phép kiểm gói. Giữ riêng trạng thái 0/2 nhãn chuyên gia A.8.8.

1. **0:00–0:30** — Mở đợt A.8.8 thử nghiệm. Chỉ tài sản Linux đã ràng buộc và một nguồn đầu.
2. **0:30–2:00** — Bấm **Agent đánh giá hồ sơ đã thu**, nêu mã lượt và mở **Nguồn viện dẫn và dấu vết gọi công cụ**. Chỉ hai lần thu trực tiếp.
3. **2:00–3:45** — Bấm **Mở báo cáo lượt này** → **Tải báo cáo lượt JSON**. Dò lại mã lượt, hai mã LIVE và thông tin đối tượng, giờ đo.
4. **3:45–5:00** — Mở bảng đối chiếu. Nêu 19,360 giây chạy đồ thị và 22,711 giây thao tác Edge sau đăng nhập. Chỉ phạm vi hai phép đọc hiện trạng, 0/2 nhãn chuyên gia và 0/1 control đủ căn cứ đối chiếu. Giải thích lỗi suy luận 7 ngày ở lượt V2 riêng nếu được hỏi. Dự phòng bằng báo cáo React đã tải và trace V4.

Chạy lại từ thư mục gốc với Docker lab, Qwen và Edge sẵn sàng:

```powershell
npm.cmd --prefix frontend-react run build
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a88-react-only --output work/a88-react-ui-new.json
```

Hai điểm đứt đã sửa: giao diện giữ mã job để mở báo cáo tương ứng, và runner khởi tạo hồ sơ doanh nghiệp cùng bảng tiến độ control của đợt mới trước khi bấm trên React. Lượt đầu và lượt thứ hai giữ trong thư mục `work/` để truy lại log.
