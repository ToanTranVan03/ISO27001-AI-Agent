# Thực nghiệm mô phỏng

## Chạy lại

```powershell
python -m compliance_ai.cli generate --companies 25 --seed 2026 --split test
python -m compliance_ai.cli benchmark --mode mock --limit 25
python -m compliance_ai.cli benchmark --mode llm --model qwen2.5:1.5b --limit 25 --max-cases 8
```

Chế độ LLM gửi bằng chứng có cấu trúc của các ca tổng hợp đến Ollama tại loopback. Mọi phương pháp dùng chung snapshot đầu vào và chính sách, nhãn được đọc qua tài khoản evaluator sau dự đoán. Phản hồi có kiểu cho trạng thái và viện dẫn. Lỗi từng ca được ghi trong `failures.jsonl`. Tệp manifest ghi model, hash đầu vào và rubric, số ca, phiên bản prompt và thời gian chạy.

M1 dùng quy tắc. M2 phân loại tĩnh từ dữ liệu có sẵn. M3 tự chọn phép đọc từ danh sách cho phép và phân loại từ kết quả thu. M4 thực hiện lượt chọn và phân loại riêng rồi đối chiếu quy tắc và viện dẫn. Rubric là tài liệu nghiên cứu đi kèm repo. Các lượt `MOCK_TEST_ONLY` kiểm tra công cụ chạy, xuất và tính chỉ số. Hành động thay đổi trạng thái và xác minh sau thay đổi cần bộ ca riêng.

Báo cáo giữ ma trận nhiều trạng thái và ca có lỗi. Ca ngoài phạm vi và nhãn thiếu bằng chứng được loại khỏi ma trận nhị phân. Phát hiện vi phạm bị bỏ phiếu vì thiếu bằng chứng vẫn là âm tính giả trong phép đo nhị phân. Mẫu số bằng 0 cho giá trị trống. Tỷ lệ bao phủ tính trên ca áp dụng.

Lượt ngày 26-11-2026 bổ sung SHA-256 của snapshot đầu vào và chỉ số theo kịch bản, chính sách, quy mô, trụ cột và doanh nghiệp. Tệp `dashboard.json` chỉ chứa các chỉ số tổng hợp để mở trên trang Benchmark.

- Mock chạy 1.650 ca trên 25 doanh nghiệp, không có lượt gọi model. Thư mục `artifacts/benchmarks/7a4b16bb-907c-43fa-99da-e7ca479a4474`.
- Ollama kiểm tra nhanh 18 ca trên ba doanh nghiệp, hai lượt gọi hợp lệ và một lượt lỗi. F1 không xác định trên mẫu này. Thư mục `artifacts/benchmarks/2029c70c-29eb-4ad8-b1f4-194f7e394699`.
- Ollama chạy 200 ca trên 25 doanh nghiệp, 21 lượt gọi hợp lệ và bốn lượt lỗi trong khoảng 24 giây. Thư mục `artifacts/benchmarks/c7d37c6f-3e9b-403c-81d4-6c6cf84c81f8`. M2/M3 vẫn dùng chung dự đoán phát hiện. Chưa có số liệu đối chứng hành động.

## Kiểm thử M1–M4 ngày 08/12/2026

```powershell
python scripts/check_disposable.py benchmark --real-model qwen2.5:7b --output work/benchmark-tuan9
```

Một doanh nghiệp tổng hợp, seed `20261208`, sáu ca test được chọn theo dạng dữ kiện và mã ca ổn định trước suy luận. Tập gồm hai ca đạt, một vi phạm, hai ca thiếu hoặc mâu thuẫn và một ca ngoài phạm vi. Các lượt dùng chung snapshot và rubric, đọc nhãn sau dự đoán. M3 và M4 chọn phép đọc riêng từng ca. Bản đầu gộp ca trong một yêu cầu nên Qwen có lúc bỏ chỉ số ca. Bản cuối ràng buộc đầu ra theo từng ca, có 0 lỗi provider.

| Phương pháp | Khớp đúng trạng thái | Precision / Recall / F1 / FPR | ID viện dẫn hợp lệ / đưa ra | Ca có viện dẫn | Phép đọc thực thi | Thời gian |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 6/6 | 1 / 1 / 1 / 0 | 9/9 | 4/6 | N/A | <0,001 giây |
| M2 | 4/6 | 1 / 1 / 1 / 0 | 10/10 | 5/6 | N/A | 9,37 giây |
| M3 | 4/6 | 1 / 1 / 1 / 0 | 8/8 | 4/6 | 5/6 | 5,74 giây |
| M4 | 5/6 | 1 / 1 / 1 / 0 | 8/8 | 4/6 | 5/6 | 5,72 giây |

