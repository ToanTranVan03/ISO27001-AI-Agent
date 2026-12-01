# Bàn giao thẩm định ba control · 01/12/2026

Đợt chính `7f7c009b-bdcd-5b33-934e-15251ad2c976`. Đã đọc **Tổng quan 56 control** và nội dung nguồn qua API. Sáu nguồn dưới đây đều trỏ đúng đợt và control, hash của gói và từng artifact khớp nội dung. Đây là hai lượt đo ngày 11/11 trên cùng container lab `08b11382ce92`. Ngày nhập hồ sơ có thể khác thời điểm đo. Người đánh giá cần kiểm tra lại tuổi nguồn và phạm vi trước khi dùng.

| Control và màn hình | Nguồn ưu tiên và nguồn đối chiếu | Tiêu chí đã có căn cứ để đọc | Người phụ trách và phần còn thiếu |
| --- | --- | --- | --- |
| [A.8.13 · Sao lưu](http://127.0.0.1:8000/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976) | `A8CAP-9a4313b18c29c30afff20516ea49e166ac261b02`, đối chiếu `A8CAP-03c0aceb28e763c1a5fc5ffef66afd7a4973d552` | `backup.dat` khớp `backup.sha256` ở cả hai lượt. `restored.dat` khác `backup.dat`. Có căn cứ để rà sao lưu mẫu và một phép khôi phục mẫu không khớp. | IT vận hành xác nhận hệ thống và kỳ áp dụng, cung cấp log sao lưu gần nhất và biên bản thử khôi phục đúng phạm vi. Người đánh giá rà cả hai tiêu chí trước khi ghi kết luận. |
| [A.8.15 · Nhật ký](http://127.0.0.1:8000/#view=scope56&control=A.8.15&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976) | `A8CAP-701453fb7db7c91765e65ffd12ebcc2096e95970`, đối chiếu `A8CAP-024cdd973148a2651c48fdfd2ddcc5b4cd78b0e7` | `application.log` có sự kiện ứng dụng. SHA-256 của log khác seal `application.sha256` ở cả hai lượt. Bundle thiếu nguồn xác minh dịch vụ rsyslog/auditd và việc chuyển log về máy chủ tập trung. | IT/SOC cung cấp trạng thái dịch vụ, cấu hình đích log và bản ghi nhận sự kiện cùng thời điểm từ máy chủ tập trung. Người đánh giá ghi rõ tiêu chí nào chưa xác minh được. |
| [A.8.19 · Cài đặt phần mềm](http://127.0.0.1:8000/#view=scope56&control=A.8.19&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976) | `A8CAP-9ac27c01b67702d4b6675d84beca5bd6353430eb`, đối chiếu `A8CAP-bde6e149b94b95bebcb32c85678594a367d92fd5` | `install_access_rc=1` cho phép rà quyền ghi của tài khoản thử tại thư mục cài đặt. `installed.tsv` có 105 dòng gói/phiên bản, còn `approved.tsv` chỉ có một dòng thử không khớp ở cả hai lượt. | IT quản trị phần mềm xác nhận tài khoản, tài sản và phạm vi quyền. Cần whitelist đang hiệu lực và kiểm kê cùng đích. Người đánh giá đối chiếu từng tiêu chí. Kết quả 3/3 của bộ kiểm một gói thuộc lượt đối chứng riêng. |

## Cách mở để thẩm định

A.8.13 đã có [biên bản kiểm chứng bổ sung](NGHIEM_THU_KHOI_PHUC_A813_1201.md) truy nguyên sai lệch ở ca lab cũ và lưu lượt mới với biên nhận ghép theo bản sao, tài sản, đối tượng và thời điểm. Hồ sơ này phục vụ minh họa phép thử một tệp mẫu. Nguồn vận hành cần bổ sung vẫn theo bảng trên.

A.8.15 đã có [biên bản so log nguồn và máy thu trong Docker](NGHIEM_THU_NHAT_KY_A815_1201.md). Biên bản truy được nguyên nhân lệch seal ở hai trace cũ và lưu hai biên nhận máy thu trên sự kiện thử mới. Nguồn vận hành cần bổ sung vẫn theo bảng trên.

1. Đăng nhập bằng tài khoản được phân công trong đợt chính và bấm link control. Trong **Đọc tiêu chí & bổ sung bằng chứng**, mở gói có đúng mã nguồn ở bảng trên, kiểm tra thời điểm, đích và giới hạn mẫu.
2. Mở **Thẩm định kết luận trên nguồn hiện hành** để ghi nhận xét từng tiêu chí, kèm nguồn và phần chưa xác minh. Người phụ trách mở **Tính áp dụng & kế hoạch xử lý** để xác định áp dụng hoặc loại trừ có căn cứ. Với control áp dụng, ghi người làm, hạn hoặc kỳ rà và cách kiểm tra lại.
3. Vào **Báo cáo & xuất SoA → Hồ sơ nào còn chặn trình duyệt?** để xem điều kiện còn thiếu. Ba control đều chưa có quyết định áp dụng và thẩm định hiện hành. Người phụ trách còn phải xác nhận phiên bản rubric trước khi trình duyệt SoA. [Điều kiện chi tiết](DIEU_KIEN_DUYET_SOA_56.md)

## SoA và đầu vào còn chờ

Rà lại sau mốc `626c5f8` ngày 01/12: manifest của ba control và A.6.2 vẫn trống. API vẫn trả hai nguồn lab đọc được cho mỗi control trong bảng. Cả ba chưa có thẩm định hiện hành hoặc quyết định áp dụng. SoA 56 dòng vẫn `DRAFT_NOT_APPROVED` và fingerprint khớp bản xuất nội bộ. Các kết quả không khớp về khôi phục, seal log và danh mục vẫn được giữ theo mã nguồn trên.

Khi nhận bộ nguồn mới, người tiếp nhận ghi mã tài sản hoặc dịch vụ, khoảng thời gian, nơi xuất và người cung cấp. Kiểm tệp đọc được và tính SHA-256 trước khi đưa vào đúng control. Với A.8.13, log và biên bản cần đối chiếu cùng bộ sao lưu hoặc mã lần thử. Với A.8.15, ghép sự kiện gửi và nhận theo mã sự kiện hoặc dấu thời gian. Với A.8.19, đối chiếu danh mục đúng phiên bản, hiệu lực, đích và vai trò tài khoản. Ghi riêng nguồn thiếu hoặc không khớp để người đánh giá xử lý. Quyết định áp dụng do người phụ trách ghi riêng với kết luận theo tiêu chí.

- Đã xuất SoA mới từ API vào `work/soa56-review-draft-1201.json` để rà nội bộ. Dự thảo có 56 dòng, 19 control có nguồn ngoài preset, 18 có nguồn đạt kiểm tra khả năng đọc, 0 quyết định áp dụng và 0 thẩm định hiện hành. Fingerprint trước và sau rà khớp. [Ma trận yêu cầu nguồn](PHIEU_THU_NGUON_38_2911.md)
- **A.6.2** còn dùng nguồn trích được một ký tự và có lỗi `too_little_extracted_text`. Thư mục tiếp nhận mới chỉ có manifest trống và hướng dẫn. Nhân sự/ATTT cần bản hợp đồng hoặc phụ lục được phép dùng, có điều khoản ATTT, ngày hiệu lực, phạm vi và căn cứ ký. Giữ bản có dữ liệu nhân sự trong kho nội bộ.
- **A.8.8** chờ phiếu độc lập **0/2**, tỷ lệ để trống. Toàn gửi riêng ZIP hai tiêu chí cho người có chuyên môn chưa xem kết quả Agent. Tiếp tục kỳ kiểm kê **06/12 lúc 19:15 (UTC+7)**. Ca vá OS chờ quản lý lab xác nhận VM, bản vá và phiếu duyệt. Thời lượng demo chờ Toàn bấm giờ cả lời nói và thao tác. [Quy trình nhận phiếu](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md) · [Lịch và ca vá OS](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
