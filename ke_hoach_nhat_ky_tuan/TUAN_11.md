# Tuần 11 — Hoàn thiện báo cáo và chuẩn bị nộp đồ án

- **Thời gian:** 21–27/12/2026 (thứ Hai–Chủ nhật).
- **Cập nhật:** 29/12/2026, giờ Việt Nam.
- **Mục tiêu:** Chốt báo cáo Word/PDF, slide thuyết trình, video và bộ source theo yêu cầu nộp bài.
- **Chuyển tiếp:** [Nhật ký tuần 10](TUAN_10.md). Giữ nguyên các kết quả và giới hạn nghiệm thu đã ghi; không coi việc nộp báo cáo là hoàn thành các AC còn thiếu.

## Theo dõi công việc

- [x] Rà nội dung báo cáo đồ án, đối chiếu số liệu với minh chứng và phiên bản mã nguồn.
- [x] Chỉnh trình bày Word: mục lục, số trang, bảng biểu, hình ảnh, tài liệu tham khảo và phụ lục.
- [x] Xuất PDF, mở lại kiểm tra bố cục và nội dung.
- [x] Chốt PowerPoint thống nhất với báo cáo, ghi rõ phạm vi mô phỏng và hạn chế.
- [ ] Kiểm tra video, phụ đề và các liên kết demo/minh chứng.
- [x] Chuẩn bị bộ source và hướng dẫn chạy; loại thông tin đăng nhập, dữ liệu riêng và tệp tạm khỏi bộ nộp.
- [ ] Nộp báo cáo, slide và các tệp theo yêu cầu; lưu xác nhận nộp thực tế.

## Công việc và kết quả thực tế

Chỉ bổ sung khi có kết quả đã kiểm; chưa ghi nhận việc nộp bài hoặc thời lượng diễn tập.

| Ngày | Công việc đã hoàn thành | Tệp hoặc minh chứng |
| --- | --- | --- |
| 23/12 | Tách ba nhóm reader theo cấu trúc nguồn; bổ sung tóm tắt quan sát, thử lại có giới hạn và phản hồi thiếu nguồn sau VERIFY. React hiển thị lựa chọn và dữ kiện đã đọc. | [Kết quả và giới hạn](../docs/REACT_MULTITOOL_1223.md) |
| 23/12 | Nghiệm thu A.6.3 v3: 10 tình huống/11 lượt Edge với Qwen, 50 nhân viên/lượt; bổ sung đúng nguồn theo hash, đánh giá lại, xuất JSON/PDF/Excel và reload. Kiểm riêng điểm nhận thức theo chính sách nghiên cứu. | [Hướng dẫn A.6.3](../docs/archive/development/A63_AWARENESS_V3.md) |
| 23/12 | Chạy ba cấu hình trên 20 ca phát triển, phát lại và 20 snapshot held-out mới; held-out đều khớp 20/20 nhãn thiết kế. Stress v1 giữ 8/9, có một lỗi nhãn tham chiếu được ghi rõ. Không thấy đọc sau VERIFY trong bộ mới; không sửa số liệu cũ. | [Số liệu thực nghiệm](../docs/week11-multitool-summary.json) |
| 23/12 | Kiểm hash 56 báo cáo ABC cũ, bổ sung A.6.3 và kiểm lại viện dẫn A.8.28: phủ tích lũy 113/113 dòng có báo cáo mẫu. Xuất HTML, Markdown, Excel và hai video Full HD kèm SRT/lời thoại; giữ dữ liệu chi tiết ở work/. | [Ma trận và giới hạn](../docs/MA_TRAN_56_CONTROL.md); `work/week11-delivery-20261223/` |

Chuyên gia AC06 **0/27**, A.8.8 **0/2**, checklist **11/15 PASS** giữ nguyên.
Độ phủ báo cáo không phải tỷ lệ Đạt ISO. Chưa diễn tập bấm giờ hoặc ghi nhận nộp bài.

## Theo dõi nộp bài

| Hạng mục | Trạng thái | Ngày giờ nộp / xác nhận |
| --- | --- | --- |
| Báo cáo Word/PDF | Nhóm xác nhận đã có Word, chưa có xác nhận nộp | — |
| Slide PowerPoint | Nhóm xác nhận đã có slide, chưa có xác nhận nộp | — |
| Video demo | Chưa ghi nhận nộp | — |
| Source và hướng dẫn chạy | Chưa ghi nhận nộp | — |

## Đồng bộ GitHub

**23/12:** Đồng bộ main theo các nhóm ReAct, giao diện trace, A.6.3, hồi quy locator
và tài liệu tuần 11. Giữ log, phiếu, dữ liệu thử và video ngoài Git.
[GitHub Actions theo từng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions).

## 27/12 · Xử lý phản biện

Đã nhập nhánh KhoaTuan11, đối chiếu Lynis trên Debian, đo lại ba lần và kiểm tra ca thu thêm sau VERIFY. [Bảng kết quả và phân công trình bày](../docs/PHAN_BIEN_11.md). Chưa có phiếu chuyên gia ngoài nhóm.