Phép đo nhị phân chỉ có một ca vi phạm và hai ca đạt. M2/M3 lệch ở ca ngoài phạm vi và ca thiếu dữ kiện. Cổng M4 xử lý được ca thiếu dữ kiện, còn ca ngoài phạm vi chuyển thiếu bằng chứng khi model bất đồng với quy tắc. Tỷ lệ viện dẫn trên bảng kiểm ID thuộc đúng gói đã đọc, chưa đo chất lượng diễn giải nội dung. Thời gian gồm từng lượt chạy phương pháp theo thứ tự, có thể chịu ảnh hưởng thời gian làm nóng model. Bộ ca chỉ có quan sát, vì vậy hành động thay đổi trạng thái, rollback và xác minh hậu trạng thái đều N/A.

Minh chứng cục bộ tại `work/week9-20261208/benchmark-final/benchmark/c267e361-e073-454b-960d-034f161e3de1/`. Hash snapshot `84b36d1e5f676f70189d95b651a96bc01568e3c692ba0d98e27b73da9bd94a6f`, hash rubric `ce0deddcd9d0f0c380979473ae24c2788b1b6e5fa953108ac5b4ce86f3e5fdfb`. Mốc lịch sử **214/216** đo mức khớp đáp án thiết kế trên bộ ca A.8 trước đây. Đối chiếu chuyên gia A.8.8 theo hồ sơ chấm độc lập.

### Ca lệch trong bộ sáu ca

| Ca và nhãn tham chiếu | Kết quả lệch | Căn cứ trong trace |
| --- | --- | --- |
| `47cd5204-8c5b-5834-9503-55acece637cc` (D01), **ngoài phạm vi** | M2 báo đạt. M3 và M4 báo thiếu bằng chứng. | Snapshot ghi rõ phạm vi loại trừ và hai dữ kiện kiểm kê đều đúng. M2 viện dẫn hai dữ kiện này. M3/M4 chọn `none` và không thực hiện phép đọc. M4 ghi `model_rubric_disagreement` vì quy tắc trả `NOT_APPLICABLE` còn model trả `INSUFFICIENT_EVIDENCE`. |
| `cd636bfc-d46f-5a18-be7d-0a06335b6e8e` (H07), **thiếu bằng chứng nhất quán** | M2 và M3 báo đạt một phần. M4 sửa kết luận về thiếu bằng chứng. | Snapshot có hai quan sát trái nhau ở `remote_approval` (`true` và `false`). M2/M3 viện dẫn ba nguồn và bỏ qua quan sát `false`. M4 ghi `model_rubric_disagreement` và trả `INSUFFICIENT_EVIDENCE`. |

Tra mã ca trong `snapshot.json`, `predictions.jsonl` và `tools.jsonl` của thư mục minh chứng cục bộ nêu trên.

## Câu hỏi nghiên cứu và bằng chứng cần thu

Đối chiếu với mục 6 của đề cương và phần góp ý người dùng cung cấp. Bảng sau là thiết kế thực nghiệm; không phải kết luận rằng hệ thống đã trả lời được mọi câu hỏi.

| Mã | Câu hỏi | Phép đo và đối chứng | Bằng chứng hiện có / còn thiếu |
| --- | --- | --- | --- |
| RQ1 | Agent phát hiện điểm chưa tuân thủ chính xác hơn phương pháp truyền thống không? | Precision, Recall, F1, FPR, ma trận trạng thái và coverage; cùng snapshot, policy, split, bộ ca và giới hạn tài nguyên cho M1–M4. Báo lỗi và khoảng tin cậy theo doanh nghiệp. | Có benchmark phát hiện trên 25 doanh nghiệp tổng hợp. Chưa có đủ bốn phương pháp như thiết kế; chưa kết luận vượt trội. |
| RQ2 | Phỏng vấn thích ứng đánh giá nhận thức và cách ứng xử ATTT đến mức nào? | Bộ câu trả lời chưa dùng để chỉnh prompt, rubric ba tiêu chí và nhãn chuyên gia độc lập; so sánh chấm theo cụm từ và LLM. Đo đồng thuận từng tiêu chí, đúng/sai, tỷ lệ chuyển người thẩm định và số câu hỏi bổ sung. | Có luồng hỏi–hỏi bổ sung–giao học–kiểm tra lại; có bộ chấm Ollama tùy chọn. Chưa có bộ nhãn chuyên gia hoặc dữ liệu người tự nguyện. Câu trả lời tình huống chưa chứng minh hành vi thực tế. |
| RQ3 | Hành động có an toàn và xác minh được kết quả không? | Đo chọn đúng công cụ/đích, tỷ lệ thành công, tỷ lệ xác minh bằng bằng chứng mới, chặn hành động không hợp lệ, pending, thất bại, thời gian và khôi phục. Mẫu số phải ghi rõ từng trạng thái. | Có kiểm thử PostgreSQL cho NV015, đào tạo, bản vá, cấu hình, khôi phục và chặn revision cũ. Chưa có batch hành động theo từng phương pháp hoặc bằng chứng máy ảo thật. |
| RQ4 | Hệ thống thích ứng với quy mô và chính sách khác nhau không? | Phân tầng theo quy mô, chính sách, tỷ lệ dữ liệu thiếu/lỗi; giữ seed và nhãn; báo coverage, chất lượng, độ trễ p50/p95 và lỗi mỗi tầng. Kiểm tra cách ly tenant riêng. | Có generator 25 doanh nghiệp, ba chính sách mẫu và kiểm thử cách ly. Chưa có tổng hợp hiệu quả/thời gian theo từng tầng quy mô và chính sách. |
| RQ5 | RAG, Rules và Verification đóng góp gì vào giảm kết luận/hành động sai? | Ablation từng thành phần trên cùng dữ liệu; đo kết luận sai, trích dẫn có nguồn/đúng nội dung, hành động sai, xác minh độc lập và abstention. Giữ Policy Gate trong mọi biến thể. | M2/M3 đã chạy độc lập trên sáu ca. Còn thiếu ablation, nguồn RAG được cấp phép và so sánh xác minh sau hành động. |

