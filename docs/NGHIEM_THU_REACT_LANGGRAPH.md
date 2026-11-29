# Nhóm 11 · ReAct trong đồ thị đánh giá chính

**Đường chạy:** Tổng quan 56 control → chọn control → **Agent đánh giá hồ sơ đã thu (không dùng preset)**. API tạo job sau khi kiểm tra thành viên của đợt. Worker dùng `build_iso_agent_graph()` và lưu trace vào lịch sử đánh giá.

- Trước: `PLAN → COLLECT → EVALUATE → VERIFY → REPORT`.
- Sau với hồ sơ đã thu: `PLAN → REACT_DECIDE ⇄ REACT_OBSERVE → EVALUATE → VERIFY → REPORT`. Nhánh preset vẫn qua `COLLECT`.
- Qwen chọn đọc biên nhận probe, hồ sơ kiểm kê, hồ sơ cấu hình hoặc dừng. Backend chỉ đọc nguồn đã lưu có chất lượng kỹ thuật chấp nhận được của đúng đợt và control. Mã đợt và control lấy từ job, mô hình chỉ chọn tên công cụ. Trace ghi quyết định, lý do, thời điểm, nguồn mới hoặc lỗi. Tối đa ba phép đọc khác nhau và ngân sách điều phối 35 giây. Bước đánh giá cuối dùng timeout riêng của đồ thị hiện hành.
- Ba công cụ hiện đọc các loại hồ sơ đã lưu. Còn thiếu adapter tự chạy phép kiểm tra hoặc đọc cấu hình/kiểm kê trực tiếp trên tài sản được cấp quyền. Thiếu nguồn thì yêu cầu bổ sung hồ sơ. Các hành động thay đổi hệ thống vẫn đi qua luồng khắc phục đã duyệt.

## Kết quả chạy trên đợt Linux lab

Qwen2.5:7b chạy cục bộ qua đồ thị chính với hồ sơ A.8.8 thật đã lưu trong PostgreSQL, gọi đồ thị trực tiếp ở chế độ chỉ đọc. Lần đầu dừng do đầu ra của planner sai schema. Sau khi làm rõ cấu trúc phản hồi, lượt chạy hoàn tất đến `REPORT` trong **9,703 giây**:

| Bước | Quan sát |
| --- | --- |
| `read_probe_receipts` | 4 nguồn của A.8.8 trong đúng đợt, gồm cặp nguồn ứng dụng mẫu và hai bản kiểm kê container. Thời gian đọc 0,094 giây. |
| `read_configuration` | Agent chọn đọc tiếp để tìm căn cứ cấu hình. Không có nguồn mới. Thời gian đọc 0,031 giây. |
| Cổng công cụ | Dừng khi model đề xuất công cụ ngoài tập cho phép hoặc đã gọi. |
| `EVALUATE → VERIFY → REPORT` | Tổng nội dung vượt ngân sách đầu vào, nên hệ thống ghi **Chưa đủ bằng chứng để kết luận** với lý do vượt ngân sách. Bước đánh giá cuối không gọi model và không phát sinh kết luận tuân thủ. |

[Trace lần đầu](a8-results/react-main-a88-initial-2911.json) · [Báo cáo JSON có mã đợt, control và nguồn](a8-results/react-main-a88-retry-2911.json). Báo cáo này chứng minh nhánh thu lặp. Kết quả phân loại cuối chưa dùng để tính độ đúng. Lượt trực tiếp dùng hàm được worker gọi, còn thao tác bấm trên giao diện và xuất báo cáo cùng lượt vẫn cần nghiệm thu.

**Kiểm thử cục bộ:** 562 đạt, 8 bỏ qua vì cần PostgreSQL pgvector thử nghiệm riêng. Fixture kiểm hai control, gồm thiếu rồi đọc nguồn khác, đủ từ lần đầu, hết công cụ và tên công cụ bị từ chối.

## Đối chiếu trên cùng đối tượng

Đề xuất chốt `iso-demo-inventory` trên đích Linux của đợt `781f9732-aab8-46ec-9399-d2f51d201d9e`. Gói đánh giá cần khóa phiên bản rubric, bản gốc và SHA-256 cho từng nguồn. Đánh giá ở cấp tiêu chí, giữ toàn bộ tiêu chí bắt buộc trước khi tổng hợp lên control. Nếu thiếu nguồn bắt buộc hoặc mâu thuẫn chưa giải quyết, ghi **Chưa đủ bằng chứng**. Với đủ nguồn, dùng rubric đã chốt để tổng hợp đạt, một phần hoặc không đạt. Chỉ tính chỉ số ở phần có cùng tiêu chí, đích và thời điểm.

| Chỉ số | Mẫu số và trạng thái |
| --- | --- |
| Khớp với chuyên gia | Số kết luận khớp trên số mục có nhãn độc lập hợp lệ. Để trống khi chưa có nhãn. |
| Số control đúng và sai | Tính trên control có đủ tiêu chí đối chiếu. Ghi riêng lỗi chạy và mục chưa thể đánh giá. Chưa có mẫu đối chiếu mới. |
| Thiếu bằng chứng đúng lúc | Số lượt Agent báo thiếu trên số lượt tham chiếu xác định thiếu. Ghi riêng báo thiếu nhầm khi tham chiếu đủ nguồn. Chưa có mẫu đối chiếu mới. |
| Thời gian | Ghi thời gian từng lần thu, thời gian đánh giá và tổng. Người chấm đo từ khi mở gói đến khi khóa phiếu. |

Mỗi dòng đối chiếu cần mã tài sản, control/tiêu chí, mã và hash nguồn từng bên, phiên bản rubric, kết luận, khớp/lệch và lý do. Nếu dùng Lynis/OpenSCAP, ghi bản công cụ, profile và ánh xạ từng phép kiểm trước khi tính. Hai công cụ chưa được xác nhận hoạt động trên cùng đối tượng. Phân loại lỗi theo thu nguồn, ánh xạ, suy luận hoặc trạng thái, giữ kết quả trước sửa.

Giữ riêng mốc lịch sử **214/216 trên 108 ca** và đối chiếu AI **4/4**. Hai lượt A.8.16 là minh chứng lịch sử cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng kết luận thiếu bằng chứng, bị cổng rubric chặn. [Truy vết A.8.16](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md)

## Kịch bản 5 phút

| Thời gian | Màn hình và thao tác |
| --- | --- |
| 0:00–0:30 | Mở đúng đợt Linux lab ở Tổng quan 56 control. Nêu A.8.8, đích Linux và phạm vi nguồn đã lưu. |
| 0:30–2:30 | Bấm **Agent đánh giá hồ sơ đã thu**. Mở lịch sử hồ sơ A.8.8 và chỉ `REACT SELECT`, `REACT OBSERVE` và lý do dừng. |
| 2:30–4:00 | Mở hồ sơ vừa chạy, chỉ trạng thái và mã nguồn viện dẫn. Nếu trình bày PDF/Excel trước–sau đã lưu, nêu rõ mốc REWORK và dùng đúng biên nhận cũ. |
| 4:00–5:00 | Mở bảng chỉ số ở trên. Giải thích ca lịch sử A.8.16 nếu cần một ví dụ kết luận sai bị chặn. |

[Hướng dẫn khởi động](../CHAY_LOCAL.md) · [Biên bản Linux và tài liệu xuất đã lưu](NGHIEM_THU_REACT_A88_LINUX.md). Kịch bản 5 phút là phân bổ thời gian dự kiến. Còn chờ một lần bấm và bấm giờ trên giao diện.
