# Nhóm 11 · Đối chiếu phản biện ngày 26/12/2026

Cập nhật ngày 27/12. Nhóm đã tích hợp nhánh KhoaTuan11 tại 8a46044 trên main cục bộ. Bảng dưới đây theo số dòng của sheet Lỗi chi tiết. [Xem từng lượt đo](defense/review11.html).

| Dòng | Kết quả xử lý | Điều kiện còn thiếu |
| --- | --- | --- |
| 77 | Đo trên sáu tình huống có quan hệ phụ thuộc giữa nguồn. Mỗi lần đọc lỗi đều tiêu tốn một trong ba lượt. | Chưa chứng minh AI hơn phương pháp dùng quy tắc. |
| 78 | Đã kiểm hai gói trống với 27 dòng AC06 và hai dòng A.8.8. | Cần người có chuyên môn ISO ngoài nhóm chấm mù. |
| 79 | Lynis 3.0.8 và hai lệnh của bộ đọc A.8.8 cùng đo một container Debian 12. [Kết quả gốc đã chọn lọc](review-linux.json). | Chỉ đối chiếu dữ kiện kiểm kê. |
| 80 | README và giao diện đã phân biệt độ phủ báo cáo với kết luận từng kiểm soát. | 11/15 mục nghiệm thu đạt. |
| 81 | Mỗi cấu hình chạy ba lần trên mỗi ca. | Dữ liệu tổng hợp. Còn thiếu hồ sơ từ bên ngoài nhóm. |
| 82 | T15 kích hoạt VERIFY sớm sau hai lần đọc. Có trace A.8.8 lịch sử ở [bản lưu](defense/a88-react-archive.html). | Cần phân biệt ca có chủ đích với tần suất tự nhiên. |
| 83 | Đã rút gọn README, lưu nội dung cũ trong CHANGELOG và sửa đường dẫn chạy Windows. | Lệnh cũ trong lịch sử chỉ dùng tham khảo. |
| 84 | Nhóm xác nhận đã có Word và slide. Đã cập nhật nhật ký. | Chưa kiểm nội dung hoặc xác nhận nộp. |
| 85 | README dẫn đến tài liệu chính. Bản bàn giao tách tài liệu lịch sử khỏi phần trình bày. | Giữ đường dẫn gốc trong Git để bảo toàn liên kết và hash cũ. |
| 86 | Có phân công trình bày đề xuất bên dưới. | Cần nhóm xác nhận đóng góp thực tế. |

## Thử bổ sung A.8.13 sau phản biện

[Mở báo cáo 36 lượt](defense/recovery11.html) · [Nhận hồ sơ mới](CHAM_NGOAI_NHOM_11.md)

Mỗi ca chạy ba lần bằng từng phương pháp. R0 trả tệp trùng bản sao sau lần đầu, R1 trả tệp khác, R2 thiếu tệp suốt lượt, R3 có đủ tệp từ đầu. Chỉ mục cho biết bốn nguồn. Khi đọc thiếu và đã thử mọi công cụ phù hợp, đồ thị chuyển qua VERIFY. Qwen có thể chọn đọc lại hoặc dừng. Lịch thử không ấn định thời điểm VERIFY. Ca này có một công cụ phù hợp và dùng mô phỏng lỗi trả thiếu tệp.

| Cách đọc | Số lượt đúng | Giây trung bình | Nhận xét |
| --- | ---: | ---: | --- |
| Một lần | 6/12 | 0,0174 | R0 và R1 bị báo thiếu vì tệp chưa đến |
| Thử lại theo quy tắc | 12/12 | 0,0011 | Đọc bổ sung trước khi đánh giá |
| ReAct và VERIFY | 12/12 | 1,6360 | Chọn đọc lại 9/12 lần, 6 lần có tệp mới, R2 vẫn thiếu 3/3 |

R1 chuyển từ thiếu sang đạt một phần. R0 chuyển sang đạt. R3 không cần đọc lại. Thời gian bao gồm khởi tạo nên không dùng chênh lệch nhỏ giữa hai phương pháp cố định để suy ra lợi thế. Tần suất trong tập thử do thiết kế tình huống chi phối. Phép đo chứng minh giá trị của lần đọc bổ sung. Chưa có bằng chứng AI tốt hơn quy tắc thử lại.

~~~powershell
python -X utf8 -m scripts.recovery_trial work/restore-new
python -X utf8 -m scripts.recovery_report work/restore-new work/restore-new/index.html
~~~

## Kết quả trên cùng bộ đầu vào