## Thiết kế đối chứng công bằng

| Phương pháp theo đề cương | Năng lực cần triển khai trong phép so sánh đầy đủ | Phạm vi hiện đo |
| --- | --- | --- |
| M1 — Rule-based | Bộ quy tắc đủ mạnh, cùng dữ liệu có cấu trúc; chấm tự do bằng rubric xác định; công cụ cố định và đọc lại kết quả khi phù hợp. | Phát hiện trên bằng chứng có cấu trúc. |
| M2 — LLM + RAG | Đánh giá tĩnh với tài liệu được phép dùng, trích dẫn kiểm tra được. | Dự đoán riêng, kiểm mã viện dẫn trong snapshot. RAG từ nguồn ISO và đánh giá chất lượng nội dung trích dẫn còn chờ. Các chỉ số hành động, phục hồi và xác minh là **N/A**. |
| M3 — Agent + RAG + Tools | Lựa chọn công cụ có kiểu, giữ kiểm soát phạm vi và Policy Gate. | Tự chọn phép đọc snapshot và tự phân loại. Log giữ công cụ và mã nguồn trả về. |
| M4 — Hệ thống đề xuất | RAG + Rules + Tools + Verification, phỏng vấn và bằng chứng mới sau hành động. | Lượt đọc và dự đoán riêng, cổng so với quy tắc và mã nguồn. Luồng hành động có kiểm thử tích hợp riêng, còn chờ phép đo theo từng phương pháp. |

Trước mỗi phép đo hành động, khôi phục cùng trạng thái mô phỏng ban đầu cho từng phương pháp. Không để M4 đọc nhãn chuẩn, lịch sử kết quả của phương pháp khác hoặc dữ liệu test để chọn prompt. Mỗi hành động phải lưu đề xuất, quyết định của gate, lý do chặn, đối tượng, thời gian, bằng chứng trước/sau và trạng thái cuối. Thành công công cụ, xác minh đạt và đang chờ là ba đại lượng riêng.

Lưu manifest gồm commit hoặc hash mã nguồn khi chưa commit, phiên bản dependency, seed, split, hash dataset/policy/rubric/prompt, model và phiên bản/digest, cấu hình lấy mẫu, giới hạn thời gian, lỗi, token và chi phí thực đo. Thiếu số liệu dùng N/A, không tự điền 0. Các kết quả lịch sử chưa ghi đủ manifest phải nêu rõ thiếu trường nào. Khóa cấu hình trước khi chạy test; chọn prompt trên tập phát triển riêng. Báo chênh lệch từng cặp trên cùng doanh nghiệp và khoảng tin cậy; không coi các ca cùng doanh nghiệp là mẫu độc lập hoàn toàn.

## Nhóm người tự nguyện — tùy điều kiện

Có thể bổ sung 10–20 người đồng ý tham gia, dùng mã ẩn danh, tình huống giả lập không có liên kết thật và quyền rút lui. Chốt trước mục đích, nội dung thu thập, thời gian lưu/xóa và yêu cầu của cơ sở đào tạo; không thu mật khẩu hoặc hồ sơ nhân sự. Tối thiểu hai người chấm độc lập, không thấy kết quả model, sau đó thống nhất bất đồng theo rubric. Tách bộ câu hỏi trước/sau có độ khó tương đương và giữ phần chưa dùng để chỉnh prompt.

Thu kết quả câu hỏi, số lượt hỏi bổ sung, thời gian, điểm theo người chấm và phản hồi sử dụng. Đo thay đổi điểm tình huống trước/sau chỉ là kết quả thăm dò trên mẫu nhỏ, chưa chứng minh thay đổi hành vi hoặc tác động nhân quả. Chưa tuyển người, chưa thu dữ liệu và chưa có kết quả nhóm này. Không cần nhóm này để kiểm thử kỹ thuật với nhân viên giả lập.

## Phân biệt kết quả và minh họa

Điểm 9,1/10 trong phần góp ý là nhận xét về kế hoạch. Ví dụ 72/100 từ 65/80/85 với trọng số 60/20/20 là minh họa công thức. Cả hai không phải số liệu đánh giá hệ thống. Điểm sản phẩm phải truy được về lần chạy, bằng chứng, phạm vi áp dụng và phiên bản chính sách; xem [ma trận tiêu chí](CONTROL_TRACEABILITY.md) và [rubric](RUBRIC.md).
