# A.8.15 · Đối chiếu log nguồn và máy thu trong Docker lab

Ngày 01/12/2026 · Mốc mã trước sửa `2a7a640` · Ứng dụng và sự kiện mẫu.

## Truy vết log đã niêm phong

Đã đọc hai trace lưu trong `data/a8-study` của đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976`, đối chiếu tới hai mã trong [hồ sơ bàn giao](BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md).

| Nguồn đã nộp | Lượt gốc | Thu ngày 11/11 (UTC+7) | Tài sản |
| --- | --- | --- | --- |
| `A8CAP-701453fb7db7c91765e65ffd12ebcc2096e95970` | `0b7dc9e9-4d6c-4e0a-9a0f-df3a78feea9e` | 22:24:43 | `08b11382ce92` |
| `A8CAP-024cdd973148a2651c48fdfd2ddcc5b4cd78b0e7` | `67d38694-724e-4cc1-83f8-9df07f5cc3b2` | 21:42:32 | `08b11382ce92` |

Cả hai trace `mixed` lưu cùng nội dung `application.log` dạng UTF-8/LF, dài 77 byte. SHA-256 toàn tệp là `9700853bf1e411680492f059f9325b61106cf192ce9fb1818671d2e5f922ff59`. Riêng 42 byte của dòng đầu `event=application_start actor=lab-service` kèm LF khớp seal `51bc2671211c3dadf02607680320ed2c8daa66c5759eaf7f363ae8968a3b8812`. 35 byte còn lại là `event=changed-after-integrity-seal` kèm LF.

`live_setup.sh` tạo seal từ đúng tệp rồi nối dòng thử vào chính tệp đó. Hai dấu thời gian trong bảng là lúc thu log. Trace cũ chỉ lưu seal dạng checksum, thiếu thời điểm niêm phong riêng. Đã xác nhận thứ tự thao tác từ mã tạo nguồn và nội dung từng byte. Các trace, dữ liệu gốc và hash lịch sử được giữ nguyên. [Trace gốc của lượt 21:42:32](a8-results/live-v2-ollama-pilot.json)

## Nghiệm thu với container thu riêng

Lượt mới dùng tài sản nguồn `146ea8ca3b12` và container thu `iso-a8-lab-a815-34a4ae60406e-receiver`, ID Docker bắt đầu bằng `a864ced58d1b`. Hai container dùng chung loopback `127.0.0.1:18150` của lab không có giao diện mạng ngoài. Container thu ghi biên nhận trong filesystem riêng. Runner đọc biên nhận trực tiếp từ container thu, đối chiếu mã sự kiện, mã nguồn, nội dung, hash byte của sự kiện và thứ tự phát → nhận → thu.

- Bộ thu live hiện có kiểm tra log mẫu có cấu trúc, so seal với đúng `application.log`, UTF-8/LF, tài sản, mã sự kiện, thời điểm và quyền ghi. Đối chiếu khớp đúng byte, gồm cả LF.
- Rubric lab giữ hai tiêu chí `audit_logs_enabled` và `logs_integrity_protected`. Kết quả giao nhận được báo riêng để ca thiếu biên nhận không bị hiểu thành đã xác minh giao nhận. Lab mặc định vẫn thu được log cục bộ khi chưa chạy container thu thử.
- Ca sai hash chỉ nối dòng vào bản sao log thử sau niêm phong và sau khi gửi sự kiện. Hash tệp nguồn sai trong khi biên nhận máy thu vẫn khớp đúng sự kiện gốc.

| Ca | Mã sự kiện | Nguồn live | Có log | Toàn vẹn | Máy thu | Tổng hợp hai tiêu chí hiện có |
| --- | --- | --- | --- | --- | --- | --- |
| Log nguyên vẹn | `9c5dd30c-fa33-4896-b4cd-56cbf9508b6c` | `A8LIVE-f61b80e00094acd2b097f906` | Đạt | Đạt | Khớp | Tuân thủ |
| Hash khác seal | `4a362cc3-67a7-4d9d-8e83-77500b93bc04` | `A8LIVE-6cb58374fbcffd17725fc5ff` | Đạt | Không đạt | Khớp sự kiện đã gửi | Tuân thủ một phần |
| Chỉ có log cục bộ | `42a0395e-695d-4708-b030-097ca80d971a` | `A8LIVE-07aaecfb87a5ab9e9ad6f286` | Đạt | Đạt | Chưa đủ bằng chứng | Tuân thủ trong phạm vi hai tiêu chí cục bộ |

[Báo cáo JSON](a8-results/a815-logging-lab-1201.json) có log nguồn, seal, quyền tệp và biên nhận máy thu theo từng `event_id`. SHA-256 của báo cáo là `b1dc74414a3e80005f6fd72a1d4a2c1957dd55257c3622af532141a334aab5d8`. Đã tính lại hash của từng hiện vật nguồn và của hai biên nhận máy thu.

## Chạy lại và kết quả kiểm thử

Kích hoạt môi trường Python dự án và dùng Docker với image `iso-a8-live-lab:v2` từ [hướng dẫn lab](LIVE_A8_V2.md#dựng-và-kiểm-tra). Mỗi lượt tạo hai container tạm và tự dọn sau khi thu. Chọn tên tệp đầu ra mới.

```powershell
python -X utf8 -m lab_a8.verify_a815 --output work/a815-logging-rerun.json
python -X utf8 -m pytest -q tests/test_a8_live.py tests/test_a8_raw.py tests/test_a8_assessment.py
```

- A.8.15 đạt **3/3** tình huống Docker. Hồi quy A.8.13 đạt **4/4** trên cùng container nguồn.
- Pytest tập trung đạt **64 bài**, gồm seal sai tệp, định dạng, quyền ghi và thời điểm, cùng biên nhận thiếu hoặc không khớp. Toàn bộ pytest đạt **642 bài**, 8 bài PostgreSQL bỏ qua vì phiên mặc định thiếu DSN riêng. Frontend lint/build đạt, có cảnh báo kích thước bundle.
- Khi khởi chạy lab, đã sửa bước tạo thư mục gốc cho container thu và dùng tên container xác nhận qua Docker vì chế độ chia sẻ loopback cũng chia sẻ hostname. Report cuối được tạo từ lượt chạy lại thành công.

Phạm vi kiểm chứng là một loại sự kiện ứng dụng mẫu trên Docker. Thẩm định vận hành vẫn cần cấu hình rsyslog/auditd hoặc nền tảng thu nhận được doanh nghiệp sử dụng, bản ghi từ máy thu thật và chính sách lưu giữ. SoA vẫn ở trạng thái dự thảo.
