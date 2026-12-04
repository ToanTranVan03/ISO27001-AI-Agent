# Nhóm 11 · Đối chiếu góp ý của thầy

Đối chiếu bản góp ý người dùng cung cấp, ghi âm ngày 28/11 và kho ở commit `80fd3c7`. Bảng dưới dùng số liệu từ báo cáo gốc của từng lượt.

## Nội dung nghe được từ ghi âm

Bản nhận dạng tự động chạy cục bộ trên `chieu281126.m4a` dài khoảng 6 phút 48 giây. Âm thanh có đoạn khó nhận dạng. Các mốc dưới là diễn giải theo ngữ cảnh, dùng bản góp ý viết để xác định yêu cầu cụ thể.

- **01:19–02:13** · Trao đổi về cách biết mô hình đánh giá sai và cách kiểm chứng bằng người có chuyên môn.
- **02:44–03:06** · Hỏi nhóm đã tính chỉ số đánh giá và có phép kiểm định hay chưa.
- **03:39–04:23** · Nhấn mạnh demo cần cho thấy Agent ra quyết định rồi gọi công cụ, cùng cách đánh giá chất lượng kết quả.

| Góp ý | Bằng chứng hiện có và phần bổ sung |
| --- | --- |
| Đưa ReAct vào LangGraph chính | Luồng hồ sơ đã thu có `REACT_DECIDE ⇄ REACT_OBSERVE`. Biên nhận Edge ghi Qwen chọn hai phép đọc Linux để lấy phiên bản gói và nhận diện hệ điều hành. Bản cập nhật thêm vòng quay từ `VERIFY` nếu mô hình đã báo dừng, kết quả vẫn thiếu và còn công cụ trong ngân sách. [Biên nhận Edge](NGHIEM_THU_REACT_EDGE_A88.md) |
| Đặt cạnh tham chiếu trên cùng đối tượng | A.8.19 đã so với phép đọc `dpkg-query` và danh mục đã khóa trên cùng bản sao Debian. Ba tình huống khớp ở cấp một gói. A.8.8 có bảng ánh xạ hai tiêu chí cùng tài sản và còn chờ phiếu độc lập. Lynis/OpenSCAP chưa có phép so tương đương cho hai tiêu chí này. [Đối chiếu A.8.19](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [Đối chiếu A.8.8](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md) |
| Giải thích lỗi | A.8.16 có hai lượt của cùng ca. Model đọc được ngưỡng đăng nhập sai bằng 0 và log `delivery=failed` nhưng trả nhãn thiếu bằng chứng. Rubric xác định hai tiêu chí không đạt. Cổng để trống kết luận và lưu `RubricConclusionMismatch`. Ở bản A.8.8 V2, model suy ra chậm vá 7 ngày từ dữ liệu hiện trạng và biên nhận ứng dụng. Nguồn thiếu ngày phát hành và áp dụng bản vá OS. [Truy vết A.8.16](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) · [Truy vết A.8.8](NGHIEM_THU_REACT_LANGGRAPH.md) |
| Demo 5 phút | Giữ một tài sản và một mã lượt A.8.8 từ lúc bấm đánh giá tới tải báo cáo. Bản React mới hiển thị tên công cụ, thời gian, mã nguồn và mốc quay lại thu thêm nếu có. [Kịch bản và dữ liệu dự phòng](CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút) |

## Chỉ số đưa vào báo cáo

| Chỉ số | Giá trị và đơn vị |
| --- | --- |
| Khớp với chuyên gia A.8.8 | Chưa tính. Có 0/2 tiêu chí được chấm độc lập và 0/1 control đủ điều kiện đối chiếu. |
| Đúng và sai | A.8.19 có 3 đúng, 0 sai trên ba ca của một phép kiểm gói. Số control đúng và sai còn chờ đối chiếu đầy đủ. Bộ nghiên cứu lịch sử khớp đáp án thiết kế 214/216 lượt trên 108 ca. |
| Báo thiếu đúng và báo thiếu nhầm | A.8.19 báo thiếu đúng 1/1 ca tham chiếu xác nhận thiếu và báo thiếu nhầm 0/2 ca tham chiếu xác nhận đủ. Mẫu số A.8.8 còn chờ phiếu. |
| Thời gian | Lượt Edge A.8.8 gốc mất 19,360 giây ở đồ thị và 22,711 giây từ thao tác giao diện đến kiểm báo cáo. Ba lượt A.8.19 đo riêng toàn đồ thị và lệnh đọc. Thời gian chấm tay còn chờ. |

Khi nhận phiếu A.8.8, kiểm mã gói, rubric, hash và viện dẫn trước khi ghép. Ghi thời gian người chấm từ lúc mở gói đến lúc nộp. Chỉ tổng hợp cấp control khi đủ hai nhãn hợp lệ. [Cách giao và kiểm phiếu](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#gửi-người-chấm)

Tỷ lệ khớp cấp control bằng số kết luận trùng tham chiếu chia số control đủ điều kiện ghép. Báo thiếu đúng lấy mẫu số là số control được tham chiếu xác nhận thiếu. Báo thiếu nhầm lấy mẫu số là số control được tham chiếu xác nhận đủ. Với mẫu số bằng 0, để trống tỷ lệ. Giữ lý do và mã nguồn của hai bên cho từng ca lệch.

## Trình bày trong 5 phút

1. **0:00–0:30** · Mở đúng đợt A.8.8 và chỉ tài sản Debian đã chọn.
2. **0:30–2:15** · Bấm đánh giá. Mở báo cáo và chỉ công cụ, thời gian, mã nguồn mới.
3. **2:15–3:45** · Tải báo cáo của cùng mã lượt. Giải thích vì sao hiện trạng gói và OS còn thiếu lịch sử quét và hồ sơ vá OS.
4. **3:45–5:00** · Nêu ba ca đối chiếu A.8.19, lỗi A.8.16 và tình trạng chấm độc lập A.8.8.

Khi lab hoặc Ollama chưa sẵn sàng, mở [báo cáo Edge đã lưu](a8-results/a88-react-ui-acceptance-2911.json).

## Kiểm tra bản bổ sung ngày 04/12/2026

583 kiểm thử Python đạt trên PostgreSQL pgvector dùng một lần. Hai ca hồi quy kiểm tra đánh giá lại khi có nguồn mới và giữ kết luận thiếu khi công cụ không trả thêm nguồn. Build và lint React đạt. Edge với dữ liệu thử hiển thị vòng thu bổ sung, thời gian và mã bằng chứng. Các số đo Linux trong bảng đến từ các lượt đã lưu ngày 29/11.
