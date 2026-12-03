# Giao chấm độc lập hai tiêu chí A.8.8

## Gói dành cho người chấm

Gửi riêng tệp cục bộ `work/Goi-cham-mu-A88-a8cb2edc-1201.zip` tại thư mục dự án gốc cho người có chuyên môn chưa xem kết quả Agent của lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5`.

| Thông tin khóa | Giá trị |
| --- | --- |
| SHA-256 tệp ZIP | `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae` |
| `packet_sha256` điền sẵn trong CSV | `9cac169ffc5b7ff8679b61238979ef422b7b5ba6146026400669b351b4919376` |
| Rubric | `a88-collab-rubric-v1`, SHA-256 `ae1b8f53c02661467713eaeeb3ca5e2d0ab91f146bd2daab04c2a5230b3bd6ef` |

Đã mở kiểm đủ bảy thành phần gồm ba tệp nguồn gốc, rubric, manifest, hướng dẫn và mẫu CSV trống có hai dòng. Bản kiểm kê và hai phép đọc LIVE khớp mã đợt, tài sản và hash nguồn trong báo cáo đã lưu. Rubric trùng byte với bản đã khóa. Phiếu không điền sẵn kết luận hoặc căn cứ. Báo cáo Agent, trace, phiếu Codex và bảng điều phối nằm ngoài ZIP.

> Em gửi thầy/anh/chị gói chấm hai tiêu chí A.8.8 của lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5`. Nhờ thầy/anh/chị đọc ba nguồn và rubric, điền kết luận, tên tệp và trường viện dẫn, lý do, giờ mở và giờ nộp vào bản sao phiếu. Xin ghi giúp đã xem kết quả Agent của đúng lượt này trước khi nộp hay chưa. Em cảm ơn ạ.

## Tiếp nhận dành cho điều phối viên

Giữ bản CSV trả về nguyên trạng ở thư mục cục bộ. Chạy bước sàng lọc dưới đây tại thư mục gốc `D:/AI_Agent_ISO27001` trên `main`. Thay đường dẫn `work/phieu-da-dien.csv` bằng đường dẫn phiếu đã nhận.

```powershell
& .\.venv\Scripts\python.exe -X utf8 prepare_a88_criterion_handoff.py check work/Goi-cham-mu-A88-a8cb2edc-1201.zip --returned work/phieu-da-dien.csv
```

Lệnh kiểm lại tệp ZIP, các SHA-256 và phiên bản rubric. Với từng dòng, lệnh kiểm mã lượt, mã tiêu chí, hash gói, rubric, tên tệp và trường viện dẫn, lý do, thời điểm có múi giờ và khai báo chưa xem trước. Dòng sai bị loại và hiện lý do. Dòng đã chấm hợp lệ vẫn được giữ nếu dòng khác cần bổ sung. Một dòng để toàn bộ ô trả lời trống có nghĩa là chưa chấm. Sàng lọc cấu trúc không xác nhận danh tính hoặc chuyên môn của người chấm.

Sau khi điều phối viên xác nhận danh tính, chuyên môn, căn cứ và điều kiện chấm của phiếu thật, chạy lại với `--reviewer-confirmed`. Kết quả JSON in số nhãn hợp lệ trên 2, số kết luận khớp trên số nhãn hợp lệ và từng dòng viện dẫn/lý do của hai bên. Khi có bất đồng, đối chiếu dữ kiện được viện dẫn với đoạn quy tắc trong rubric trước khi ghi nguyên nhân. Dùng riêng một phiếu cho mỗi người chấm. Phiếu gốc và dữ liệu đối chiếu theo người lưu cục bộ.

Thời lượng từng tiêu chí bằng giờ nộp trừ giờ bắt đầu, sau khi đọc múi giờ của hai mốc. Thời lượng toàn phiếu là khoảng từ giờ bắt đầu sớm nhất đến giờ nộp muộn nhất. Thời gian job của Agent có cửa sổ đo riêng.

Ngày 03/12, chạy CLI trên `main` với phiếu thử riêng có hai khoảng chấm chồng nhau và ghi theo UTC lẫn UTC+7. Từng tiêu chí là **180 giây**, cả phiếu là **240 giây**. Khi chỉ sàng lọc mà người chấm chưa được xác nhận, trường thời lượng chuyên gia và tỷ lệ khớp để trống. Rà phiếu mới của đúng lượt `a8cb2edc…` chỉ thấy fixture, hồ sơ thật giữ **0/2**. Kết quả thử nằm riêng ở `work/a88-kiem-thu-doi-chieu-1203/test-only-timing.json`.

Có thể dựng lại ZIP vào một tên mới từ nguồn đã lưu, không cần một lượt Agent mới.

```powershell
& .\.venv\Scripts\python.exe -X utf8 prepare_a88_criterion_handoff.py export work/Goi-cham-mu-A88-a8cb2edc-kiem-lai.zip work/a88-container-inventory-initial-2911.json work/Goi-doi-chieu-A88-cung-tai-san-2911.zip
```