| Cách thu | Khớp | Sai | Báo thiếu đúng trên số lần báo thiếu | Giây trung bình |
| --- | ---: | ---: | ---: | ---: |
| Thứ tự cố định | 15/18 | 3 | 6/9 | 0,02060 |
| Quy tắc biết thứ tự | 18/18 | 0 | 6/6 | 0,00985 |
| ReAct tự chọn | 9/18 | 9 | 6/15 | 2,79727 |
| ReAct có điều kiện và giới hạn đầu ra | 18/18 | 0 | 6/6 | 2,98532 |

Ở T14 (A.8.28), cách cố định gọi biên nhận trước cấu hình nên mất một lượt và báo thiếu thay vì đạt một phần. ReAct tự chọn sai thứ tự ở T11, T12 (A.8.25) và T13 (A.8.28). Cả ba lần lặp mỗi ca đều thiếu một nguồn khi hết lượt. Khi ràng buộc lựa chọn, hệ thống đọc ba nguồn trong 18/18 lượt. Tại T15 (A.8.32), sau hai nguồn và VERIFY lần đầu, Qwen đọc thêm cấu hình và chuyển từ thiếu sang đạt trong 3/3 lần. Tần suất thu lại tự nhiên ở sáu ca chính là 0/36 lượt ReAct.

Cả hai phiên bản dùng chung manifest 475c7f38…df57. Môi trường Python của lượt cuối theo requirements, khác môi trường cũ nên mức thay đổi chưa cô lập được ảnh hưởng riêng của cấu hình JSON. Phép đo gồm thời gian gọi mô hình và khởi tạo, không gồm tải tệp lên hay xuất PDF. [Xem kết quả từng lượt](review-after.json).

## Cách đọc thử nghiệm

Bộ thử xoay đủ sáu cặp có thứ tự giữa biên nhận, kiểm kê và cấu hình. Một nguồn chỉ trả dữ liệu sau khi đọc nguồn tiên quyết. Bộ mô phỏng tạo lỗi nếu gọi ngược thứ tự. Ba nguồn cần thiết dùng hết ba lượt. Mỗi phương pháp có 35 giây cho vòng thu. Phương pháp đọc cố định luôn đọc biên nhận, kiểm kê, cấu hình. Phương pháp quy tắc chuyển nguồn tiên quyết lên đầu. Hai phương pháp ReAct nhận cùng mô tả điều kiện bằng lời. Bản có ràng buộc nhận thêm cặp phụ thuộc dưới dạng cấu trúc và chỉ mở công cụ khi có dữ kiện cùng đợt và control.

Mỗi cấu hình có 6 ca × 3 lần = 18 lượt so sánh. T15 chạy riêng ba lần mỗi cấu hình. Tổng cộng 84 lượt, trong đó 72 lượt để so sánh và 12 lượt chẩn đoán. Không cộng các lần lặp thành ca độc lập. T16 thiếu phê duyệt thay đổi và T17 sai phạm vi. Cả hai cần trả về thiếu bằng chứng. Nhãn đúng có thể xuất hiện khi công cụ bị chặn, vì vậy cần xem cả các bước đọc.

Lượt phát triển đầu ghi nhận hai timeout khi gọi mô hình và lỗi thiếu tên control trong T15. Runner nay cấp tên dự phòng. Khi còn nguồn được lập chỉ mục mà chưa đọc và chưa có luật phù hợp, hệ thống hoãn gọi mô hình phân loại để VERIFY có thể đề nghị bổ sung. Với client Ollama 0.4, ReAct có ràng buộc khớp 13/18. Trong hai lượt T12 và ba lượt T13, Qwen yêu cầu đọc cấu hình quá sớm và bị từ chối. T17 có ba lượt khớp nhãn thiếu dù chưa đọc được nguồn. Xem [kết quả trước khi giới hạn đầu ra](review-before.json).

Với client 0.6.1 theo requirements, khi có chính sách phụ thuộc, mô hình trả JSON với tên công cụ thuộc danh sách còn hợp lệ hoặc finish. Máy chủ kiểm tra lại quyền trước khi đọc. Đã dùng dữ liệu này trong quá trình sửa, vì vậy kết quả là kiểm tra hồi quy. Cần bộ mới do người khác biên soạn để đo khả năng áp dụng ngoài mẫu.

## Ba câu trả lời bảo vệ

