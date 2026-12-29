# Bàn giao nguồn và luật hồ sơ 56 control · 12/12/2026

## Bản hiện tại · nguồn gốc theo đối tượng

**Kiểm định bổ sung:** [biên bản và lệnh chạy](evidence/SYSTEM_VALIDATION_1212.md) ·
[56 lượt có biên nhận Qwen](qwen-coverage-audit-1212.json) ·
[36 ca doanh nghiệp mới, nguồn và thời gian](new-company-validation-1212.json).
Ba control đại diện trên dữ liệu mới khớp36/36 nhãn thiết kế; không suy thành độ
đúng toàn bộ56 control, nhãn chuyên gia hoặc tỷ lệ tuân thủ doanh nghiệp.

| Nhóm kiểm mới | Kết quả có nguồn | Mở trên ứng dụng lab |
| --- | --- | --- |
| A.6.3, doanh nghiệp23/41/57 người | 30/30 ca khớp luật hồ sơ;90 gọi Qwen | [23 người, mã lượt035fe4ab](http://127.0.0.1:59186/#view=scope56&assessment=17ccc493-ac43-47c9-ab1f-658519908189&control=A.6.3&job=035fe4ab-a9c2-4ba8-9077-3fa7fb0c66fa) |
| A.7.4, COSMOS | 3/3;9 gọi Qwen | [Ca có vi phạm95914ff0](http://127.0.0.1:55713/#view=scope56&assessment=0058fe97-4b98-4f07-b80f-ac83b7dcc275&control=A.7.4&job=95914ff0-8294-420c-bb21-440c48aef015) |
| A.8.19, COSMOS | 3/3;9 gọi Qwen | [Ca có vi phạmce66999a](http://127.0.0.1:56732/#view=scope56&assessment=375fdfc5-0d0f-4eb5-89be-dd3ec075c0fc&control=A.8.19&job=ce66999a-d308-4ba6-b1f0-03e0c9888eb0) |
| Website theo sáu nhóm vai trò | 6/6 ca đầu cuối; DB thử đã dọn, đợt chính không đổi | Biên nhận `work/system-role-final-1212/final.json`; không phải mọi nút đã được nghiệm thu |

Kiểm chốt bổ sung:1.343 Python đạt/8 skip mặc định, PostgreSQL riêng8/8,
JavaScript28/28, lint/build và Ruff/mypy theo CI đạt. Số1298 ở biên bản cũ phía
dưới là mốc lịch sử.36 ca mới chỉ phủ ba mã và cấu trúc hồ sơ đã định nghĩa;
các nguồn chưa nhận dạng vẫn cần người thẩm định. Chuyên gia0/27 và0/2, checklist11/15.

**56/56 mã có adapter nguồn theo nghiệp vụ trong phạm vi trường được hỗ trợ**,
phủ113 tiêu chí của catalog nghiên cứu hiện tại. Không yêu cầu người nộp nhập
`facts`/`record_rows` khi nguồn gốc được nhận dạng. Không phải xác nhận đầy đủ
56 control ISO, xác thực tài liệu hoặc tỷ lệ tuân thủ doanh nghiệp.

Qwen chọn công cụ; reader trích tệp/vị trí; adapter/luật ghép nhiều nguồn theo
người/tài sản/thời điểm và chấm trường; VERIFY kiểm viện dẫn/tổng số. Nội dung
không đúng cấu trúc hoặc chưa ánh xạ giữ Chưa đủ bằng chứng và cần thẩm định.
PDF quét chưa có OCR; diễn đạt tài liệu tự do chưa được coi là điều khoản đã xác thực.

| Thước đo | Nền9f12b9f | Bản nguồn mới |
| --- | --- | --- |
| Reader định dạng và tọa độ | Đã có | Giữ; sửa giới hạn metadata và tách bảng DOCX |
| Adapter mới đọc hồ sơ gốc, ghép nguồn, đánh giá từng đối tượng | Chưa có các module nguồn mới | 56/56 trong hợp đồng nguồn đã ghi |
| Tiêu chí catalog trong adapter nguồn mới | Chưa nghiệm thu | 113/113 có logic và dữ liệu thử; không dùng112 phép so hợp đồng cũ thay113 tiêu chí này |
| Qwen trên56 profile tuần tự | Chưa có lượt56 của đợt mới | Đã chạy56; giữ55/56 khớp smoke và lỗi model |
| Qwen với nguồn nghiệp vụ mới | Chưa có đợt mới | Đã có ít nhất một lượt đi qua mapper cho cả56 mã; không phải Qwen tự chấm ngữ nghĩa mọi control |
| Phép đo Docker đại diện | 18/56 đã có | Giữ18/56, không cộng export mô phỏng thành probe thật; thêm kiểm bytes A.8.13 trong phạm vi đã có |
| Khắc phục mới dùng nguồn trước/sau | Chưa có ba chu trình mới | 3: A.6.3, A.7.2, A.8.13; vai trò thử, CLOSED và SoA dự thảo |
| PDF/Excel từng đối tượng | Chưa có đường mới | Có cho56 mã, kiểm tải thực tế theo từng nhóm; A.8 thêm từng tiêu chí/trường nguồn |

Nền đã có31 mã chuyên biệt một phần,56 profile trường và18 probe đại diện;
không hiểu “chưa có module mới” là hệ thống trước đó không có chức năng.

[Tóm tắt56 mã và hash payload](native-source-summary-1212.json).
[A.6 nhân sự](evidence/PEOPLE_RAW_SOURCE_1212.md) · [A.6.3 bộ đề/khắc phục](evidence/A63_AWARENESS_SOURCE_1212.md) ·
[A.7 vật lý](evidence/PHYSICAL_RAW_SOURCE_1212.md) · [A.8 công nghệ](evidence/TECHNICAL_RAW_SOURCE_1212.md) ·
[A.7.2/A.8.13 khắc phục](evidence/OPERATIONAL_SOURCE_LOOPS_1212.md).

### Từng control: đường nguồn, mã và lượt có thể mở

Mỗi dòng dưới có nguồn thực được nộp qua ứng dụng trong đợt tổng hợp riêng.
“Đối tượng” là người/tài sản trong lượt chọn để mở, không phải số lượng chung
của control. Các ca nguồn mô phỏng không chứng minh quan sát vật lý hay VM thật.
Các URL loopback cần DB thử còn lưu; hướng dẫn mở lại ở biên bản từng nhóm.

| Mã | Tên | Tệp nguồn | Tiêu chí / đối tượng ở lượt minh chứng | Mapper / test | Báo cáo thực chạy |
| --- | --- | --- | --- | --- | --- |
| A.6.1 | Screening | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [6ffeb4f1](http://127.0.0.1:63104/#view=scope56&assessment=49b67e14-1e7a-45d6-84f8-2288c6d7f328&control=A.6.1&job=6ffeb4f1-0a57-4a95-b6ba-0d31ae58746c) |
| A.6.2 | Terms and conditions of employment | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [2519f738](http://127.0.0.1:57870/#view=scope56&assessment=077f826a-5ce7-408b-8d6e-dd1cdd57d26b&control=A.6.2&job=2519f738-5b64-4f50-b5d7-7bde6d23f841) |
| A.6.3 | Information security awareness, education and training | XLSX/CSV/DOCX/JSON | 2 / 50 | [`mã`](../agent_core/training_awareness.py) · [`test`](../tests/test_training_awareness.py) | [58a2ffe6](http://127.0.0.1:52433/#view=scope56&assessment=7254d150-882e-4566-b75d-dab6fcc4523c&control=A.6.3&job=58a2ffe6-c795-4d78-96a0-f74cda9d8fb8) |
| A.6.4 | Disciplinary process | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [840005d7](http://127.0.0.1:63104/#view=scope56&assessment=289cfd52-da46-4639-8843-651fd196b653&control=A.6.4&job=840005d7-07e2-490b-831d-47252848813b) |
| A.6.5 | Responsibilities after termination or change of employment | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [65bda625](http://127.0.0.1:63104/#view=scope56&assessment=a898847c-0b35-427e-850e-cefecb5ae5e4&control=A.6.5&job=65bda625-02b6-499f-ba9d-3ceacc67b5bc) |
| A.6.6 | Confidentiality or non-disclosure agreements | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [fbc3ce4f](http://127.0.0.1:63104/#view=scope56&assessment=b74d7c6c-b2b6-4203-92f4-c4e477ea6b02&control=A.6.6&job=fbc3ce4f-2b61-4ec3-a3aa-94a2db2ae213) |
| A.6.7 | Remote working | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [b747535d](http://127.0.0.1:63104/#view=scope56&assessment=4d99f5a7-a186-4ed4-89db-13d3b60ece02&control=A.6.7&job=b747535d-2d47-4fb6-be14-def173f45df2) |
| A.6.8 | Information security event reporting | CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/people_sources.py) · [`test`](../tests/test_people_sources.py) | [72bcceae](http://127.0.0.1:63993/#view=scope56&assessment=89720933-0a63-454d-82a0-a3c47e62121a&control=A.6.8&job=72bcceae-aabd-4c22-8e9f-0e43085a60a3) |
| A.7.1 | Physical security perimeters | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [37d868a1](http://127.0.0.1:50689/#view=scope56&assessment=dc0243ba-9eeb-4625-bb68-063b4ad8ac7f&control=A.7.1&job=37d868a1-c95c-4d33-b141-f218175f2ae6) |
| A.7.2 | Physical entry | CSV/JSON | 2 / 2 | [`mã`](../agent_core/operational_sources.py) · [`test`](../tests/test_operational_sources.py) | [3bb9f162](http://127.0.0.1:51659/#view=scope56&assessment=63c61ee6-1c95-4d59-bdf0-b5501cdbd3f7&control=A.7.2&job=3bb9f162-bb95-47a2-8af2-d79c61e0d40a) |
| A.7.3 | Securing offices, rooms and facilities | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [9a0d48ce](http://127.0.0.1:50689/#view=scope56&assessment=a5578b18-adf4-493a-9071-fcb6f8951c74&control=A.7.3&job=9a0d48ce-3209-4f3f-89e5-08ad95958174) |
| A.7.4 | Physical security monitoring | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [18962598](http://127.0.0.1:50689/#view=scope56&assessment=5a802749-7c13-4bc4-bf50-4760f09c16aa&control=A.7.4&job=18962598-debb-467a-9162-e0fa7b204392) |
| A.7.5 | Protecting against physical and environmental threats | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [01cd24a9](http://127.0.0.1:50689/#view=scope56&assessment=a2d237ea-e20b-4a92-85c5-dc4f20798404&control=A.7.5&job=01cd24a9-6678-4755-bc83-514ebbfcad6d) |
| A.7.6 | Working in secure areas | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [3ecddd3b](http://127.0.0.1:50689/#view=scope56&assessment=9304a510-d390-4a9a-88bf-7c437359cd16&control=A.7.6&job=3ecddd3b-799b-49b1-bb67-0180aba0df71) |
| A.7.7 | Clear desk and clear screen | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [6a2ab297](http://127.0.0.1:50689/#view=scope56&assessment=2cc29523-0519-4017-8321-cdb52da56254&control=A.7.7&job=6a2ab297-3e72-4dfe-a567-7ef401abddc5) |
| A.7.8 | Equipment siting and protection | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [69617708](http://127.0.0.1:50689/#view=scope56&assessment=2a7a508c-a1b5-42e5-907c-a37f5a931dcc&control=A.7.8&job=69617708-1eac-4e0e-85a1-2d4c4d5f48cf) |
| A.7.9 | Security of assets off-premises | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [77a7571f](http://127.0.0.1:50689/#view=scope56&assessment=ae8a5ad6-1063-40c4-b773-659a3bf54a66&control=A.7.9&job=77a7571f-c503-4364-a7cc-b577708ca4d4) |
| A.7.10 | Storage media | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [3b8c9022](http://127.0.0.1:50689/#view=scope56&assessment=71611627-a6d4-46d1-99ec-534afbaff430&control=A.7.10&job=3b8c9022-3382-43af-883c-e88a98c8c628) |
| A.7.11 | Supporting utilities | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [feba70ea](http://127.0.0.1:50689/#view=scope56&assessment=85b455a0-ce4a-435d-85f6-867aca27921e&control=A.7.11&job=feba70ea-db2b-4e59-a1b9-50d9416f66b2) |
| A.7.12 | Cabling security | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [1574ec5e](http://127.0.0.1:50689/#view=scope56&assessment=cae84c6f-0892-4a8a-8214-8fdf326f2b8d&control=A.7.12&job=1574ec5e-4e47-4b18-bf2f-8cc5918352ba) |
| A.7.13 | Equipment maintenance | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [2692224a](http://127.0.0.1:50689/#view=scope56&assessment=7473afd3-4b37-4d22-8e4a-f69cddf8293d&control=A.7.13&job=2692224a-1868-492c-a790-0c1e3ea2d7d8) |
| A.7.14 | Secure disposal or re-use of equipment | XLSX/CSV/DOCX/JSON | 2 / 3 | [`mã`](../agent_core/physical_sources.py) · [`test`](../tests/test_physical_sources.py) | [4b54dcef](http://127.0.0.1:50689/#view=scope56&assessment=359e65ac-9ae9-4d36-9a52-860736cf3f5d&control=A.7.14&job=4b54dcef-9991-4d76-ad1d-f718b9bda138) |
| A.8.1 | User endpoint devices | XLSX/JSON/DOCX | 3 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [3df6c444](http://127.0.0.1:64984/#view=scope56&assessment=f63d6947-d44c-4866-960d-83ebc98937b8&control=A.8.1&job=3df6c444-6db2-4c5d-9ae0-22edaa58f9ce) |
| A.8.2 | Privileged access rights | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [b5b74665](http://127.0.0.1:64984/#view=scope56&assessment=ca7c4334-dd1b-45cc-9b42-69c5ee5f6d20&control=A.8.2&job=b5b74665-b92e-4606-94f4-f3e2596767f3) |
| A.8.3 | Information access restriction | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [deae873e](http://127.0.0.1:64984/#view=scope56&assessment=84085138-2905-44d9-82e9-8c98de3c1166&control=A.8.3&job=deae873e-1768-4ebb-9ca3-52bc3ebd1c5f) |
| A.8.4 | Access to source code | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [1d04a0f0](http://127.0.0.1:64984/#view=scope56&assessment=b4b97771-70a2-4fe1-bfc1-bb79b863bd2c&control=A.8.4&job=1d04a0f0-91e6-4ec8-873b-4dad0acdafc4) |
| A.8.5 | Secure authentication | XLSX/JSON/DOCX | 3 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [abec1954](http://127.0.0.1:64984/#view=scope56&assessment=3507dccd-8610-4ead-a1ad-2af3771104c3&control=A.8.5&job=abec1954-1bb1-47ac-ba39-1ae85738e5af) |
| A.8.6 | Capacity management | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [7ea8b6c8](http://127.0.0.1:64984/#view=scope56&assessment=26289c43-4052-41cd-ad4e-40cdc3c2f4ca&control=A.8.6&job=7ea8b6c8-3eb1-47cf-9823-e33851d4dffa) |
| A.8.7 | Protection against malware | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [bd05b930](http://127.0.0.1:64984/#view=scope56&assessment=8e099a59-3e03-4829-b837-60b0cbbe42fa&control=A.8.7&job=bd05b930-d33c-4870-9700-9813650085ff) |
| A.8.8 | Management of technical vulnerabilities | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [931c0475](http://127.0.0.1:64984/#view=scope56&assessment=5843e274-6dbd-4a7c-9db9-56cda20371da&control=A.8.8&job=931c0475-e37b-4b95-8b23-213931ac2278) |
| A.8.9 | Configuration management | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [1bbc61f2](http://127.0.0.1:64984/#view=scope56&assessment=b43cf9c9-eddf-47a2-ada8-e34b9aa98827&control=A.8.9&job=1bbc61f2-5a74-42fa-9702-36c579b36385) |
| A.8.10 | Information deletion | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [35441b5a](http://127.0.0.1:64984/#view=scope56&assessment=1d719880-e0aa-4e73-8107-23eb07a57353&control=A.8.10&job=35441b5a-e487-42f6-9522-c28f19819b20) |
| A.8.11 | Data masking | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [fdb8871d](http://127.0.0.1:64984/#view=scope56&assessment=f10b37d5-96d9-4f32-a065-7a6d4c41c7d8&control=A.8.11&job=fdb8871d-7389-48b9-9753-6eb0e7965e75) |
| A.8.12 | Data leakage prevention | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [80106830](http://127.0.0.1:64984/#view=scope56&assessment=3e4585dc-b4ce-4f6d-8b8e-3dedf3ba9351&control=A.8.12&job=80106830-6ea4-44b6-a540-e2d96b1c0ebc) |
| A.8.13 | Information backup | TXT/JSON | 2 / 1 | [`mã`](../agent_core/operational_sources.py) · [`test`](../tests/test_operational_sources.py) | [c4b88b8b](http://127.0.0.1:51659/#view=scope56&assessment=b0f3c106-787c-4a6f-850c-7e69f7c240c9&control=A.8.13&job=c4b88b8b-957d-4ee9-8050-6c55deb68f55) |
| A.8.14 | Redundancy of information processing facilities | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [25507b87](http://127.0.0.1:64984/#view=scope56&assessment=cb48ac07-e143-4c31-aa38-68291d7ad284&control=A.8.14&job=25507b87-a697-4a0b-bcc4-c87591e9c92f) |
| A.8.15 | Logging | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [2de79a05](http://127.0.0.1:64984/#view=scope56&assessment=440f1ada-c04d-4c0b-bec1-c55aa4771e10&control=A.8.15&job=2de79a05-dd56-435f-a6e8-e3ca3e9db1d0) |
| A.8.16 | Monitoring activities | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [cf8fe75f](http://127.0.0.1:64984/#view=scope56&assessment=585f8836-f6d1-47b8-b93f-7c0bf030799a&control=A.8.16&job=cf8fe75f-1904-4b12-8c16-6d445220cc5a) |
| A.8.17 | Clock synchronization | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [5ba3ccb6](http://127.0.0.1:64984/#view=scope56&assessment=0026faca-6fee-4762-bbcb-37bb7f4cb729&control=A.8.17&job=5ba3ccb6-798e-4140-95ae-62167ac47535) |
| A.8.18 | Use of privileged utility programs | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [772b6d0e](http://127.0.0.1:64984/#view=scope56&assessment=e06039c2-a5d2-4c5b-b6eb-5d15067c9833&control=A.8.18&job=772b6d0e-48f9-4868-96ec-f51ffb21f2c8) |
| A.8.19 | Installation of software on operational systems | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [6dd9fc5f](http://127.0.0.1:54615/#view=scope56&assessment=9aae1baa-fc60-4a3f-b688-047f5007bbf1&control=A.8.19&job=6dd9fc5f-d47f-4849-93d4-acf0363c909d) |
| A.8.20 | Networks security | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [4c65f2c1](http://127.0.0.1:64984/#view=scope56&assessment=26faa303-005a-44c9-b3ad-95c097a4430d&control=A.8.20&job=4c65f2c1-9445-4f76-9af4-547b9cde0e57) |
| A.8.21 | Security of network services | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [5e01c214](http://127.0.0.1:54615/#view=scope56&assessment=494bd11a-fecf-46ee-a100-3364936d0f54&control=A.8.21&job=5e01c214-f620-40f5-a4fd-f0dd4d4b3a32) |
| A.8.22 | Segregation of networks | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [1434b9e7](http://127.0.0.1:64984/#view=scope56&assessment=1ccd2217-fec1-4966-abe4-73eb726f3b21&control=A.8.22&job=1434b9e7-61e1-4ddd-a12a-aaea2503ed95) |
| A.8.23 | Web filtering | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [9d54c6e8](http://127.0.0.1:64984/#view=scope56&assessment=71e71bc7-6472-466a-8cd7-e0442212ce14&control=A.8.23&job=9d54c6e8-e10f-4c73-ab60-90b15c41ba15) |
| A.8.24 | Use of cryptography | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [024ed3d9](http://127.0.0.1:64984/#view=scope56&assessment=373ce186-bb95-4e52-9265-756b53eff604&control=A.8.24&job=024ed3d9-c916-4b4e-aa9b-8113250029d1) |
| A.8.25 | Secure development life cycle | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [00ab07d7](http://127.0.0.1:64984/#view=scope56&assessment=eb9b61e7-f81b-456e-8ec5-1c0d0e0f0b6e&control=A.8.25&job=00ab07d7-e13e-46b4-904c-78bec57ac02e) |
| A.8.26 | Application security requirements | XLSX/JSON/DOCX | 1 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [2b0ec2f3](http://127.0.0.1:64984/#view=scope56&assessment=41b877d6-4479-4f76-98df-aa0dc4848761&control=A.8.26&job=2b0ec2f3-9fbc-4e10-9e34-d3cc7121c506) |
| A.8.27 | Secure system architecture and engineering principles | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [f24770d4](http://127.0.0.1:64984/#view=scope56&assessment=ac1ec128-02ed-4d60-bff8-a17df198f4de&control=A.8.27&job=f24770d4-177f-45d0-ad23-b9ed1bf3bef0) |
| A.8.28 | Secure coding | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [67c78439](http://127.0.0.1:64984/#view=scope56&assessment=eebf2b55-d843-49f3-84e1-a55ab740d6ff&control=A.8.28&job=67c78439-92bd-400f-9603-904ea134ec4c) |
| A.8.29 | Security testing in development and acceptance | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [db118bc0](http://127.0.0.1:64984/#view=scope56&assessment=d21a734d-3e2d-41bc-89c3-f01bfff430f9&control=A.8.29&job=db118bc0-dfd1-4c04-af5d-163561c3faf8) |
| A.8.30 | Outsourced development | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [ccbe59b3](http://127.0.0.1:64984/#view=scope56&assessment=74a77701-409a-49f9-86f8-5b7f6d927e71&control=A.8.30&job=ccbe59b3-511d-4832-ba45-edc7f09e3bb6) |
| A.8.31 | Separation of development, test and production environments | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [04ff33b1](http://127.0.0.1:64984/#view=scope56&assessment=52e5c814-39a6-4182-86a6-0b22f04bbb88&control=A.8.31&job=04ff33b1-c132-4171-962d-3aa4c38a832b) |
| A.8.32 | Change management | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [0ea8caf4](http://127.0.0.1:64984/#view=scope56&assessment=b46504be-77fd-4715-8518-22d1693f4252&control=A.8.32&job=0ea8caf4-8758-45c1-9513-75de8ef47c72) |
| A.8.33 | Test information | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [fb4fe459](http://127.0.0.1:64984/#view=scope56&assessment=a7326b79-b215-4694-b513-c02e429873e2&control=A.8.33&job=fb4fe459-b7ab-4903-9e51-52eddb6b8181) |
| A.8.34 | Protection of information systems during audit testing | XLSX/JSON/DOCX | 2 / 3 | [`mã`](../agent_core/technical_sources.py) · [`test`](../tests/test_technical_sources.py) | [bccb95f3](http://127.0.0.1:64984/#view=scope56&assessment=ca2b5d5c-9b03-4097-9ab6-770dbb843bbb&control=A.8.34&job=bccb95f3-8022-4c8a-9c84-e5fcbc8a653f) |

### Kết quả và giới hạn

A.6.3 có bảy ca đào tạo cũ và ba ca có bài kiểm tra gốc, kèm bổ sung chứng từ;
A.6 còn lại: lượt đầu18/21 đi qua mapper (19/21 chỉ so nhãn), A.6.8 kiểm lại3/3.
A.7 ngoàiA.7.2:39/39 khớp nhãn thiết kế; A.7.14 bad có invalid_payload rồi retry
chọn công cụ thành công, vẫn degraded, không phải tự thay bằng công cụ fallback.
A.8 ngoàiA.8.13:99/99 khớp thiết kế,295 HTTP200,98 trace thường/một degraded;
thời gian từ job đầu tới job cuối1004,97 giây, gồm khoảng giữa các thao tác.
Mã đầu làabc7598 cộng manifest diff; không gán SHA commit mới cho trace cũ.
Phát lại nguồn bằng mã cập nhật:99/99 không đổi nhãn tiêu chí/kết luận, không gọi model.
Kiểm mới hai mãA.8.19/A.8.21:6/6,18 HTTP200, trường hiệu lực và đoạn DOCX mở được trên Edge.

Các mẫu số trên là ca tổng hợp kiểm hợp đồng nguồn, chưa phải benchmark độc lập
để ước lượng độ đúng ISO hay nhãn chuyên gia. Không đổi11/15 PASS, AC06 0/27,
A.8.8 0/2, quyền ISO/VM, trạng thái zlib1g hoặc SoA đợt chính.
Không có thêm thao tác OS/AD/GPO hoặc xác nhận người thật đã đào tạo/bàn giao.

### Kiểm cuối và cách mở

Sau hậu kiểm tên tiêu chí nhân sự và roster sai kỳ: **1298 Python đạt**, tám
PostgreSQL skip mặc định; bảy bài mới giữ unknown cho người ngoài kỳ. Lượt mới
A.6.2 ba bộ/9 HTTP200 đã mở trên Edge, phân biệt điều khoản với ký xác nhận.
56 dòng JSON giữ `criteria` của lượt gốc và `catalog_criteria` để đối chiếu tên.
Mốc1291 bên dưới là trước phần hậu kiểm này, không phải số mới nhất.

1291 Python đạt/tám PostgreSQL skip ở lệnh mặc định; chạy DB mới riêng8/8 ở
`work/native-final-postgres-1212/`. JavaScript28/28, lint/build/Ruff/mypy đạt.
Sáu trang bảo vệ cũ và payload giữ đúng hash. Edge đã bấm từ trang này vào
A.6.3 vàA.8.19 đúng mã lượt, mở đoạn nguồn/hash và refresh; thẩm định/SoA thử
được kiểm riêng theo ba chu trình. Không ghi thời lượng Toàn diễn tập.

```powershell
Start-Process msedge.exe (Resolve-Path 'docs/defense/control-records-56.html').Path
```

Muốn tạo dữ liệu/lượt mới, dùng runner ở biên bản từng nhóm. Mở PowerShell mới
khi đổi nhóm hoặc xóa cờ `ISO_*_SOURCE_TRIAL` của nhóm trước; chỉ bật một nhóm
và không bật cùng `ISO_REAL_CONTROL_BATCH`. Cần Docker/Ollama/Edge như README.
Các API còn lưu dùng tài khoản thử được giữ mã hóa trong thư mục DB thử; không
đặt mật khẩu trong tài liệu công khai. CLI `--resume-record-matrix` chỉ phục vụ
DB đang giữ, không phải lệnh tái tạo từ máy khác.

Khi mở lại ngày12/12, Windows từ chối bind cổng cũ57395 của nhóm nhân sự. Đã giữ
nguyên biên nhận đo gốc và phục vụ cùng DB/mã lượt ở63104; các link trong bảng này
đã đổi cổng phục vụ. `native-source-summary`/audit giữ URL lịch sử ở thời điểm đo.
Biên nhận phục vụ riêng `work/people-source-live-1212.json`, không phải phép đo mới:
`python run_isolated_acceptance.py --resume-record-matrix work/people-source-live-1212.json`.
Tám nhóm API lab và ba nhóm dữ liệu mới đều đã kiểm health; không đổi cấu hình
Windows, đầu việc gốc ở8000 hoặc kết quả đánh giá đã lưu.

### Các nhóm đã push và CI

| Commit | Nhóm việc | CI |
| --- | --- | --- |
| [f8e7852](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/f8e7852) | A.6.3 nguồn đào tạo/khắc phục | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48931235076) |
| [9690099](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/9690099) | Runner tuần tự/checkpoint và viện dẫn rỗng | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48932449437) |
| [2a3ff14](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/2a3ff14) | A.7.2/A.8.13 nguồn và khắc phục | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48933440090) |
| [c60f138](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/c60f138) | Bảy mã nhân sự và metadata chọn công cụ | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48935456608) |
| [abc7598](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/abc7598) | 13 mã vật lý theo biên bản | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48937065223) |
| [626b095](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/626b095) | 33 mã công nghệ và báo cáo từng tiêu chí | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48938088205) |
| [936bfd6](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/936bfd6) | Đoạn DOCX và lý do đối chiếu | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48938503999) |
| [4ac620d](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/4ac620d) | Bộ đề/bài làm A.6.3 đến SoA | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48939561413) |
| [835c876](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/835c876) | Bản đồ nguồn56 và báo cáo thực chạy | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48940146989) |

Commit chốt bản đồ/biên bản này được báo riêng trong bàn giao; không tự nhận
CI của commit tài liệu trước khi workflow của chính SHA đó kết thúc.

## Lịch sử nền hợp đồng trường dữ liệu

Các mốc dưới đây được giữ để truy lịch sử; số mã còn thiếu adapter và112 phép
so là trạng thái ở từng mốc đó, đã được cập nhật bằng phần nguồn mới phía trên.

**Cập nhật nguồn vật lý:** [13 adapter A.7 theo hồ sơ gốc](evidence/PHYSICAL_RAW_SOURCE_1212.md),
39/39 ca thử đi qua mapper, gồm một lượt degraded. Bảng nền dưới đây giữ lịch sử
phạm vi luật hợp đồng; không dùng nhãn đó thay cho phạm vi adapter mới.

**Đợt nguồn nhân sự tiếp theo:** [bảy adapter A.6 còn lại](evidence/PEOPLE_RAW_SOURCE_1212.md)
đã có dữ liệu CSV/DOCX gốc và lượt Qwen thực; cùng A.6.3 thành8/8 mã con người có
mapper nguồn theo đối tượng trong phạm vi hồ sơ đã định nghĩa. Tính cả A.7.2 và
A.8.13, có10 mã được bổ sung adapter nguồn riêng sau `9f12b9f`; không tính đây
là đã hoàn tất adapter mới cho46 mã còn lại hoặc xác thực toàn bộ nội dung ISO.

**Bổ sung sau reader `9f12b9f`:** A.6.3 đã đọc XLSX/CSV gốc cho 50 nhân viên;
A.7.2 đọc/ghép quyền và nhật ký theo vùng/thời điểm; A.8.13 đối chiếu bytes bản
sao–khôi phục. Ba chu trình khắc phục có vai trò thử, nguồn mới, đánh giá lại và
SoA đã chạy; xem [A.6.3](evidence/A63_RAW_SOURCE_ACCEPTANCE_1212.md) và
[hai ca vận hành thử](evidence/OPERATIONAL_SOURCE_LOOPS_1212.md).
[Runner Qwen 56](evidence/CONTROL_BATCH_QWEN_1212.md) là kiểm đường chạy hồ sơ cấu trúc:
56 job hoàn tất/52 trace thường/bốn degraded, khớp smoke55/56. Không thay cột
"thiếu để kết luận toàn control" bằng số lượt Qwen hoặc coi53 mã khác đã có
adapter nguồn nghiệp vụ mới.

**Kết quả:** 56/56 mã có profile đối chiếu hồ sơ chạy được trong LangGraph/React; chưa phải 56 control được nghiệm thu toàn nội dung ISO. Bộ luật nghiên cứu so hai tiêu chí trường dữ liệu mỗi mã, tổng 112 phép so. Hồ sơ và chính sách do người dùng cung cấp vẫn cần xác thực/thẩm định.

Nền rà `de89f34`; nền registry `2c7cd98`; tích hợp `53916cb`; runner/CI `2763376`. [Hợp đồng và đường dùng](CONTROL_RECORD_RULES_56.md) · [JSON tổng hợp](control-records-summary-1212.json) · [Registry thực thi](../configs/control_record_rules.json).

## Trước và sau

| Nhóm | Có xử lý riêng ít nhất một phần trước | Profile hồ sơ sau | Trường hợp kỹ thuật đã kiểm | Probe Docker đại diện |
|---|---:|---:|---:|---:|
| A.6 | 8/8 | 8/8 | 56/56 | 0/8 |
| A.7 | 5/14 | 14/14 | 98/98 | 0/14 |
| A.8 | 18/34 | 34/34 | 238/238 | 18/34 |
| Tổng | 31/56 (55,4%) | 56/56 (100% hợp đồng hồ sơ) | 392/392 | 18/56 (32,1%) |

25 mã trước chỉ có luồng tài liệu nay có phép đối chiếu trường nghiệp vụ riêng. Không cộng 25 profile này thành 25 probe mới. 56 mã đều còn giới hạn khi xét toàn bộ nội dung control; không gọi 100% hợp đồng dữ liệu là 100% đề tài hoặc tỷ lệ tuân thủ doanh nghiệp.

Mỗi mã đã kiểm đạt, không đạt, một phần, thiếu, mâu thuẫn, sai đợt và loại trừ bằng quyết định tin cậy. Đó là 7 trường hợp kỹ thuật/mã; nguồn và nhãn mong đợi tổng hợp được khóa trước khi chạy. Không phải bộ đối chiếu chuyên gia.

## Đủ từng mã

Mọi dòng dưới đều có kiểm đơn vị, graph và HTTP/PG cho hồ sơ đạt; ba nhóm có đại diện Edge, tải nguồn, reload, thẩm định thử bằng vai trò khác và xuất SoA. “Có” ở cột probe chỉ là thuộc tính lab đã nghiệm thu trước, không phải toàn control.

| Mã | Tên tiếng Việt (nhóm dịch) | Trước | Hai phép đối chiếu mới | Probe lab | Còn thiếu để kết luận toàn control |
|---|---|---|---|---|
| A.6.1 | Sàng lọc | Chuyên biệt một phần | `screened_at` before `employment_started_at`; `required_screening_roles` subset `reviewed_roles` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.2 | Điều khoản tuyển dụng | Chuyên biệt một phần | `in_scope_employees` subset `contract_signatories`; `required_security_clauses` subset `contract_clause_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.3 | Nhận thức, giáo dục và đào tạo ATTT | Chuyên biệt một phần | `required_learner_ids` subset `completed_learner_ids`; `retest_score` min `training_min_score` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.4 | Quy trình kỷ luật | Chuyên biệt một phần | `published_procedure_version` equal `approved_procedure_version`; `required_recipient_ids` subset `communication_receipt_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.5 | Trách nhiệm sau nghỉ việc/chuyển công tác | Chuyên biệt một phần | `remaining_active_accounts` subset `approved_retention_accounts`; `required_return_asset_ids` subset `receipted_asset_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.6 | Thỏa thuận bảo mật | Chuyên biệt một phần | `in_scope_parties` subset `nda_signatories`; `signed_document_versions` subset `valid_document_versions` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.7 | Làm việc từ xa | Chuyên biệt một phần | `remote_users` subset `approved_remote_users`; `remote_asset_ids` subset `protected_asset_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.8 | Báo cáo sự kiện ATTT | Chuyên biệt một phần | `reported_event_ids` subset `received_event_ids`; `response_seconds` max `max_response_seconds` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.7.1 | Vành đai an ninh vật lý | Chuyên biệt một phần | `required_zone_ids` subset `inspected_zone_ids`; `required_boundary_points` subset `protected_boundary_points` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.2 | Kiểm soát ra vào | Luồng tài liệu chung | `entry_subject_ids` subset `authorized_subject_ids`; `visitor_event_ids` subset `escorted_visitor_event_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.3 | Bảo vệ văn phòng, phòng và cơ sở | Luồng tài liệu chung | `required_room_ids` subset `inspected_room_ids`; `after_hours_room_ids` subset `secured_room_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.4 | Giám sát an ninh vật lý | Luồng tài liệu chung | `required_monitoring_points` subset `covered_monitoring_points`; `retention_days` min `required_retention_days` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.5 | Bảo vệ trước nguy cơ vật lý và môi trường | Luồng tài liệu chung | `identified_hazard_ids` subset `mitigated_hazard_ids`; `environment_test_at` fresh `inspection_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.6 | Làm việc trong khu vực an toàn | Luồng tài liệu chung | `secure_area_visits` subset `supervised_visits`; `secure_area_worker_ids` subset `briefed_worker_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.7 | Bàn sạch và màn hình sạch | Chuyên biệt một phần | `screen_lock_seconds` max `max_screen_lock_seconds`; `inspected_desk_ids` subset `clear_desk_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.8 | Bố trí và bảo vệ thiết bị | Luồng tài liệu chung | `critical_asset_ids` subset `located_asset_ids`; `exposed_asset_ids` subset `physically_protected_asset_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.9 | An toàn tài sản ngoài cơ sở | Chuyên biệt một phần | `offsite_asset_ids` subset `authorized_offsite_asset_ids`; `offsite_asset_ids` subset `protected_offsite_asset_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.10 | Phương tiện lưu trữ | Chuyên biệt một phần | `observed_media_ids` subset `registered_media_ids`; `transferred_media_ids` subset `custody_receipt_media_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.11 | Tiện ích hỗ trợ | Luồng tài liệu chung | `tested_autonomy_minutes` min `required_autonomy_minutes`; `utility_maintenance_at` fresh `utility_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.12 | An toàn cáp | Luồng tài liệu chung | `required_cable_routes` subset `inspected_cable_routes`; `exposed_cable_routes` subset `protected_cable_routes` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.13 | Bảo trì thiết bị | Luồng tài liệu chung | `due_maintenance_asset_ids` subset `maintained_asset_ids`; `maintenance_completed_at` fresh `maintenance_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.14 | Thải bỏ/tái sử dụng thiết bị an toàn | Chuyên biệt một phần | `disposed_media_ids` subset `sanitization_receipt_media_ids`; `disposed_asset_id` equal `authorized_disposal_asset_id` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.8.1 | Thiết bị đầu cuối | Chuyên biệt một phần | `in_scope_endpoint_ids` subset `protected_endpoint_ids`; `encryption_required_asset_ids` subset `encrypted_asset_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.2 | Quyền truy cập đặc quyền | Chuyên biệt một phần | `observed_privileged_grants` subset `approved_privileged_grants`; `privilege_review_at` fresh `privilege_review_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.3 | Hạn chế truy cập thông tin | Chuyên biệt một phần | `observed_access_pairs` subset `authorized_access_pairs`; `access_review_at` fresh `access_review_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.4 | Truy cập mã nguồn | Luồng tài liệu chung | `repository_write_subjects` subset `approved_repository_writers`; `required_reviewers` min `policy_min_reviewers` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.5 | Xác thực an toàn | Chuyên biệt một phần | `mfa_required_accounts` subset `mfa_enforced_accounts`; `password_min_length` min `policy_password_min_length` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.6 | Quản lý năng lực tài nguyên | Luồng tài liệu chung | `peak_utilization_percent` max `capacity_limit_percent`; `required_alert_ids` subset `delivered_alert_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.7 | Chống mã độc | Chuyên biệt một phần | `in_scope_endpoint_ids` subset `active_protection_endpoint_ids`; `signature_updated_at` fresh `signature_expiry_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.8 | Quản lý lỗ hổng kỹ thuật | Chuyên biệt một phần | `required_scan_period_ids` subset `completed_scan_period_ids`; `required_patch_ids` subset `verified_installed_patch_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.9 | Quản lý cấu hình | Chuyên biệt một phần | `observed_config_sha256` equal `approved_baseline_sha256`; `observed_change_ids` subset `authorized_change_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.10 | Xóa thông tin | Chuyên biệt một phần | `expired_object_ids` subset `deletion_receipt_object_ids`; `deleted_object_id` equal `retention_scope_object_id` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.11 | Che giấu dữ liệu | Luồng tài liệu chung | `required_sensitive_fields` subset `masked_fields`; `unmasked_reader_ids` subset `authorized_unmasked_reader_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.12 | Ngăn rò rỉ dữ liệu | Chuyên biệt một phần | `prohibited_transfer_ids` subset `blocked_transfer_ids`; `blocked_transfer_ids` subset `audited_transfer_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.13 | Sao lưu | Chuyên biệt một phần | `backup_content_sha256` equal `restored_content_sha256`; `backup_id` equal `restored_backup_id` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.14 | Dự phòng hệ thống xử lý | Luồng tài liệu chung | `measured_recovery_seconds` max `rto_seconds`; `before_failover_data_sha256` equal `after_failover_data_sha256` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.15 | Ghi nhật ký | Chuyên biệt một phần | `emitted_event_ids` subset `received_event_ids`; `sealed_log_sha256` equal `observed_log_sha256` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.16 | Giám sát hoạt động | Chuyên biệt một phần | `expected_detection_ids` subset `detected_event_ids`; `detected_event_ids` subset `triaged_event_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.17 | Đồng bộ đồng hồ | Chuyên biệt một phần | `absolute_clock_offset_ms` max `max_clock_offset_ms`; `configured_time_source` equal `approved_time_source` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.18 | Tiện ích đặc quyền | Luồng tài liệu chung | `observed_privileged_utilities` subset `approved_privileged_utilities`; `utility_executor_ids` subset `approved_executor_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.19 | Cài đặt phần mềm | Chuyên biệt một phần | `installed_package_versions` subset `approved_package_versions`; `installation_actor_ids` subset `approved_installer_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.20 | An ninh mạng | Chuyên biệt một phần | `observed_open_services` subset `approved_open_services`; `prohibited_flow_ids` subset `denied_flow_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.21 | An toàn dịch vụ mạng | Luồng tài liệu chung | `service_configuration_version` equal `approved_service_configuration_version`; `measured_service_recovery_seconds` max `contractual_recovery_seconds` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.22 | Phân tách mạng | Chuyên biệt một phần | `prohibited_zone_flow_ids` subset `denied_zone_flow_ids`; `required_business_flow_ids` subset `successful_business_flow_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.23 | Lọc web | Luồng tài liệu chung | `prohibited_test_domain_ids` subset `blocked_test_domain_ids`; `allowed_test_domain_ids` subset `reachable_test_domain_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.24 | Sử dụng mật mã | Chuyên biệt một phần | `observed_crypto_suites` subset `approved_crypto_suites`; `key_rotated_at` fresh `key_rotation_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.25 | Vòng đời phát triển an toàn | Luồng tài liệu chung | `required_sdlc_gate_ids` subset `passed_sdlc_gate_ids`; `release_commit` equal `security_gate_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.26 | Yêu cầu an toàn ứng dụng | Luồng tài liệu chung | `required_security_requirement_ids` subset `specified_security_requirement_ids`; `specified_security_requirement_ids` subset `verified_requirement_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.27 | Kiến trúc và nguyên tắc hệ thống an toàn | Luồng tài liệu chung | `identified_threat_ids` subset `mitigated_threat_ids`; `implemented_architecture_version` equal `approved_architecture_version` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.28 | Lập trình an toàn | Luồng tài liệu chung | `unresolved_critical_sast_findings` max `max_critical_sast_findings`; `sast_commit` equal `release_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.29 | Kiểm thử an toàn khi phát triển/nghiệm thu | Luồng tài liệu chung | `required_security_test_ids` subset `executed_security_test_ids`; `tested_build_sha256` equal `accepted_build_sha256` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.30 | Phát triển thuê ngoài | Luồng tài liệu chung | `required_vendor_security_clauses` subset `signed_vendor_clause_ids`; `vendor_delivery_commit` equal `reviewed_delivery_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.31 | Tách môi trường phát triển/kiểm thử/vận hành | Luồng tài liệu chung | `observed_cross_environment_grants` subset `approved_cross_environment_grants`; `prohibited_environment_flow_ids` subset `denied_environment_flow_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.32 | Quản lý thay đổi | Chuyên biệt một phần | `executed_change_sha256` equal `approved_change_sha256`; `rollback_result_sha256` equal `rollback_expected_sha256` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.33 | Thông tin kiểm thử | Luồng tài liệu chung | `test_data_sources` subset `authorized_test_data_sources`; `unmasked_sensitive_record_count` max `max_unmasked_sensitive_records` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.34 | Bảo vệ hệ thống khi kiểm toán | Luồng tài liệu chung | `audit_operation_ids` subset `approved_audit_operation_ids`; `audit_write_operation_ids` subset `approved_audit_write_operation_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |

## Phạm vi đã kiểm và giới hạn

- Luật đối chiếu trả từng nhãn, trường, giá trị và nguồn; dữ liệu sai hiệu lực/phạm vi, thiếu hoặc mâu thuẫn không tự thành Không đạt. Không áp dụng cần quyết định từ luồng có quyền. Không lấy trường applicable trong nguồn làm phê duyệt.
- A.6: NDA đã đọc không thay chữ ký; số không tài khoản còn lại cần tập người trong phạm vi. A.7: record_rows giữ địa điểm/tài sản/lần kiểm/người ghi/người xác nhận; phần mềm chưa xác thực việc quan sát ngoài đời.
- 16 A.8 mới nhận hồ sơ có cấu trúc về quyền repo, năng lực, masking, dự phòng, tiện ích, SLA, lọc web, SDLC, yêu cầu, kiến trúc, SAST, test/build, nhà cung cấp, môi trường, dữ liệu thử và kiểm toán. Chưa tự kết nối mọi nhà cung cấp, tự quét mã nguồn, kiểm chứng nội dung masking hoặc thực thi failover chỉ từ các trường tóm tắt.
- 18 probe cũ vẫn có giới hạn: kiểm một thư mục/ứng dụng/tệp không thành toàn firewall, phân vùng mạng hoặc mã hóa đĩa. Không chạy lại thao tác ghi/patch. Hồi quy A.8.8/A.8.19 giữ nguồn và cơ chế duyệt cũ.
- GNU Find 2/2 thuộc A.8.19 / installation_restricted trên thư mục thử, không được tính thêm thành nghiệm thu A.8.3. [Nguồn đối chứng](DOI_CHIEU_QUYEN_GHI_LINUX_1211.md).
- 26 mã MVP, 26 tiêu chí, 20 họ kịch bản và 3 chính sách vẫn được validator chấp nhận. Bốn mã A.5.9/A.5.11/A.5.16/A.5.18 ở ngoài56 giữ evaluator cũ; có hồi quy không bị registry56 chặn.

## Nghiệm thu ứng dụng và dữ liệu vận hành

DB thử giữ 56 nguồn/56 lượt đánh giá; mô hình chọn công cụ giả lập được ghi MOCK_TEST_ONLY. Ba hồ sơ A.6.2, A.7.2, A.8.28 chạy Qwen2.5:7b thật có 9 HTTP 200; kết luận hai trường do luật xác định, không phải phép đo độ đúng ngữ nghĩa của Qwen. Trace, bản nguồn và thẩm định thử cùng mã đợt. Cùng một tài khoản thẩm định thử giữ Chưa đủ bằng chứng cho cả ba hồ sơ theo tiêu chí toàn control; admin thử ghi tính áp dụng và SoA vẫn DRAFT_NOT_APPROVED.

Đợt chính không nhận dữ liệu thử: 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu nguồn; 0 thẩm định hiện hành, 0 quyết định áp dụng. A.6.2 còn bản gốc chưa hợp lệ. zlib1g vẫn chờ xác minh, sáu tham chiếu không tự tạo kết luận. Checklist giữ11/15: AC06/AC13 một phần, AC03/AC11 bị chặn; chuyên gia AC06 0/27 và A.8.8 0/2.

## Chạy lại từ gốc repo

Kết quả cuối trên mã `2763376` cộng tài liệu bàn giao: **1.020 Python đạt**,
8 PostgreSQL bỏ qua ở lệnh mặc định nhưng đã chạy riêng **8/8**; JavaScript **28/28**,
lint/build, Ruff và mypy 38 tệp đạt. CI `2763376` đạt Ubuntu, Windows và integration,
bao gồm lệnh `records` mới. [Mở CI của mã đã kiểm](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48922875753).
Edge kiểm đủ56 dòng báo cáo, mẫu hồ sơ trống, nguồn đúng hash, reload và SoA có
phạm vi SUPPLIED_RECORD_FIELDS_ONLY. Lượt source sạch cục bộ dùng dependency Python
đã cài; CI cài dependency mới. Cả hai không dùng DB hoặc dữ liệu work cũ làm đầu vào.

Bổ sung sau bàn giao: bộ luật không bỏ qua nguồn khác chưa được diễn giải khi cùng
lượt có hồ sơ có cấu trúc. Giữ Chưa đủ bằng chứng, chỉ mã nguồn cần thẩm định;
kiểm qua graph chính cho ba nhóm. Các lượt dương tính đã lưu trên2763376 chỉ có
nguồn protocol phù hợp nên không đổi kết quả hoặc gán SHA mới cho lượt model cũ.
Sau bổ sung này: **1.024 Python đạt**, 8 PostgreSQL skip ở lệnh mặc định; bốn ca
gate mới gồm một ca bộ luật và ba ca graph. Bộ392 và các phép đo model cũ giữ nguyên.

```powershell
.\.venv\Scripts\python.exe scripts/check_control_record_matrix.py --output work/luat-56-moi
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --output work/luong-56-moi
```

Lệnh đầu không cần DB/model, xuất HTML/JSON/CSV và manifest 392 đầu vào thử. Lệnh sau dùng Docker/Playwright, tạo và dọn PostgreSQL riêng, không cần .env hoặc work cũ. Muốn selector thật cần Ollama/model cục bộ và thêm --real-model qwen2.5:7b. Không nhận các test này làm phiếu chuyên gia. Xem README để cài phụ thuộc trước.

Những phần kỹ thuật tiếp theo cần triển khai khi có đầu vào: reader cho định dạng gốc của từng hệ thống thay tóm tắt trường, đối chiếu liên dòng nhân sự/tài sản/phiên bản, thêm phép đo endpoint phù hợp và kiểm chứng đầy đủ các tiêu chí ngoài hai phép so. Hồ sơ vận hành thật, quan sát vật lý, nguồn ISO có quyền dùng, rà chuyên gia và quyền VM vẫn không thể tạo thay người có thẩm quyền.