Đường dẫn ZIP cuối lệnh lấy rubric đã khóa từ gói cục bộ của lượt trước. Hash ZIP của lần đóng gói lại có thể khác do metadata nén. `packet_sha256` khóa mã lượt, tập hash nguồn, rubric và hướng dẫn, dùng để kiểm phiếu.

## Bảng đối chiếu hiện tại

| Tiêu chí | Kết luận Agent đã lưu | Căn cứ và quy tắc | Nhãn độc lập | Khớp/lệch |
| --- | --- | --- | --- | --- |
| Quét lỗ hổng định kỳ | Chưa đủ bằng chứng | `WEB-d755782d3355988b69fce1647d8b5abf` là kiểm kê container dùng cảnh báo mô phỏng. Rubric yêu cầu chính sách tần suất và bản ghi các kỳ cùng phạm vi với nguồn cảnh báo phù hợp. | Chờ phiếu | — |
| Xác minh bản vá hệ điều hành | Chưa đủ bằng chứng | `LIVE-A88-06457c490873cf651358` và `LIVE-A88-3ca178f9f7b95d1627ca` ghi hiện trạng container. Rubric yêu cầu đo trước, biên nhận đã duyệt và đo lại trên cùng VM, kèm trạng thái khởi động lại nếu liên quan. | Chờ phiếu | — |

**0/2 tiêu chí có nhãn độc lập hợp lệ**. Số khớp trên số nhãn hợp lệ và tỷ lệ để trống. Lượt Edge cũ `032917c6-262d-4d02-af28-88ed8adfa387` giữ mốc Codex **khớp căn cứ 2/2** và chưa có cặp nhãn từng tiêu chí để so trực tiếp. SoA vẫn là dự thảo. [Đối chiếu lượt cũ](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex)

Ở lượt mới, Qwen ban đầu đề xuất **Không đạt** cho vá OS. Cổng rubric chặn vì hai phép đọc chỉ ghi hiện trạng container. Lần thử lại trả **Chưa đủ bằng chứng**. Dùng trace đã lưu để minh họa sự khác nhau giữa thiếu hồ sơ và đủ hồ sơ để xác nhận không đạt. [JSON và trace dành cho điều phối viên](a8-results/a88-criterion-edge-1201.json)

## Kiểm thử tiếp nhận

- Mở ZIP và kiểm danh sách chính xác bảy tệp, CRC, rubric, SHA-256 từng nguồn, hai dòng mẫu trống và nội dung dành cho người chấm.
- Fixture hợp lệ qua sàng lọc **2/2 dòng**. Bước mặc định giữ **0** nhãn được tính khi người chấm chưa được xác nhận. Chế độ xác nhận được thử riêng trên fixture.
- Fixture sai hash bị loại **2/2 dòng**, CLI trả mã 1. Ca kiểm thử riêng chặn mã lượt cũ, rubric sai, viện dẫn ngoài nguồn hoặc sai trường, khai báo đã xem kết quả và lý do trống.
- Các fixture và kết quả thử CLI có nhãn thử nghiệm, lưu dưới `work/a88-criterion-fixtures-1201/`. Không dùng các số này làm kết quả đối chiếu chuyên gia.
- Bộ test tập trung đạt **20** test. `python -m pytest -q` đạt **605** test, 8 test PostgreSQL chuyên biệt bỏ qua do thiếu cấu hình DSN.

## Chạy bù PostgreSQL

Ngày 01/12/2026, đã chạy bù **8/8 bài đạt, 0 lỗi, 0 bỏ qua** trong 11 giây. Dùng cùng quy trình migration và ba vai trò của [script kiểm thử hiện có](../scripts/test-postgres.ps1). Container `pgvector/pgvector:pg16` chạy riêng trên cổng loopback cấp động, với dữ liệu tạm và DB `compliance_ai_test`. Cả ba biến `TEST_MIGRATION_DATABASE_URL`, `TEST_DATABASE_URL` và `TEST_EVALUATOR_DATABASE_URL` đều trỏ đến DB này bằng các vai trò lần lượt là `compliance_migrator`, `compliance_app` và `compliance_evaluator`.

```powershell
python -X utf8 -m alembic upgrade head
python -X utf8 -m pytest -v -rA tests/test_postgres.py
```

Đã dọn container thử sau khi chạy. Log cục bộ nằm tại `work/postgres-week8-1201.log`. Lượt chạy dùng DB cô lập và bảo toàn dữ liệu đợt chính.

Đã kiểm lại ZIP theo SHA-256 đã bàn giao và rà mã lượt cùng hash gói trong các CSV của workspace và Downloads. Chưa thấy phiếu thật khớp lượt. **0/2 tiêu chí có nhãn hợp lệ**. Số khớp và tỷ lệ tiếp tục để trống. Dùng lại báo cáo Agent và rubric đã khóa.