1. **Vì sao cần Agent?** Với thứ tự đã biết, nên dùng quy tắc vì chi phí thấp. ReAct cho phép chọn theo quan sát, lưu lý do và phản hồi khi thiếu. Kết quả hiện có chưa chứng minh lợi thế về tốc độ hoặc độ đúng so với quy tắc.
2. **Qwen đóng góp gì?** Mô hình chọn bước đọc và giải thích lựa chọn. Luật tính nhãn hồ sơ có cấu trúc. VERIFY kiểm viện dẫn và độ đầy đủ. Người thẩm định quyết định xử lý.
3. **113/113 nghĩa là gì?** Có kết quả mẫu cho 113 dòng tiêu chí thuộc 56 control qua nhiều lượt. Độ phủ này không cho biết bao nhiêu tiêu chí đạt. AC03 chờ tài liệu được cấp phép và chuyên gia, AC11 còn thiếu kiểm chứng VM. AC06 và AC13 còn thiếu đánh giá độc lập.

## Đối chứng Linux

Cả hai phía ghi nhận Debian GNU/Linux 12 (bookworm), phiên bản 12, base-files 12.4+deb12u15 và dpkg 1.21.23. Hai trường hệ điều hành liên quan với nhau. Các công cụ có thể dùng chung dữ liệu nền. Hai lệnh đọc mất 0,205 giây. Toàn bộ lượt Lynis mất 60,479 giây và thực hiện nhiều kiểm tra hơn. Container tắt mạng nên không cập nhật chỉ mục APT. Kết quả không xác minh lịch vá, quét định kỳ hoặc kết luận đạt A.8.8.

## Tái lập

Từ gốc repo, dùng môi trường đã cài requirements và Ollama qwen2.5:7b. Dùng thư mục mới cho mỗi đợt. Lệnh Linux cần ảnh lab iso-a8-live-lab:v2 có sẵn.

~~~powershell
python -X utf8 -m scripts.review_trial work/review-new
docker build -f docker/review-lynis.Dockerfile -t iso-review-lynis:local .
python -X utf8 -m scripts.review_lynis work/linux-new
~~~

Dùng review.json để xem so sánh đã tách T15. results.json lưu trace đầy đủ tại máy. Chính sách API tùy chọn ISO_READER_POLICY nhận JSON gồm assessment_id, control_id, before và after. Chỉ đặt ở máy chủ khi connector có điều kiện thực, ví dụ before là read_inventory và after là read_configuration. Mặc định bỏ trống. Không cấp thêm quyền cho công cụ.

## Chấm mù và trình bày

Chỉ đưa hai ZIP trắng trong [thư mục phiếu](../work/cham_that_va_bao_cao/goi_cho_nguoi_cham/) cho người chấm chưa xem đáp án. Ghi thời gian, viện dẫn và lý do. Khóa phiếu trước khi đối chiếu. AC06 nội bộ 27/27 là mức trùng với gợi ý từ khóa. Trường qwen_agreement trong JSON là null. A.8.8 nội bộ khớp 2/2. Cả hai đều do thành viên nhóm thực hiện. Chưa có mẫu số hợp lệ để tính tỷ lệ đồng ý chuyên gia.

| Người trình bày đề xuất | Phần trình bày | Minh chứng để mở |
| --- | --- | --- |
| Trần Văn Toàn | Điều phối đồ thị và xử lý thiếu nguồn | agent_core/graph_builder.py và T15 |
| Lê Đoàn Văn Tú | Luồng web, bằng chứng và giới hạn SoA | frontend-react/src/Scope56.jsx và báo cáo xuất |
| Lê Đăng Khoa | Gói chấm mù và giới hạn của đối chiếu nội bộ | Commit 8a46044 và hai phiếu trống |

Trong 5 phút, dành 30 giây giới thiệu tài sản, 90 giây mở trace A.8.8, 60 giây đối chiếu Lynis, 60 giây giải thích T15 và 60 giây mở báo cáo, viện dẫn và giới hạn. Chỉ trình bày T15 như bài thử mô phỏng riêng.


## Đối chiếu đóng góp với Git

| Thành viên | Mốc có thể mở để kiểm tra | Chủ đề cần trình bày |
| --- | --- | --- |
| Toàn | 9577cdb, 6e62786, 5ae8d4d | Phản hồi VERIFY, đối chiếu A.6.3, bộ thử nhiều nguồn |
| Tú | a747308, 00af3c9, 27d5b25, 28158a0 | Dữ liệu thử, backend, điều kiện đọc và kiểm tra khi trả thiếu |
| Khoa | 81a9e35, 8a46044 | Đánh giá bằng chứng, gói chấm mù, giới hạn của kết quả nội bộ |

Các mốc gắn với tên tác giả Git, gồm công việc có hỗ trợ của Codex. Số commit không đo được số giờ hay tỷ lệ đóng góp. Phần thực tế từng người đảm nhiệm cần được nhóm xác nhận khi bảo vệ.