## 27/12 · A.8.13 khi bộ đọc trả thiếu tệp

28158a0 và 8ed329d. Phase 10/14 PASS trong phạm vi thử. Đo 36 lượt qua scripts.recovery_trial với Qwen 2.5 7B cục bộ. ReAct và quy tắc thử lại khớp 12/12 mỗi phương pháp. Chín lần đọc lại sau VERIFY, sáu lần có bằng chứng mới. Đã kiểm 2116 ca Python, tám ca PostgreSQL riêng, 47 ca giao diện, mypy và Edge demo MOCK_TEST_ONLY. Phase 15 IN_PROGRESS. Chờ người ngoài nhóm cung cấp hồ sơ và phiếu độc lập. Giữ 11/15.

## 29/12 · Đối chiếu sau tuần 11

- Rà báo cáo, slide và ma trận ABC. Có Word và slide trên máy, chưa có biên nhận nộp. Cần kiểm lại khai báo sử dụng AI, bản cập nhật thực nghiệm, PDF và video trước khi chốt.
- Chạy A.8.13 với năm ca nội bộ mới, ba lần mỗi cấu hình. Đọc một lần khớp 9/15, quy tắc và ReAct cùng 15/15. Đối chiếu lại bốn trường kiểm kê Lynis trên container riêng.
- [Mục lục và giới hạn thực nghiệm](../docs/INDEX.md). Chưa có hồ sơ độc lập mới. Giữ 11/15 điều kiện nghiệm thu.

## Bổ sung 29/12/2026 • Kiểm tra trước khi nộp

- Đã kiểm bản Word 60 trang (48 trang nội dung), 23 slide chính và 12 slide dự phòng. Chưa xác nhận PDF và biên nhận nộp.
- Chuyển 111 tài liệu vào [kho lịch sử](../docs/archive/). Giữ các đường dẫn dùng trong công cụ và báo cáo.
- Video 4:54,36 có ca A.8.8 đọc thêm có chủ đích. Bản phát lại A.8.13 riêng dùng R3 bộ 45 lượt. ReAct đọc lại 9/15, nhận thêm nguồn 6 lượt. Chưa xác nhận toàn bộ liên kết chia sẻ.
- Kiểm thử cục bộ đạt 2.122 bài Python, PostgreSQL riêng 8/8 và JavaScript 47/47. Bộ thử hành động A.8.8 bổ sung bị chặn do nguồn mô phỏng khác nguồn máy chủ yêu cầu. Giữ kết quả cũ và 11/15 điều kiện nội bộ.

## Chốt hồ sơ kỹ thuật ngày 29/12
- Word xuất PDF 60 trang, gồm 48 trang từ chương 1 đến hết chương 4. Đã kiểm tra bố cục và số trang. Còn ký và nộp theo yêu cầu của trường.
- Kiểm video 4:59 cục bộ. Xem 03:11–03:43 để đối chiếu hai lượt A.8.8. Chưa xác nhận máy người nhận.
- Chuyển thêm 12 tài liệu chuyên sâu. Giữ nguyên các bản lưu có mã băm.
- Hai lần chạy bộ thử hành động A.8.8 đều có 3/12 ca tĩnh đạt và 9 ca bị chặn trước khi tạo phát hiện. Không thay điều kiện nhận nguồn.

### 29/12/2026 — Tách phép thử hành động A.8.8 khỏi bộ dữ liệu mô phỏng

- Giữ nguyên lần thử trên khách hàng mô phỏng (3/12, chín ca bị chặn do xuất xứ). API yêu cầu bản đo do máy chủ thu trong cùng đợt. Không đổi nhãn của nguồn.
- Đợt riêng trên Enterprise Lab mặc định, mỗi ca một PostgreSQL và đích Docker dùng một lần. 12/12 khớp hành vi dự kiến. M2 chỉ đọc ở ba ca. Với M1, M3 và M4, thiếu duyệt trả 409, có duyệt đo được 1.1.0 và chờ xác minh, báo thành công giả vẫn ở 1.0.0 và chưa đạt. Vai trò thử, không đóng hồ sơ thật.
- Chạy từ môi trường thử đã cài theo hướng dẫn: `python scripts/check_disposable.py a88-actions --lab-case M1:approved --output work/kiem-m1-moi`. Thay M1 bằng M2–M4, chọn approved, no-approval hoặc false-success và đường dẫn mới mỗi lần. Cần Docker, ảnh lab, PostgreSQL thử và Ollama. Chỉ bật ISO_TEST_SCREENSHOTS=1 khi cần ảnh riêng của bộ roles trên Edge.
- Hồi quy trên nền f5c141b: pytest 2.125 đạt và 8 bỏ qua, PostgreSQL riêng 8/8, JavaScript 47/47. Giữ nguyên điều kiện nghiệm thu và số liệu lịch sử.
