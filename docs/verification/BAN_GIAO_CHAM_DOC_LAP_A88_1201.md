# Giao chấm độc lập hai tiêu chí A.8.8

**Bổ sung 13/12:** có bản Excel trống tạo từ ZIP khóa bằng
`scripts/review_workbook.py`, chuyển lại CSV trước sàng lọc;
[cách dùng và giới hạn](../archive/verification/FINAL_BUSINESS_VALIDATION_1213.md#phiếu-excel--không-sửa-hai-zip-đã-khóa).
Không sửa ZIP hoặc tính bản Excel trống thành nhãn chuyên gia.

**Bản clone mới:** dùng `python -X utf8 scripts/check_intake.py --output work/intake-portable` rồi mở `work/intake-portable/a88-result.html`. Đây là bộ thử riêng có mã lượt/nguồn mô phỏng, nhận đủ 2 nhãn và cố ý đồng ý 1/2; không thay gói hoặc kết luận của lượt `a8cb2edc…`. [Nghiệm thu bản sạch](../NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md). Những lệnh dùng ZIP/snapshot trong `work/` ở phần lịch sử bên dưới cần các tệp gốc của máy điều phối.

## Nghiệm thu nhận phiếu và mở nguồn bất đồng · 11/12/2026

Đã đi qua CLI hiện có bằng phiếu **dữ liệu thử riêng**, đúng gói/lượt đã khóa, đủ hai dòng và cố ý chọn một nhãn khác Agent. Bổ sung `--test-data` để không phải dùng xác nhận chuyên gia cho fixture và `--output` để xuất JSON/HTML có đường bấm về nguồn. Hai cờ `--test-data` và `--reviewer-confirmed` loại trừ nhau; phiếu ghi dữ liệu thử/AI không được nâng thành chuyên gia. Chế độ mặc định vẫn chỉ sàng lọc, chưa tính nhãn chưa xác nhận.

Kết quả: **2/2 nhãn thử hợp lệ, đồng ý 1/2**, `expert_labels=0`, `expert_match_rate=null`. Bất đồng không làm mất nhãn hợp lệ. Đây là kiểm thử đường tiếp nhận, không phải kết quả chấm của người thật. Phiếu gốc không đổi, ZIP chấm mù vẫn nguyên hash; bộ nguồn xuất ra sao chép đúng byte từ ZIP. Đầu ra điều phối nằm riêng tại `work/intake-e2e-1211/a88-result.json`, `a88-result.html`, thư mục `a88-result-sources/`; không đưa vào gói gửi người chấm.

Edge đã mở dòng **Xác minh bản vá hệ điều hành → Bất đồng → Mở các trường được viện dẫn → LIVE-A88-06457c490873cf651358.json**. Cả hai nhãn, lý do, quy tắc rubric và các trường `scope`/`output` hiện cùng một hồ sơ. Nguồn chỉ mô tả hiện trạng container Debian; chưa có bộ vá trên cùng VM được duyệt. Nhãn Không đạt trong phiếu thử được cố ý dùng để kiểm tranh luận, không thay kết luận Agent hoặc hồ sơ thật. Có link rubric gốc và báo cáo Agent đầy đủ, đúng mã lượt `a8cb2edc…`.

Lệnh từ gốc repo, dùng đúng phiếu thử đã chuẩn bị trên máy:

```powershell
.\.venv\Scripts\python.exe prepare_a88_criterion_handoff.py check work/Goi-cham-mu-A88-a8cb2edc-1201.zip --returned work/intake-e2e-1211/phieu-a88-du-lieu-thu.csv --test-data --output work/intake-e2e-1211/a88-result.json
```

Với phiếu thật: giữ nguyên CSV, sàng lọc trước không có hai cờ trên; chỉ dùng `--reviewer-confirmed` sau khi có căn cứ về danh tính/chuyên môn và điều kiện độc lập. Dùng `--output` vào thư mục điều phối riêng để mở kết quả. Báo cáo khác phiếu/gói/chế độ không được ghi đè; bản nguồn xuất có byte khác cũng bị chặn. Chưa có phiếu thật mới, chuyên gia vẫn **0/2**, AC13 IN_PROGRESS, checklist **11/15 PASS**. Nhóm A.8.8 **32/32** test đạt; bộ Python toàn phần trên nền `82f985a` cùng diff này đạt **768**, 8 PostgreSQL bỏ qua ở lệnh mặc định.

## Đánh giá kỹ thuật Codex · 11/12/2026

Đã chấm bản sao đủ **2/2 tiêu chí** của đúng lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5`, từ ba nguồn và rubric trong ZIP đã khóa. Người chấm **Codex** khai `seen_agent_result=yes` vì ngữ cảnh phiên đã chứa kết quả cũ. CSV được lưu và khóa SHA-256 trước khi đọc lại kết luận Agent trong lượt này. Đây là đánh giá AI tham khảo, không phải phiếu chuyên gia độc lập.

| Phép đối chiếu | Kết quả thực đọc | Căn cứ |
| --- | --- | --- |
| Codex với kết luận cuối Agent | **2/2** tiêu chí khớp; đều Chưa đủ bằng chứng | Quét định kỳ còn thiếu chính sách/các kỳ và nguồn cảnh báo phù hợp; vá OS chỉ có hiện trạng container, thiếu bộ trước–áp dụng–sau trên VM đã duyệt. |
| Codex với đề xuất Qwen đầu tiên | **1/2** tiêu chí khớp | Qwen đề xuất Không đạt cho vá OS từ hai phép đọc hiện trạng. Cổng ghi `criterion_rubric_mismatch`, chặn đề xuất đó; lần thử lại trả Chưa đủ bằng chứng. |
| Kiểm viện dẫn | **14/14** đường dẫn trường trong phiếu Codex mở lại được; **3/3** nguồn Agent khớp manifest/hash/đích/thời điểm | Không thấy nhãn cuối khớp nhưng viện dẫn sai. Các nguồn chỉ hỗ trợ hiện trạng container và phần hồ sơ đang thiếu; không chứng minh đã vá OS trên VM. |

Đã kiểm CRC, toàn bộ thành phần, SHA-256 nguồn/rubric/phiếu trống và mã gói bằng cơ chế `open_packet` hiện có. ZIP vẫn là `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae`, `packet_sha256` vẫn là `9cac169ffc5b7ff8679b61238979ef422b7b5ba6146026400669b351b4919376`. Không chạy lại Agent hoặc cập nhật gói.

Chi tiết chỉ lưu cục bộ tại `work/codex-review-20261211/`: `phieu-a88-Codex-v2.csv`, `doi-chieu-a88.json`, `doi-chieu-a88.html`, `grade-freeze.json`, `grade-freeze-v2.json` và `validation.json`. SHA-256 CSV v2: `74678dd8222283e079125b59c49582afb040f9bff55ddab31a9b25be6cb62e6b`. Bản xuất đầu `phieu-a88-Codex.csv` vẫn giữ nguyên SHA-256 `73baa94b125d81b92902a8073022d403e2c4f24faf9ed02ce84f24be86691938`; v2 chỉ chuẩn hóa hai cột giờ sang ISO 8601 `+07:00`, giữ cùng thời điểm và toàn bộ nhãn/viện dẫn/lý do đã khóa trước khi đối chiếu. Không nhập vào thư mục/kho phiếu chuyên gia. **Nhãn chuyên gia vẫn 0/2**, mức đồng ý và thời lượng chuyên gia trống; AC13 giữ `IN_PROGRESS`, checklist giữ **11/15 PASS**. Lượt cũ `032917c6…` giữ riêng mốc khớp căn cứ 2/2; không cộng với lượt đang chấm.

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

**0/2 tiêu chí có nhãn độc lập hợp lệ**. Số khớp trên số nhãn hợp lệ và tỷ lệ để trống. Lượt Edge cũ `032917c6-262d-4d02-af28-88ed8adfa387` giữ mốc Codex **khớp căn cứ 2/2** và chưa có cặp nhãn từng tiêu chí để so trực tiếp. SoA vẫn là dự thảo. [Đối chiếu lượt cũ](../archive/verification/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex)

Ở lượt mới, Qwen ban đầu đề xuất **Không đạt** cho vá OS. Cổng rubric chặn vì hai phép đọc chỉ ghi hiện trạng container. Lần thử lại trả **Chưa đủ bằng chứng**. Dùng trace đã lưu để minh họa sự khác nhau giữa thiếu hồ sơ và đủ hồ sơ để xác nhận không đạt. [JSON và trace dành cho điều phối viên](../a8-results/a88-criterion-edge-1201.json)

## Kiểm thử tiếp nhận

- Mở ZIP và kiểm danh sách chính xác bảy tệp, CRC, rubric, SHA-256 từng nguồn, hai dòng mẫu trống và nội dung dành cho người chấm.
- Fixture hợp lệ qua sàng lọc **2/2 dòng**. Bước mặc định giữ **0** nhãn được tính khi người chấm chưa được xác nhận. Chế độ xác nhận được thử riêng trên fixture.
- Fixture sai hash bị loại **2/2 dòng**, CLI trả mã 1. Ca kiểm thử riêng chặn mã lượt cũ, rubric sai, viện dẫn ngoài nguồn hoặc sai trường, khai báo đã xem kết quả và lý do trống.
- Các fixture và kết quả thử CLI có nhãn thử nghiệm, lưu dưới `work/a88-criterion-fixtures-1201/`. Không dùng các số này làm kết quả đối chiếu chuyên gia.
- Bộ test tập trung đạt **20** test. `python -m pytest -q` đạt **605** test, 8 test PostgreSQL chuyên biệt bỏ qua do thiếu cấu hình DSN.

## Chạy bù PostgreSQL

Ngày 01/12/2026, đã chạy bù **8/8 bài đạt, 0 lỗi, 0 bỏ qua** trong 11 giây. Dùng cùng quy trình migration và ba vai trò của [script kiểm thử hiện có](../../scripts/test-postgres.ps1). Container `pgvector/pgvector:pg16` chạy riêng trên cổng loopback cấp động, với dữ liệu tạm và DB `compliance_ai_test`. Cả ba biến `TEST_MIGRATION_DATABASE_URL`, `TEST_DATABASE_URL` và `TEST_EVALUATOR_DATABASE_URL` đều trỏ đến DB này bằng các vai trò lần lượt là `compliance_migrator`, `compliance_app` và `compliance_evaluator`.

```powershell
python -X utf8 -m alembic upgrade head
python -X utf8 -m pytest -v -rA tests/test_postgres.py
```

Đã dọn container thử sau khi chạy. Log cục bộ nằm tại `work/postgres-week8-1201.log`. Lượt chạy dùng DB cô lập và bảo toàn dữ liệu đợt chính.

Đã kiểm lại ZIP theo SHA-256 đã bàn giao và rà mã lượt cùng hash gói trong các CSV của workspace và Downloads. Chưa thấy phiếu thật khớp lượt. **0/2 tiêu chí có nhãn hợp lệ**. Số khớp và tỷ lệ tiếp tục để trống. Dùng lại báo cáo Agent và rubric đã khóa.
