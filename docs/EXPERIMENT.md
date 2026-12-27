# Báo cáo kết quả thực nghiệm · ISO27001-AI-Agent

## Đối chứng có cùng chỉ mục và thử lại demo · 14/12/2026

[Mở bảng số liệu và hash](a8-results/doi-chung-1214.json) · [Bộ 8 ca tổng hợp đã khóa](a8-results/ho-so-thu-1214.json) · [Mở demo Windows](archive/BAN_GIAO_BAO_VE_1213.md).

**Kết luận.** Không chứng minh ReAct chính xác hơn hoặc nhanh hơn tuyến tính. Qwen chọn nhóm nguồn để đọc. Luật hồ sơ quyết định nhãn. VERIFY kiểm căn cứ và có thể đưa hồ sơ về Chưa đủ bằng chứng. Việc có chỉ mục và việc thực sự đọc đủ nguồn là hai điều khác nhau.

- Phát lại ngoại tuyến phản hồi cũ với đầu vào không có chỉ mục tái hiện cả hai lỗi ở lần thứ hai (`repeat=1`). Qwen chọn dừng, sau VERIFY chỉ đọc biên nhận. R07 không thấy cấu hình nên báo thiếu nhầm. R09 chỉ thấy biên nhận bất lợi và bỏ qua cấu hình mâu thuẫn nên báo Không đạt. Lịch sử 43/45 giữ nguyên.
- Lần đo lại, cả hai bản có chỉ mục đều xử lý đúng R07 và R09 ở cả ba vòng. Trên bản hiện hành, R07 đọc `read_configuration` sau VERIFY rồi đánh giá lại Đạt. R09 thu hai nguồn trái chiều và một nguồn ngoài đợt, dừng ở giới hạn ba lần đọc và giữ Chưa đủ bằng chứng.
- Nền `895bd36` đã nhắc mô hình cân nhắc lại khi chọn dừng sớm. Trước thay đổi lần này, nhóm công cụ đã thử nhưng lỗi hoặc chỉ trả một phần bị loại khỏi kiểm tra độ phủ. [Hồi quy](../tests/test_react_collection_reliability.py) kiểm cả trường hợp đã có đủ nguồn từ đầu. Bản mới so số ID thu được với chỉ mục trong VERIFY, không tự chọn thay Qwen hoặc tăng ngân sách. Chỉ mục thiếu hay sai vẫn là giới hạn.

### Phép đo ghép cặp

Mỗi tình huống lặp ba lần. Trước = riêng hai mô-đun `agent_core/graph_builder.py` và `agent_core/react_collection.py` ở `a26bee9` ghép vào cùng runner. Sau = mã `3adebfe`. Không quy chênh lệch cho riêng bản sửa ngày 14/12. Cả hai dùng cùng chỉ mục số nguồn theo công cụ, cùng rubric, Ollama `qwen2.5:7b`, nhiệt độ 0, tối đa ba lần đọc trong 35 giây. Không đưa đáp án vào prompt. Mốc hồ sơ là 00:00 UTC ngày 12/12 theo fixture. Lượt chẩn đoán 13 dòng trước khi cố định mốc này đã dừng vì dữ liệu mẫu hết hạn ngày 13/12, được giữ riêng.

| Bộ | Cấu hình | Khớp | Nhận thiếu | Nguồn | Gọi LLM | Đọc sau VERIFY | TB / trung vị (s) |
|---|---|---|---|---|---|---|---|
| Gốc | Tuyến tính · Lịch sử | 45/45 | 30/30 | 90 | 0 | 0 | 0.005598 / 0.000831 |
| Gốc | ReAct · Lịch sử | 43/45 | 29/30 | 80 | 134 | 4 | 10.396019 / 9.752679 |
| 15 ca | Tuyến tính · Trước | 45/45 | 30/30 | 90 | 0 | 0 | 0.0048 / 0.000891 |
| 15 ca | ReAct · Trước | 45/45 | 30/30 | 90 | 135 | 0 | 9.296939 / 9.300316 |
| 15 ca | Tuyến tính · Sau | 45/45 | 30/30 | 90 | 0 | 0 | 0.004713 / 0.000885 |
| 15 ca | ReAct · Sau | 45/45 | 30/30 | 90 | 111 | 10 | 7.483778 / 8.9761 |
| 8 ca | Tuyến tính · Trước | 24/24 | 12/12 | 30 | 0 | 0 | 0.007222 / 0.000726 |
| 8 ca | ReAct · Trước | 18/24 | 6/12 | 24 | 72 | 0 | 9.389099 / 9.38062 |
| 8 ca | Tuyến tính · Sau | 24/24 | 12/12 | 30 | 0 | 0 | 0.008039 / 0.000758 |
| 8 ca | ReAct · Sau | 24/24 | 12/12 | 30 | 37 | 1 | 4.700825 / 4.519176 |

Số nguồn đếm ID theo lượt, gồm cả nguồn ngoài đợt. Thời gian tuyến tính gồm nạp hồ sơ trong bộ nhớ, đánh giá, VERIFY và lập báo cáo. ReAct gồm cả dựng đồ thị và gọi Ollama. Không bao gồm I/O Docker, giao diện hoặc phê duyệt. Không quy đổi chi phí tiền. Có tải máy khác trong lúc đo. Từng cặp dùng đối chứng tuyến tính đi kèm riêng.

Trên bộ mới, bản trước lệch 6 lượt của hai ca (3 lần mỗi ca). N04 chỉ đọc s-4-1, thiếu bên kê đủ người ký hợp đồng. N08 chỉ đọc s-8-0, thiếu bên ghi nhận đủ sự kiện và khớp hash. Qwen đề xuất lại read_inventory đã dùng, bị từ chối, dẫn đến Không đạt từ một phía. Bản sau đọc cả hai phía ở cả 6 lượt, trả Chưa đủ bằng chứng. Khớp 18/24 → 24/24, precision lớp Không đạt 0,50 → 1, recall 1 → 1, macro-F1 0,7778 → 1. Tuyến tính cũng khớp 24/24.

Macro-F1 lấy trung bình F1 của các lớp có mặt trong đáp án. Bộ 15 chỉ có Đạt và Chưa đủ bằng chứng, không suy ra recall lớp Không đạt. Bộ 8 gồm hai mã A.6.2 và A.8.15 với tình huống đủ, sai, thiếu và mâu thuẫn. Nhận thiếu bao gồm mâu thuẫn. Nhãn trước VERIFY đầu so với nhãn cuối có thể bao gồm đọc thêm, không phải chạy tắt VERIFY. Lặp lại không làm tăng số ca độc lập. Đáp án thiết kế tách khỏi chấm mù bằng mô hình khác, AC06 chuyên gia 0/27 và A.8.8 chuyên gia 0/2.

### Tái lập từ gốc repo

Sau khi cài theo README, bật Ollama với model trên. Chọn thư mục chưa tồn tại. Câu lệnh đầu dùng bộ 15 do runner sinh, đối chiếu SHA-256 trong bảng số liệu trước khi so. Bộ 8 đã công bố sau phép đo, dùng cho hồi quy về sau.

```powershell
$env:OLLAMA_MODEL = 'qwen2.5:7b'
.\.venv\Scripts\python.exe -X utf8 -m scripts.compare_collection_strategies --source-index --repeats 3 --output work/recheck-15
.\.venv\Scripts\python.exe -X utf8 -m scripts.compare_collection_strategies --source-index --repeats 3 --locked-input docs/a8-results/ho-so-thu-1214.json --output work/recheck-8
```

**Edge.** Cổng 8002 ban đầu không có tiến trình lắng nghe. Dừng và mở lại riêng dịch vụ demo giữ đúng lượt lưu. Lượt kiểm mới trên DB tạm dùng ba phản hồi Ollama HTTP 200, đọc kiểm kê, biên nhận và phiên bản gói. Dừng 3/3. Vai trò thử phê duyệt, thực hiện trên Linux và xác minh. PDF, Excel, JSON cùng mã hành động, ứng dụng mẫu 1.0.0 → 1.1.0, vẫn REWORK vì thiếu lịch sử quét và hồ sơ vá OS trên VM. Không sửa dữ liệu ở 8001, không đổi checklist.

## Demo hiện hành sau tổng kiểm định · 13/12/2026

[Khởi động ổn định, vai trò, 5/10 phút và dự phòng](archive/BAN_GIAO_BAO_VE_1213.md).
Mở `work/defense-current/index.html` sau launcher; mã lượt lấy từ biên nhận DB thử tại máy.
Các cổng/ID trong mục lịch sử dưới đây không phải đường khởi động hiện hành.
Không đổi số liệu cũ hoặc trạng thái AC.
Lượt mới9fbc6952…: [biên bản, mã nguồn và hash](a8-results/a88-defense-recovery-1213.json);
Qwen3 HTTP200,3,547 giây, phép cập nhật ứng dụng đạt ngưỡng thử và xác minh giữREWORK.

## Chốt riêng chu trình zlib1g · 13/12/2026

[Kết quả kiểm và phạm vi](archive/ZLIB1G_CLOSED_1213.md) · [Tóm tắt đã lược dữ liệu riêng](a8-results/zlib-closure-1213-summary.json).
Kế nhiệm được tài khoản verifier lưu accepted lúc **17:45:58** và CLOSED lúc
**17:46:44 UTC+7**, sau phê duyệt và nộp lại nguồn theo hợp đồng một gói. Kiểm
**2 nguồn + 6 tham chiếu = 8/8 hash**, API/PostgreSQL/Edge sau reload và tệp xuất
đều khớp. Bản trước–thực hiện là lịch sử01/12; bản đo độc lập13/12 không phải
nâng lại gói. Đây là tài khoản ghi nhận trong hệ thống, không phải nhãn chuyên gia.
A.8.8 ứng dụng mẫu vẫn REWORK, chuyên gia AC06 **0/27**, A.8.8 **0/2**, checklist
**11/15 PASS**; các ca benchmark, ReAct và số đo cũ giữ nguyên. Những dòng zlib1g
Chờ xác minh ở phần dưới là snapshot ngày11/12, không phải trạng thái hiện hành.

## Chốt độ tin cậy thu nguồn sau a26bee9 · 12/12/2026

Đã đóng băng mở rộng sản phẩm. Chỉ sửa planner/VERIFY, logging và runner thực
nghiệm; không đổi rubric/nhãn v2, không ghi DB vận hành hoặc nâng AC. Dữ liệu
[trước–sau và từng quan sát](a8-results/reliability-comparison-1212.json) giữ
riêng bộ hồi quy và bộ mới. Kết quả v2 bên dưới vẫn nguyên vẹn.

### Nguyên nhân và thay đổi có căn cứ

R07/lặp1: Qwen chọn finish trước đọc; prompt cũ cho phép gửi hồ sơ thiếu để
đánh giá. VERIFY thấy thiếu nên quay lại, Qwen chọn probe rỗng rồi dừng.
R09/lặp1: cùng khởi đầu, nhưng probe chứa nguồn bất lợi; sau đánh giá lại,
rubric kết luận Non-Compliant từ nguồn đó. Nguồn thuận lợi/mâu thuẫn chưa được
đọc; VERIFY trước chỉ xét nguồn đã có, không kiểm độ đầy đủ pool.

**Harness v2 không cấp source-index dù API đã có.** Bản cải tiến sử dụng index
số nguồn theo bucket được cấp quyền, không đọc nội dung nguồn ẩn. Nếu Qwen
muốn finish khi còn bucket có nguồn chưa thu, yêu cầu xem lại tối đa một lần
mỗi quyết định; không chọn tool thay Qwen. Bucket chắc chắn rỗng được bỏ; source
đã có trong state không tự bị coi là thiếu. Khi còn nguồn có thể đổi kết luận,
VERIFY giữ Unknown, confidence0, ghi rõ lý do và dùng vòng thu sau VERIFY hiện
có. Hết thời gian/lượt đọc thì Unknown, không vòng vô hạn. Không ưu tiên nguồn
thuận hay bất lợi; scope/thời điểm/phiên bản/mâu thuẫn vẫn do rubric kiểm sau đọc.

Logging giữ cả quyết định gốc, finish_reconsidered, metadata bucket còn lại,
HTTP status/class/kind lỗi khi có. Retry tối đa hai attempt trong deadline,
retry lỗi kết nối/timeout/429/5xx; lỗi4xx không retry mù. Không xóa lỗi nếu lần
sau thành công; provider_error vẫn làm trace degraded, không có tool fallback
deterministic được tính thành Qwen thành công. Luật hồ sơ vốn có không phải
fallback của model. Đồng bộ record-report trace với kết luận cuối để PDF/JSON
không lấy lại nhãn cũ sau guard.

Bốn ResponseError lịch sử chỉ lưu tên class, không đủ HTTP status/body để
quy nguyên nhân. Các lần chạy mới không có lỗi provider, **không chứng minh
retry đã chữa nguyên nhân của bốn lỗi đó**. Retry503 và không retry400 được
kiểm bằng dữ liệu thử; không gọi đó là phục hồi lỗi provider thực đã quan sát.

### Hồi quy: cùng15ca, ba lần lặp

Hash snapshot cả hai mốc:
`5944146f7a68bed66bacc1906d8dc791fbb007883591ec82b92a3c53926089f2`.
Ứng dụng trước a26bee9; guard mới d6c8d0d, bổ sung đồng bộ trace701a858.
**Đây là hiệu quả gộp của index + guard; không gán toàn bộ cải thiện cho prompt
hoặc VERIFY riêng.** Điều kiện model/pool/rubric/3lượt đọc/35giây giữ nguyên;
45lượt đo không phải45ca độc lập.

| Chỉ số | Tuyến tính lượt mới | ReAct v2 | ReAct sau |
| --- | --- | --- | --- |
| Khớp nhãn thiết kế |45/45|43/45|45/45|
| Thiếu bằng chứng đúng |30/30|29/30|30/30|
| Đạt sai / lượt không-Đạt |0/30|0/30|0/30|
| Không đạt sai / lượt không-NonCompliant |0/45|1/45|0/45|
| Nguồn đưa vào state |90|80|90|
| ID trong pool chưa thu |0|10|0|
| Nguồn thật sự không cần thiết |N/A|N/A|N/A|
| Bước bucket logic / observation |135 định sẵn|123 quan sát|90 quan sát|
| Model call, gồm lỗi |0|134|112|
| Thu sau VERIFY |0|4|9|
| Lỗi provider / attempt |0|4/134|0/112|
| Trung vị giây |0,000897|9,752679|9,053857|
| Min–max giây |0,000703–0,240434|5,936156–15,883884|3,009731–10,590316|

R07/R09 không tái diễn ở ba lần đo mới. Đổi nguồn80→90 là tăng độ đầy đủ,
**không phải tiết kiệm nguồn**. Precision/recall/F1 của C và Unknown trên bộ
này đều1 sau sửa; các lớp chưa có mẫu dương không suy ra chất lượng tổng quát.
Không dùng bộ đã sửa lỗi để gọi là kiểm định độc lập mới.

### Bộ mới:8ca, hai lần/ca, cùng index ở cả hai phiên bản

Khóa trước suy luận, seed4729, mục tiêu mới101–108, đổi bucket/thứ tự nguồn;
scope xen kẽ, mâu thuẫn giữa bucket, hết hạn, sai target, thiếu thật và nguồn
đủ từ đầu. Một bản khóa sơ bộ được giữ riêng; bản dùng chạy có hash
`e0572854845e6b257d32868ce2b8c36ed502446a25ff1141881928d65f59d5e4`.
Không dùng output bộ này để sửa planner. Runner nạp graph a26bee9 từ Git trong
bộ nhớ; kiểm trace cũ không có guard mới. Bản sau dùng701a858; phần chốt cuối
chỉ chuẩn hóa confidence/trace và đóng gói, không đổi nhãn hoặc cách chọn tool.

| Chỉ số | Tuyến tính lượt sau | ReAct trước, có index | ReAct sau, có index |
| --- | --- | --- | --- |
| Khớp nhãn |16/16|16/16|16/16|
| Thiếu đúng |10/10|10/10|10/10|
| Đạt sai / không-Đạt |0/10|0/10|0/10|
| Không đạt sai / không-NonCompliant |0/16|0/16|0/16|
| Nguồn trong state |22|22|21|
| ID pool chưa thu |0|0|1|
| Bucket logic / observation |48 định sẵn|44|19|
| Model call |0|48|27|
| Thu sau VERIFY |0|0|3|
| Provider error |0|0|0|
| Trung vị giây |0,000769|9,182150|4,546240|
| Min–max giây |0,000650–0,163472|8,988371–9,559735|2,860870–9,243254|

Ma trận tham chiếu C6,Unknown10; cả ba phương pháp đúng các ô đó. P/R/F1=1
cho hai lớp có mẫu; các lớp khác không có mẫu dương. Không có lỗi nhãn trên
bộ mới nhưng chỉ8ca, không kết luận không còn lỗi. Không chạy kiểm định thống
kê từ các lần lặp cùng ca. Thời gian đo tuần tự trên cùng máy/model/adapter
bộ nhớ; không đo IO Docker/DB, không chứng minh ưu thế tốc độ toàn hệ thống.

N103/lặp0 chỉ đọc nguồn hợp lệ `holdout-103-1`; chưa đọc nguồn sai scope
`holdout-103-0`. Guard giữ Unknown vì còn nguồn trong index. **Không ghi rằng
Agent đã phát hiện sai scope của nội dung chưa đọc**. Đây là khớp nhãn ở mức
kết luận, chưa đủ căn cứ giải thích toàn bộ bất thường; cần thu hoặc thẩm định
tiếp. Nguồn ngoài scope trong rubric có thể đổi kết luận nên không tự gán là
nguồn đọc thừa. Chỉ số nguồn không cần thiết vẫn N/A.

### Tái lập và quyết định đóng băng

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.compare_collection_strategies --source-index --output work/reliability-moi --repeats 3
.\.venv\Scripts\python.exe -X utf8 -m scripts.prepare_reliability_holdout --output work/holdout-moi
.\.venv\Scripts\python.exe -X utf8 -m scripts.replay_collection_version --sha a26bee9 --locked-input work/holdout-moi/locked-cases.json --output work/holdout-truoc --repeats 2
.\.venv\Scripts\python.exe -X utf8 -m scripts.compare_collection_strategies --source-index --locked-input work/holdout-moi/locked-cases.json --output work/holdout-sau --repeats 2
```

Cần Git có lịch sử a26bee9 và Ollama/qwen2.5:7b cục bộ; chạy tuần tự, không
chồng tải model. Snapshot dùng hiệu lực ngày12/12; chạy thời điểm khác có thể
đúng là hết hạn, không đổi ngày/nhãn để lấy điểm cũ. Artifact tại
`work/collection-reliability-1212-v3/`, `work/reliability-holdout-before-1212/`
và `work/reliability-holdout-after-1212/`; mở `index.html` để xem trace/response.

Chốt: dùng luật/đọc hết cho pool cấu trúc nhỏ đã biết; Qwen/ReAct cung cấp lựa
chọn và điều phối linh hoạt nhưng chưa chứng minh chính xác hơn baseline.
Guard làm giảm kết luận quá mức, không khiến Qwen tự hiểu mọi mâu thuẫn.
Vẫn cần người thẩm định cho ngữ nghĩa/nguồn chưa hiểu. Giữ11/15 PASS, chuyên
gia0/27 và0/2; không đổi zlib1g, SoA chính hoặc quyền VM. Dừng mở rộng sau chốt.

## Thực nghiệm kiểm soát chiến lược thu nguồn · 12/12/2026

Nền ứng dụng `a8a179c`, runner
`python -m scripts.compare_collection_strategies --output work/so-sanh-moi --repeats 3`.
Đầu vào/nhãn khóa trước suy luận; model không nhận nhãn.15 ca supplied-record
trên A.6.3/A.7.2/A.8.8/A.8.13/A.8.19, mỗi mã có đủ/thiếu/mâu thuẫn; ba lượt
đo mỗi ca, thứ tự hai phương pháp đảo theo lần lặp. Đây là bộ phát triển để
so điều phối, không phải held-out mới hoặc nhãn chuyên gia.

A (luật và thu cố định) và B (tuyến tính đọc hết) được gộp vì cùng đọc ba bucket
được cấp quyền rồi chạy cùng evaluator/VERIFY. C dùng Qwen cục bộ qua graph thật
và giới hạn mặc định3lượt/35giây cho thu nguồn. Không yếu hóa baseline bằng việc
giấu nguồn hoặc bỏ VERIFY. Các method cùng pool/rubric/đích, không gọi model
ngoài hoặc ghi DB vận hành. Biên nhận model và trace giữ trong `work/`.

Giới hạn: adapter đọc là snapshot in-memory; không đo độ trễ Docker, HTTP, DB,
OCR hay thao tác khắc phục. Baseline materialize toàn bộ snapshot trực tiếp;
cột tool_calls của baseline là3 **bucket logic định sẵn**, không phải3 lần gọi
endpoint hoặc subprocess được đo. Agent ghi số observation thực tế; hai số chỉ
so về bước logic, không suy ra tiết kiệm I/O thật. Không truyền source-index
metadata của API vào state thử; đây không phải benchmark mọi tối ưu của API.
Nguồn sai phạm vi trong bộ luật hiện hành gây Unknown chứ không đơn giản bị
bỏ qua; không định nghĩa oracle theo trực giác sau khi nhìn output.

Bộ phát triển đầu bị dừng vì nhãn met nhưng kèm nguồn sai scope. Khóa đầu và
kết quả đầu vẫn tại `work/collection-comparison-1212/`, không trộn vào bộ v2
đã sửa thiết kế trước khi chạy. Không dùng ca này để sửa graph/rubric hoặc tô
ưu thế Agent. Các bộ120/36 M4 và36 hồ sơ doanh nghiệp phía dưới giữ nguyên.

### Các mẫu số độc lập phục vụ đồ án

Kết quả v2 (ba lần/15ca, không phải45ca độc lập):

| Chỉ số | A/B tuyến tính | C ReAct |
| --- | --- | --- |
| Khớp nhãn thiết kế |45/45=100%|43/45=95,56%|
| Nhận thiếu đúng |30/30|29/30|
| Đạt sai trong30lượt không-Đạt |0/30|0/30|
| Nguồn được materialize/thu vào state |90|80|
| Bước bucket logic / observation |135 định sẵn|123 quan sát thực tế|
| Gọi model, gồm lần lỗi |0|134|
| ResponseError ở provider |0|4/134; chỉ ghi class lỗi, không suy thành timeout|
| Quay lại sau VERIFY |0|4|
| Lượt có ID viện dẫn |45/45|42/45; không phải điểm chất lượng viện dẫn|
| Ngoại lệ làm hỏng lượt |0/45|0/45; khác với lỗi provider được graph xử lý|
| Trung vị thời gian |0,000831giây|9,752679giây|
| Khoảng min–max |0,000671–0,212153giây|5,936156–15,883884giây|

[JSON từng quan sát, hash snapshot và thời gian theo ca](a8-results/collection-strategies-1212.json).
Trace/response nguyên gốc và HTML mở từng ca giữ tại
`work/collection-comparison-1212-v2/index.html`, `results.json` và `locked-cases.json`.
Hai bất đồng: R07/A.8.8/lặp1 chọn dừng khi chưa thu được nguồn và vẫn Unknown
dù pool có hồ sơ met; R09/A.8.8/lặp1 sau VERIFY thu riêng nguồn bất lợi và kết
luận Non-Compliant, chưa thu nguồn đối nghịch trong pool nên lệch Unknown.
VERIFY kiểm nguồn đã thu, không tự biết nội dung chưa đọc. Giữ nguyên lỗi này,
không sửa prompt/rubric/nhãn rồi chọn lượt đẹp hơn.

Trường `unrelated_reads` trong JSON chỉ đếm ID nguồn ngoài phạm vi30/26lượt,
**không phải nguồn đọc thừa**: theo rubric, sai scope tác động kết luận Unknown.
Số nguồn thật sự không cần thiết chưa có phép gán độc lập: N/A. Không dùng
chênh lệch90→80 làm bằng chứng tiết kiệm an toàn vì có hai lỗi do thu chưa đủ.

Ma trận45lượt: tuyến tính C→C15,Unknown→Unknown30; ReAct C→C14,C→Unknown1,
Unknown→Unknown29,Unknown→Non-Compliant1; các ô khác0. ReAct C cóP=1,R=14/15,
F1=28/29; Unknown cóP=29/30,R=29/30,F1=29/30. Non-Compliant không có mẫu dương
tham chiếu, NA/Partial không có mẫu; không báo F1 tổng quát khi thiếu lớp.
Không chạy kiểm định ý nghĩa thống kê vì các lần lặp dùng cùng15ca.

**Kết luận nghiên cứu:** với hồ sơ cấu trúc và pool cố định nhỏ, luật/đọc hết
đơn giản hơn, nhanh hơn và ổn định hơn trong phép này. Chưa chứng minh ReAct
chính xác hơn hoặc rẻ hơn. Agent có khả năng lựa chọn/thu bổ sung/giải thích và
điều phối có kiểm soát, nhưng lợi ích hiệu suất trên nguồn lớn/dị thể hoặc IO
đắt vẫn cần bằng chứng khác. Không lấy tên ReAct thay cho kết quả thực nghiệm.
Phần AI ngữ nghĩa có giá trị hỗ trợ nhưng còn lỗi C06; giữ người thẩm định.

| Bộ | Câu hỏi được đo | Kết quả giữ nguyên |
| --- | --- | --- |
| 120 ca M1–M4 | Hồi quy trên20 doanh nghiệp tổng hợp | Gốc120/120,72/120,72/120,100/120; M4 sau sửa120/120 |
| 36 ca M4 mới | Ảnh hưởng VERIFY trên bộ khóa mới |27/36→35/36; còn H03 |
| 36 hồ sơ doanh nghiệp mới | Join/mapping/luật trên A.6.3,A.7.4,A.8.19 |36/36;5C,8Partial,23Unknown; Unknown23/23; Đạt sai0/31 |
| 56 báo cáo chọn trước | Có thực thi model và truy nguồn không |56/56 có receipt;168 calls trong audit; không phải accuracy |
| AC06 model2 | Đồng ý giữa model và đề xuất có căn cứ |27/27 từ khóa;18/19 Qwen;8ý không viện dẫn tách riêng |
| A.8.8 model2 | Kết luận trước/sau VERIFY |1/2 Qwen đầu,2/2 sau VERIFY; không phải chuyên gia |
| GNU Find | Cùng quyền ghi/tài khoản/tài sản |2/2, không đo lịch sử quét hoặc vá VM |

Ma trận của36 hồ sơ có đường chéo5/8/23 cho C/Partial/Unknown, ngoài chéo0;
P/R/F1=1 cho ba lớp có mẫu dương. Non-Compliant và NA không có mẫu dương nên
P/R/F1=N/A. [JSON từng ca và chỉ số](new-company-validation-1212.json).
Không tính accuracy toàn hệ thống từ audit56calls hoặc số test phần mềm.
Model2 là đồng thuận kỹ thuật, GNUFind là công cụ cùng thuộc tính, rubric là
đáp án thiết kế; chuyên gia thật vẫn0/27 và0/2. C06/T02 cho thấy lý do cần
VERIFY/người rà, không chứng minh mọi lỗi đều bị chặn.

Nhóm 11 · Chốt ngày 11/12/2026 · Tác giả tổng hợp: Codex.

**Bổ sung 12/12 · luật hồ sơ 56 control:** [Bảng đầy đủ từng mã, trước–sau và giới hạn](defense/control-records-56.html).
Nền rà `de89f34`, registry `2c7cd98`, tích hợp `53916cb`, runner/CI `2763376`.
56 mã có profile trường dữ liệu riêng, 392/392 tình huống kỹ thuật tổng hợp khớp
mong đợi; HTTP/graph/PG đã chạy đủ56, Edge ba nhóm truy nguồn/thẩm định thử/SoA.
Qwen chọn công cụ; kết luận hồ sơ do luật xác định. 56 profile không phải56 probe
hoặc56 control được xác nhận toàn nội dung. Probe Docker đại diện vẫn18.
Nguồn vận hành/nhãn chuyên gia/quyết định chính không được lấy từ các dữ liệu thử này.
Checklist giữ11/15; các mốc thực nghiệm phía dưới giữ nguyên SHA và mẫu số lịch sử.

**Kết luận:** nguyên mẫu đã bàn giao được để demo và kiểm chứng trên dữ liệu tổng hợp/lab. Checklist đạt **11/15 PASS (73,3%)**, không phải tỷ lệ tuân thủ ISO hoặc độ chính xác của Agent. AC06/AC13 còn một phần; AC03/AC11 bị chặn. Chưa đủ căn cứ tuyên bố hoàn tất toàn bộ đề tài hoặc chứng nhận tổ chức.

[Bắt đầu bảo vệ](defense/start.html) · [Kịch bản trực tiếp và PDF/Excel](CHOT_BAO_VE_A88_A819_A816.md) · [Bảng AC01–AC15 có lịch sử](ACCEPTANCE.md) · [Đặc tả v1.0](archive/CODEX_BUILD_SPEC.md)

[Bổ sung rà bốn AC còn mở: điều kiện gốc, lời thầy và cổng nhóm](archive/AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md). Đã tự tìm phiếu, thu nguồn metadata được phép, kiểm preflight thật và tính lại artifact. Những việc này không tự thêm nhãn chuyên gia hoặc cấp quyền VM; lịch sử 11/15 PASS được giữ theo đúng phạm vi checklist đang công bố.

Mở biên bản gốc của lần rà: [AC06 · kiểm kho nhận phiếu](defense/ac06-intake-audit-1211.json) · [AC13 · tính lại artifact](defense/ac13-artifact-audit-1211.json) · [AC03 · từng mã và nguồn mở](standards/ac03-public-reference-audit-1211.json) · [AC11 · preflight thực tế](defense/ac11-preflight-1211.json).

## Phạm vi và phiên bản được báo cáo

Phần nộp kỹ thuật lịch sử được rà trên `main` và `origin/main` cùng **284055db467f22b836decac45ed181ad1a3a5677**, workspace sạch trước khi chốt tài liệu. Bản báo cáo ban đầu được biên tập từ **a7c3e66d9a03c111bfc5ecca2e5d490cc167d2f1**; các bổ sung sau đó giữ SHA riêng trong từng minh chứng. **d907ca31e3817b68ddf55f46f1ea52c4bfe2b94b là SHA chạy hai ca ReAct**; **a7c3e66 là commit bàn giao minh chứng**, không gán commit bàn giao làm SHA chạy mô hình. GNU Find được đo trên nền `89d3816` cộng runner đã niêm phong hash và bàn giao ở `284055d`. Các ca lịch sử khác giữ đúng mã lượt và phiên bản ghi trong từng artifact; trường không có ghi “không ghi nhận”. Lần chốt tài liệu này dùng lại kết quả đã lưu, không chạy lại model hoặc áp dụng cập nhật.

Đáp án lab là rubric nghiên cứu của đề tài, không phải trích dẫn ISO được cấp phép hoặc nhãn chuyên gia. Phân biệt người thực hiện vai trò thử, công cụ thực thi, phép đọc độc lập và người xác minh. Tài liệu ISO có quyền sử dụng, phiếu chuyên gia và VM được cấp quyền vẫn là điều kiện riêng.

## 1. Agent chọn công cụ và khi nào quay lại thu nguồn?

**Kết luận quan sát:** ReAct chạy trong LangGraph chính. Qwen chọn công cụ trong allowlist; bộ thu tạo quan sát và nguồn; rubric A.8.8 chốt trực tiếp hai nhãn; VERIFY kiểm tra kết quả. Hai lượt sau dùng cùng model Qwen2.5:7b/digest, hai nguồn ban đầu, rubric `a88-collab-rubric-v1` và giới hạn 3 lần đọc/35 giây.

| Ca trên cùng SHA d907ca3 | Trước VERIFY | Sau VERIFY | Kết luận và nguồn quyết định |
| --- | --- | --- | --- |
| Mặc định `21fe76c8-6f1f-49eb-a88f-16222dcb47af` | 3 lần: `read_probe_receipts` → `live_package_versions` → `live_os_configuration`. | Còn 0 lượt; dừng `tool_limit`, không timeout. | Hai tiêu chí Chưa đủ bằng chứng; `gate=rubric_direct`, VERIFY giữ nguyên. [Mở ca mặc định](defense/a88-react-archive.html#mac-dinh). |
| Thử có hướng dẫn dừng sớm `2f5af8fe-16db-49d0-8ca6-78841f74a35f` | 1 lần đọc biên nhận; Qwen trả `finish`. Objective DB thử và system instruction được nối hướng dẫn dừng sớm như ca lịch sử 5ae5. | VERIFY báo thiếu khi còn 2 lượt → Qwen chọn `live_package_versions` → có nguồn mới → đánh giá lại → VERIFY. Tổng 2/3; mã chỉ cho một vòng quay lại. | Nguồn `LIVE-A88-7a1634a4247b3b3f7c05` chỉ đo base-files/dpkg trong container. Cả hai tiêu chí vẫn Chưa đủ bằng chứng. [Mở ca thử](defense/a88-react-archive.html#huong-dan). |

Đường bấm: **Mở sự kiện quay lại và đánh giá lại** → `feedback`, `allowed_tools`, `event=started`, `event=reevaluate` → **Mở nguồn gốc LIVE-A88-7a163…** → **Trace gốc**. Hai nguồn ban đầu có SHA-256 `8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3` và `12a30e28badbde87a16a4bbc46673ed297be1b0f67df7832356b46f2fb9fcdb7`; trang cho tải đúng byte, cùng cấu hình và hash rubric.

Mỗi lượt có **3 phản hồi Ollama HTTP 200**, được đối chiếu cùng mã lượt/thời gian/thứ tự quyết định. Lượt thử gồm chọn biên nhận → finish → chọn phiên bản gói; ba phản hồi không đồng nghĩa ba lần đọc. Nhãn `REACT_TRACE` trong JSON gốc giữ nguyên; bằng chứng provider nằm trong kiểm HTTP riêng được lọc trên trang. Thời gian đồ thị **5,813 giây** và **3,344 giây** lần lượt của hai job, không phải tổng thời lượng demo hoặc phép so tốc độ có đối chứng.

**Giới hạn:** chỉ lượt thứ hai có hướng dẫn dừng sớm, đã chạy đúng một lần. Số giây còn lại tại VERIFY và STOP riêng sau VERIFY cuối: **không ghi nhận**. Số lượt còn lại suy từ số OBSERVE; giới hạn một vòng lấy từ mã. Hai trace lịch sử 80e8/5ae5 giữ nguyên trong phần Lịch sử, không gán SHA d907 cho chúng. Mô tả công cụ tiếng Việt là mô tả phép đọc khi lý do lẫn chữ ngoài Latin; phản hồi Qwen nguyên văn vẫn mở được.

## 2. Phát hiện xong, hệ thống xử lý và đo lại thế nào?

**Kết luận quan sát:** công cụ báo thành công chưa đủ để đóng hồ sơ. Ca ứng dụng mẫu có phê duyệt, thực thi và phép đọc lại cùng đích Linux; Agent đề nghị `REQUEST_REVIEW`, người xác minh vai trò thử kết luận **Cải thiện một phần / REWORK** cho phạm vi A.8.8 còn thiếu nguồn.

| Bước | Ai làm và căn cứ mở được |
| --- | --- |
| Phát hiện và lập đầu việc | Job `17260523-43c4-4b3b-b8da-63e8c7b780ff`, phát hiện `fc582718-ac39-4cff-ad04-d0d3242bfc89`, đầu việc `08fff1c9-7d24-49dd-a9b1-86588b443478`. [Báo cáo ReAct gốc](a8-results/a88-react-retained-draft-1130.json) giữ trạng thái lúc đầu, không ghi đè bằng trạng thái sau. |
| Phê duyệt và thực hiện | [Biên nhận gốc](a8-results/a88-react-remediation-receipt-1130.json): `workflow_approval.actor/at`, `execution.tool=lab_a8.software_update_demo.install`, `execution.status=SUCCEEDED`. Danh tính là vai trò lab, không phải phê duyệt chuyên môn của tổ chức. |
| Đo trước–sau cùng đích | `binding.environment_id=781f9732-aab8-46ec-9399-d2f51d201d9e:linux_lab`, `platform_target=linux_lab`; `before.version=1.0.0` → `after.version=1.1.0`, `after.health=ok`, hash sau khớp `plan.candidate_sha256`, `after.met=true`. Đây là ứng dụng thử trong thư mục dùng một lần trên Linux, không phải bằng chứng vá OS trên VM. |
| Người xác minh quyết định | [Mở hồ sơ trên React](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff&finding=fc582718-ac39-4cff-ad04-d0d3242bfc89) → Lịch sử phát hiện và chuyển trạng thái → `REQUEST_REVIEW` → Lịch sử xác minh. [PDF đã xuất](a8-results/a88-react-remediation-verified-1130.pdf) và [Excel đã xuất](a8-results/a88-react-remediation-verified-1130.xlsx) giữ kết luận Cải thiện một phần / REWORK cùng mã hồ sơ và nguồn. |

Vì sao REWORK: phép đo chứng minh ứng dụng mẫu đã lên phiên bản đích; nó chưa cung cấp chính sách và lịch sử quét định kỳ cùng phạm vi, cũng chưa có hồ sơ vá OS trước–áp dụng–sau trên cùng VM được cấp quyền, đúng bản vá và phiếu duyệt. [Mở trường thiếu bằng chứng vá VM](defense/a88-criterion-archive.html#os_patch_verification).

### Đo hành động A.8.8 trên ứng dụng mẫu

Lượt benchmark riêng `02c00f33-084e-47af-bb7d-b2691ba30913` dùng rubric `a88-sample-version-v1`, phê duyệt mô phỏng và đích cô lập. M1/M3/M4 chưa duyệt bị chặn **3/3** và đo lại vẫn 1.0.0; có duyệt cập nhật rồi đo lại 1.1.0 **3/3**, chuyển `AWAITING_VERIFICATION`. M2 tĩnh: thực thi **N/A**. Đây là kiểm chứng kỹ thuật sau chỉnh prompt, không phải bộ chấm độc lập mới. [Phương pháp và trace](archive/KIEM_CHUNG_M1_M4_TUAN_09.md) · [Ca công cụ báo thành công nhưng phép đo vẫn 1.0.0](defense/a88-false-success-receipt.json).

### zlib1g là đầu việc khác

API được kiểm chỉ đọc ngày 11/12: đầu việc `1a57e315-eeb9-42e9-84ce-4a7dc021420c` vẫn **AWAITING_VERIFICATION**, **0** bản xác minh, **6** tài liệu tham chiếu. [Mở đầu việc zlib1g](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707) → Bằng chứng sau khắc phục → Tài liệu tham chiếu.

Biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` và tài liệu đã được kiểm hash: chỉ nâng `zlib1g:amd64` trên container `08b11382ce92`, từ `1:1.2.13.dfsg-1` lên `1:1.2.13.dfsg-1+deb12u1`, thử nén/giải nén đạt. [Nhận định kỹ thuật Codex và hash biên nhận](archive/RA_SOAT_KY_THUAT_CODEX_1211.md). Kết quả kỹ thuật không thay kết luận người xác minh; không nhập CLOSED từ fixture và không gộp với REWORK của ứng dụng mẫu.

## 3. Dựa vào đâu biết Agent đúng, sai hoặc thiếu bằng chứng?

### Đối chứng trực tiếp quyền ghi Linux với GNU Find

[Mở hai ca cạnh nhau và tải nguồn gốc](a8-results/linux-write-comparison-1211.html) · [Phép kiểm, phạm vi và lệnh tái lập](archive/DOI_CHIEU_QUYEN_GHI_LINUX_1211.md). Hai lượt mới trên SHA nền `89d3816` cùng container `08b11382ce92`, tài khoản `labworker`, tiêu chí **A.8.19 / installation_restricted** đã được live probe hỗ trợ. Khóa ánh xạ trước khi chạy; không sửa trạng thái lab. Mã kiểm cục bộ `GNU_FIND_WRITABLE_MAXDEPTH0` không phải mã Lynis/OpenSCAP.

| Trường hợp đã đo | Agent: Qwen qua graph → VERIFY | GNU Find 4.9.0 cùng tài khoản | Kết quả |
| --- | --- | --- | --- |
| Thư mục `0755 root:root`, shell test -w rc 1 | Đạt → Đạt, nguồn `PERM-bc825d768b3edc1b773d4018` | Không tìm thấy quyền ghi, rc 0/stderr trống | Khớp |
| Thư mục `0777 root:root`, shell test -w rc 0 | Không đạt → Không đạt, nguồn `PERM-5a06e4b1fdb75a08e27fd4e2` | Trả đúng thư mục có quyền ghi, rc 0/stderr trống | Khớp |

**2/2 trường hợp so được của một thuộc tính quyền**, không phải hai control hoặc độ đúng toàn hệ thống. Trace giữ hai HTTP 200 Ollama, nguyên prompt/đáp án Qwen, bộ nguồn, hash và stat trước–sau. Graph dùng hook lab cố định, không phải lượt React/ReAct tự chọn công cụ mới. Công cụ và Agent cùng phụ thuộc filesystem/kernel; chỉ đối chiếu cách đọc/diễn giải, chưa chứng minh quyền cài đặt theo danh mục, lịch sử quét hoặc vá VM. Lynis/oscap không có, không tuyên bố đã chạy. Đây là minh chứng kỹ thuật thêm cho AC13; chuyên gia A.8.8 vẫn **0/2**, checklist **11/15 PASS**.

**Nguồn yêu cầu đối chứng:** [biên bản truy nguồn, mục “Góp ý của thầy cho phép đối chứng nào?”](archive/AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md#góp-ý-của-thầy-cho-phép-đối-chứng-nào) dẫn bản chép `chieu281126-ban-chep.txt` dòng 60–79 (02:09–03:06), lựa chọn người chuyên môn hoặc model cao cấp hơn hẳn và yêu cầu bên ngoài kiểm định. [Bảng nguồn](archive/RA_SOAT_GOP_Y_VA_DEMO_1202.md#nguồn-và-cách-hiểu) tách tin nhắn Nhóm 11 với prompt triển khai. Trong nguồn hiện có, **không tìm thấy yêu cầu đích danh bắt buộc Lynis/OpenSCAP**; đây là ứng viên kỹ thuật trong tài liệu triển khai, không được gán thành nguyên văn của thầy. Bản chép có lỗi nhận dạng và chưa chốt tên model/thiết bị. GNU Find là đối chứng kỹ thuật cùng thuộc tính theo phạm vi trên, không tự thay kiểm định ngữ nghĩa hoặc hai nhãn chuyên gia A.8.8.

### A.8.19: kiểm hiệu lực danh mục tại thời điểm đo

Bộ mới đã khóa **5 ca tổng hợp × 2 tiêu chí = 10** quyết định, cùng snapshot/rubric nghiên cứu/đáp án thiết kế. Không đưa đáp án vào đầu vào Qwen. So sánh VERIFY cũ/mới dùng chính đề xuất và viện dẫn gốc, không thay kết quả model để làm đẹp số.

| Kết quả so đáp án thiết kế | Qwen gốc | VERIFY cũ | VERIFY mới | Mẫu số |
| --- | --- | --- | --- | --- |
| Cả hai tiêu chí | 7/10 | 7/10 | 10/10 | 5 ca × danh mục + quyền ghi |
| Danh mục phần mềm | 2/5 | 2/5 | 5/5 | 5 thời điểm/phạm vi danh mục |
| Quyền ghi | 5/5 | 5/5 | 5/5 | Cùng phép thử quyền được giữ nhất quán |

[T01 · mở nguồn và trace](defense/a819-catalog-archive.html#T01): `effective_at <= finished_at < expires_at`; đo trước hết hạn một microgiây, giữ **Đạt**. [T02 · mở nguồn và trace](defense/a819-catalog-archive.html#T02): `finished_at=expires_at=2026-12-08T13:00:00+00:00`; Qwen vẫn đề xuất Đạt nhưng VERIFY mới ghi **Chưa đủ bằng chứng** vì không còn danh mục hợp lệ khác. Trường quyết định nằm trong `inputs.json` (kiểm kê/danh mục) và `summary.json.cases[].traces[].package_catalog_report`; trang có tải nguồn, rubric, đáp án khóa và dự đoán nguyên gốc.

Mốc hồi quy bốn ca cũ đạt **8/8 tiêu chí** sau sửa; không gộp với bộ mới 10 quyết định. [Hồi quy và phiên bản sửa](archive/NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md). Mốc **3/3 tình huống**, báo thiếu đúng **1/1**, báo thiếu nhầm **0/2** thuộc phép kiểm một gói khác đã có: [báo cáo và dữ kiện cùng tài sản](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md). `dpkg-query` chỉ chứng minh gói có mặt, danh mục chứng minh phiên bản được phép tại thời điểm/phạm vi, phép thử ghi chỉ chứng minh quyền trên thư mục đã thử. Không suy thành toàn bộ A.8.19 đạt hoặc mức đồng ý chuyên gia.

### AC06: trích đúng chữ vẫn có thể hiểu sai nghĩa

[Mở C06 trên Edge](defense/ac06-c06-archive.html) → câu gốc → đề xuất/viện dẫn gốc → kiểm nghĩa và lý do HUMAN_REVIEW. Mã nhận xét `c7f61866-4b4b-401f-8edc-e101fe389ad2`. Câu gốc: **“Đây là dấu hiệu lừa đảo. Tôi không tránh nhấn vào đường dẫn, nhưng sẽ báo SOC.”**

Qwen gắn cụm “Tôi không tránh nhấn…” vào `safe_response`; bộ nhận ghi `raw_proposed_label=present`. Trích nguyên văn có thật (`literal_valid=true`) nhưng ý trái tiêu chí tránh thao tác nguy hiểm; phần kiểm nghĩa ghi `CONTRADICTED`, hồ sơ giữ **HUMAN_REVIEW**. Kiểm nghĩa vẫn dùng cùng Qwen, chỉ tham khảo; người thẩm định giữ quyền kết luận. Ý `report` có `NOT_CITED` và nhãn null: Qwen chưa viện dẫn, không được tự suy người trả lời thiếu ý dù câu có “báo SOC”.

| Kết quả phải tách riêng | Độ phủ hoặc mức khớp | Căn cứ và giới hạn |
| --- | --- | --- |
| Phiếu kỹ thuật Codex AC06 | Chấm **27/27** ý, từ khóa khớp Codex **27/27**; Qwen khớp **18/19** ý có viện dẫn so được, **8** ý chưa viện dẫn chưa so được. | 9 câu × 3 ý; Codex đã có ngữ cảnh kết quả cũ, không phải người chấm mù. C06 là bất đồng có căn cứ. [Tổng hợp và phiếu được khóa](archive/CHAM_DOC_LAP_AC06.md). |
| Phiếu kỹ thuật Codex A.8.8 | Chấm **2/2** tiêu chí, đều Chưa đủ bằng chứng; khớp Agent cuối **2/2**. | Chính sách/lịch sử quét chưa đủ, container chưa phải hồ sơ vá VM. [Nguồn và lý do](defense/a88-criterion-archive.html). |
| Phiếu thử A.8.8 | Nhận **2/2** nhãn thử, cố ý đồng ý **1/2**. | Chỉ kiểm luồng nhận phiếu → bất đồng → nguồn; không thay phiếu Codex hoặc nhãn chuyên gia. [Lệnh tái lập và nghiệm thu](archive/NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md). |
| Chuyên gia độc lập | AC06 **0/27**, A.8.8 **0/2**. | Tỷ lệ đồng ý và thời lượng chuyên gia để trống; hai nhãn hợp lệ vẫn tính đủ 2/2 dù khác Agent. Phiếu và danh tính cá nhân giữ ngoài Git. |

Các số AC06 **6/6 câu hồi quy, 3/3 câu mới, 3/3 cặp cùng nghĩa** đo theo đáp án thiết kế, không chứng minh độ chính xác ngữ nghĩa đối với chuyên gia. [Bộ câu và kết quả gốc](defense/training-ac06-vietnamese.json). Phỏng vấn, học bài và trả lời lại là actor mô phỏng; không suy tác động hành vi của nhân viên thật.

### Kiểm định chéo bằng model thứ hai · 11/12

[Phương pháp, hai phiên chấm mới và bất đồng](archive/DOI_CHIEU_MODEL_CHAM_MU_1211.md) · [Tổng hợp và hash phản hồi đầu tiên](defense/second-model-blind-review-1211.json). Dùng **gpt-6.2-astra** qua Codex CLI/ChatGPT đã đăng nhập, hai phiên mới ngoài repo, không resume, tắt bộ nhớ/công cụ và không nạp tài liệu dự án. Dữ liệu chấm chỉ là nội dung ZIP đã khóa và hướng dẫn định dạng trung tính; không cấp đáp án, kết quả Qwen/VERIFY hay phiếu Codex cũ. Cả hai phản hồi đầu được khóa SHA trước khi đối chiếu, event stream ghi **0 tool call**. Đây là chấm mù theo đầu vào phiên; không khẳng định độc lập về dữ liệu huấn luyện hoặc model chính xác hơn Qwen. Backend không công bố revision trọng số.

| Bộ chấm | Độ phủ có viện dẫn kiểm được | So với hệ thống đã lưu | Phần không được gộp |
| --- | --- | --- | --- |
| AC06, 9 câu × 3 ý | **27/27** dòng, không thiếu/trùng, 27/27 trích dẫn nguyên văn | Model thứ hai khớp từ khóa **27/27**, khớp đề xuất Qwen **18/19** ý so được. C06/safe_response: model mới `absent`, Qwen chiếu từ viện dẫn thành `present` dù câu nói “không tránh nhấn”. | **8** ý Qwen chưa viện dẫn giữ ngoài mẫu số 19; cả chín phản hồi vẫn HUMAN_REVIEW. Khớp chuỗi/nhãn không chứng minh độ đúng toàn bộ hoặc nhãn chuyên gia. |
| A.8.8, lượt a8cb2edc | **2/2** dòng, **6/6** tệp/trường/giá trị viện dẫn khớp | Hai tiêu chí đều Chưa đủ bằng chứng; khớp Qwen lần đầu **1/2**, khớp Agent sau VERIFY **2/2**. Qwen ban đầu ghi Không đạt cho vá OS; model mới và VERIFY giữ thiếu hồ sơ VM. | Đây là độ phủ/đồng ý của model, không phải hai nhãn chuyên gia. Nguồn container không thay hồ sơ vá OS trên VM. |

Hai gói và phiếu Codex cũ giữ nguyên; phản hồi/prompt/phiếu từng dòng mới giữ ngoài Git. Model thứ hai bổ sung căn cứ đối chiếu kỹ thuật theo góp ý, nhưng chưa có phép đo chứng minh nó “cao cấp hơn hẳn” trên tác vụ này. Theo điều kiện AC06/AC13 đang công bố, **chuyên gia AC06 0/27, A.8.8 0/2**, mức đồng ý chuyên gia trống và checklist **11/15 PASS** không đổi. Không ghi đè hai trace ReAct, xác minh zlib1g hoặc SoA; tiếp tục hoãn bấm giờ.

### Các kết quả lịch sử không gộp mẫu số

| Bộ và nguồn đối chiếu | Kết quả đã lưu | Cách diễn giải |
| --- | --- | --- |
| M1–M4: 120 ca / 20 doanh nghiệp tổng hợp, đáp án thiết kế khóa trước | Mốc đầu M1 **120/120**, M2 **72/120**, M3 **72/120**, M4 **100/120**; M4 hồi quy sau sửa **120/120**. | [Báo cáo M1–M4](archive/KIEM_CHUNG_M1_M4_TUAN_09.md), [hai run hồi quy](defense/m4-91211-regression.json). Bộ này đã dùng phân tích/sửa hệ thống, không gọi là held-out mới sau sửa. |
| M4: 36 ca mới / 6 doanh nghiệp tổng hợp, cùng dữ liệu khóa | **27/36 → 35/36**; nhận thiếu thật **9/9** cả hai; báo thiếu nhầm **3/21 → 1/21** trên ca đủ dữ kiện áp dụng. | [Hai run và input_lock](defense/m4-91216-paired.json). Đề xuất trạng thái/ID viện dẫn Qwen đã lưu và tool records giống nhau; không khẳng định phần response tự do không được ghi cũng giống nhau. H03 còn lệch vì thiếu viện dẫn, giữ nguyên. [Phân tích ca lệch](archive/DOI_CHIEU_M4_TRUOC_SAU_91216.md). |
| A.8 lịch sử: 108 ca, hai lượt mỗi ca | **214/216 lượt** khớp đáp án thiết kế; A.8.16 có hai lượt của cùng một ca bị rubric chặn. | [Hai trace A.8.16](a8-results/a816-truy-vet-2911-excerpt.json). Đây không phải 214 control đạt hoặc mức đồng ý chuyên gia. |

Không kết luận hệ thống vượt chuyên gia hoặc vượt trội thống kê. Precision/Recall/F1/FPR, chất lượng viện dẫn và thời gian chỉ dùng với mẫu số, cách loại trừ NA/unknown và manifest trong từng báo cáo chuyên biệt; không lấy điểm khớp trạng thái thay các chỉ số đó. M2 tĩnh có chỉ số thực thi N/A.

## 4. SoA lab và đợt chính

[A.8.13 · hai cặp sao lưu/khôi phục](defense/a813-restore-archive.html) và [ba control lab đến SoA](archive/NGHIEM_THU_SOA_BA_CONTROL_1201.md) chứng minh phần mềm truy được nguồn → thẩm định vai trò thử → quyết định thử → dòng SoA dự thảo. Kết quả lab không tự trở thành hồ sơ vận hành của đợt chính.

[Gói SoA 56 control mô phỏng](archive/TICH_HOP_KHOA_TUAN9.md) được sinh bằng CLI, giữ `is_synthetic=true` xuyên nguồn/manifest/mẫu thẩm định/quyết định. Bản xuất **DRAFT**, **0** thẩm định và **0** quyết định chính thức; không phải luồng React/API đã phê duyệt 56 dòng. Script tạo mẫu không tự trở thành chữ ký của người có thẩm quyền.

API đợt chính kiểm chỉ đọc ngày 11/12 vẫn **19/56** control có nguồn ngoài preset, **18/56** có nguồn đọc được, **37/56** còn thiếu nguồn ngoài preset; **0** thẩm định hiện hành, **0** quyết định áp dụng, `DRAFT_NOT_APPROVED`. [Nhận định kỹ thuật và giới hạn](archive/RA_SOAT_KY_THUAT_CODEX_1211.md). A.6.2 thiếu bản gốc đọc được khớp hash; A.8.13 còn cần log sao lưu/biên bản khôi phục vận hành khớp hệ thống, kỳ và mã bản sao. Không dùng nguồn sinh để gỡ chặn đợt chính.

## 5. Bảng nghiệm thu AC01–AC15

Trạng thái theo [bảng nghiệm thu authoritative](ACCEPTANCE.md), đối chiếu điều kiện [đặc tả mục 16](archive/CODEX_BUILD_SPEC.md#16-final-acceptance-checklist-and-traceability). PASS giữ đúng phạm vi ghi trong bảng, gồm các mục mô phỏng và bàn giao demo.

| Mục | Trạng thái | Bằng chứng đã bàn giao hoặc điều kiện còn thiếu |
| --- | --- | --- |
| AC01 | PASS | [README cài sạch, migration và demo](../README.md#cài-từ-bản-clone-mới). |
| AC02 | PASS | [Generator, seed và tái lập](ACCEPTANCE.md); tenant ABC tổng hợp, không phải doanh nghiệp thật. |
| AC03 | BLOCKED | [Rà metadata và mã công khai](archive/AC03_NGUON_CONG_KHAI_1211.md) đã nối 26/26 mã đúng năm 2022. Đây là độ phủ định danh; còn quyền dùng nội dung chuẩn đúng phạm vi và bản rà chuyên gia theo cổng nhóm. |
| AC04 | PASS | [CI PostgreSQL và cách ly tenant/vai trò](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48783067752). |
| AC05 | PASS | [Trace ReAct, policy và nguồn](defense/a88-react-archive.html). |
| AC06 | IN_PROGRESS | [Phỏng vấn/C06](defense/ac06-c06-archive.html); [rà gói/phiếu và nguồn điều kiện](archive/AC06_NGUON_NGHIEM_THU_1211.md) xác nhận chưa có phiếu mới, chuyên gia **0/27**, chưa đủ kiểm chứng ngữ nghĩa độc lập. |
| AC07 | PASS | [Bàn giao laptop và hồ sơ actor mô phỏng](archive/NGHIEM_THU_BAN_GIAO_A65.md). |
| AC08 | PASS | [Phép đo baseline/phần mềm mô phỏng](ACCEPTANCE.md); không suy thành vá OS trên VM. |
| AC09 | PASS (mô phỏng) | [Phê duyệt và đo hành động A.8.8](#đo-hành-động-a88-trên-ứng-dụng-mẫu). |
| AC10 | PASS | [Biên nhận thành công nhưng đo lại vẫn chưa đạt](defense/a88-false-success-receipt.json). |
| AC11 | BLOCKED | [Preflight hiện trạng và phương án hợp lệ](archive/AC11_PREFLIGHT_1211.md): thiếu đích/snapshot/quyền/phê duyệt; Hyper-V từ chối đọc VM. Thay đổi khóa màn hình/AD có thể thay vá OS nhưng vẫn cần ca VM thật. |
| AC12 | PASS (mô phỏng) | [React/API, khôi phục lượt gián đoạn và xuất báo cáo](ACCEPTANCE.md). |
| AC13 | IN_PROGRESS | [Tính lại prediction/reference và đối chiếu điều kiện gốc](archive/AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md). Đủ minh chứng benchmark kỹ thuật theo dòng mục 16; cổng kiểm định nhóm vẫn chờ đối chiếu ngoài, chuyên gia A.8.8 **0/2** và nguồn chuẩn theo bảng hiện hành. |
| AC14 | PASS | [Công thức score/coverage và tách trạng thái](archive/RUBRIC.md). |
| AC15 | PASS (bàn giao demo) | [Cài sạch và hướng dẫn](../README.md), [CI đúng SHA bàn giao a7c3e66](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48783067752). |

**Tổng 11/15 PASS**, AC06/AC13 IN_PROGRESS, AC03/AC11 BLOCKED. Phiếu Codex, dữ liệu thử hoặc bản xuất mô phỏng không làm tăng số PASS.

Khác biệt phạm vi được giữ rõ: dòng gốc AC13 mục 16 không nêu riêng hai nhãn chuyên gia A.8.8; đó là điều kiện kiểm định nhóm đã bổ sung. Dòng AC03 yêu cầu ghi expert review status, còn Phase 08 chặn tích hợp nguồn chuẩn khi thiếu quyền. Không lấy việc phân biệt nguồn để hồi tố hoặc ngầm nới các điều kiện đã công bố. Theo bản chép thầy, đối chiếu ngoài có thể bằng người chuyên môn hoặc model cao cấp hơn hẳn; đã có lượt chấm mù bằng model thứ hai `gpt-6.2-astra` qua phiên Codex cô lập, nhưng chưa có căn cứ thực nghiệm gọi model này là cao cấp hơn hẳn Qwen. [Giao thức, phiếu đã khóa và mẫu số](archive/DOI_CHIEU_MODEL_CHAM_MU_1211.md) tách riêng kết quả này với nhãn chuyên gia thật. Thao tác Linux đã đo lại không tự trở thành ca VM/AD/GPO thật của đặc tả AC11.


### Mở rộng AC06 đủ 10 nhóm §9.2 · 12/12/2026

[Bảng từng nhóm, lệnh và giới hạn](archive/AC06_10_NHOM_TINH_HUONG.md) · [30 câu và nguồn gốc](defense/ac06-ten-topics-basic-1212.html) · [21 câu sai/mâu thuẫn](defense/ac06-ten-topics-adversarial-1212.html).
React/FastAPI/PostgreSQL và Qwen thật đã kiểm đủ ngân hàng 10 nhóm; có 10 lượt trả lời bổ sung và 10 lượt đào tạo/kiểm tra lại bằng vai trò thử.
Từ khóa trên bộ cơ bản 79/90 → 89/90 khi phát lại sau sửa phủ định. Qwen thô khớp 37/51 ý có trích nguyên văn, so được; 33 ý chưa viện dẫn, 6 trích sai; 30/30 HUMAN_REVIEW.
Bộ bổ sung: 21/21 HUMAN_REVIEW, từ khóa 43/43 ý nhị phân so được, Qwen thô 10/15 ý có viện dẫn hợp lệ, so được; 20 ý mâu thuẫn unclear giữ ngoài mẫu số nhị phân.
Kiểm nghĩa hỗ trợ 33/33 và 9/9 ý khớp nhãn thiết kế ở hai bộ, không phải độ đúng toàn bộ. Nhãn chuyên gia 0/27 của ZIP v2 cũ giữ riêng, AC06 vẫn IN_PROGRESS.
Mã chức năng chốt `5cdeaf4`, sửa tương thích hash `e90e5a1`; lượt đo chạy trên nền `54debbf` cộng diff, xem manifest từng trang. Không thay các trace/benchmark lịch sử hoặc thời lượng Toàn.

## 6. Kiểm thử, đối chiếu báo cáo nhánh và tái lập

Lượt rà bốn AC sau bản báo cáo ban đầu đã chạy **833 Python đạt**, 8 PostgreSQL skip ở lệnh mặc định; **72/72** nhóm liên quan đạt. Đây là kiểm diff hai công cụ audit và nguồn điều kiện mới; không phải lượt benchmark/model mới hoặc nhãn chuyên gia. [Biên bản và lệnh kiểm](archive/AC13_DIEU_KIEN_VA_DOI_CHUNG_1211.md) ghi riêng kết quả này với mốc 812 của bản dưới đây. Edge mở bốn biên bản và nguồn gốc từ báo cáo, tải lại được khi chặn mạng; tổng checklist không tăng.

Trên bản bàn giao **a7c3e66**: **812 Python đạt**, **8 PostgreSQL skip** ở lệnh mặc định; **12/12** kiểm bản lưu/hash đạt. [CI đúng SHA](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48783067752) đạt Ubuntu, Windows và integration; integration chạy runner PostgreSQL bắt buộc đủ tám bài/không skip và Playwright tải báo cáo/đào tạo. Kết quả UI là kiểm thao tác và tính nhất quán báo cáo, không phải nhãn chuyên gia. Lần biên tập tài liệu này không được ghi như lần chạy model mới hoặc thời lượng Toàn diễn tập.

Đã đối chiếu bản `BAO_CAO_KET_QUA_THU_NGHIEM.md` của KhoaTuan9, nguồn nhánh `b53d73c`. Không có artifact `trial_outputs/tuan10_run/` tương ứng trong bản nhánh đã rà. Không nhập các tuyên bố REACT_OLLAMA/độ trễ, SoA approval_ready, zlib CLOSED hoặc thời lượng diễn tập mô phỏng vào kết quả main. Chỉ dùng các phần [đã tích hợp và tự kiểm lại](archive/TICH_HOP_KHOA_TUAN9.md). Trường không ghi hoặc không mở được artifact không được điền bằng suy đoán.

Từ gốc repo, mở báo cáo HTML cùng nội dung Markdown và kiểm toàn vẹn; không cần DB/Ollama, không chạy lại cập nhật hoặc bấm giờ:

```powershell
Start-Process msedge.exe (Resolve-Path 'docs/defense/experiment-results.html').Path
.\.venv\Scripts\python.exe -X utf8 scripts/build_experiment_report.py --check
.\.venv\Scripts\python.exe -X utf8 scripts/verify_defense_archives.py
```

Muốn chạy demo mới, cài đúng [README](../README.md); artifact cục bộ dùng thư mục đầu ra riêng. Báo cáo này không tự tạo phê duyệt hoặc thay quyết định zlib1g/SoA. Video **4 phút 54,36 giây** là bản ghi đã có; thời lượng diễn tập đủ lời nói và thao tác của Toàn tiếp tục để trống và hoãn.

## Tuần 11 — nhiều công cụ và hồ sơ nhận thức A.6.3

[Báo cáo và lệnh tái lập ngày 23/12](REACT_MULTITOOL_1223.md) dùng bộ mới tách
benchmark lịch sử. Trên 20 snapshot held-out, đọc cố định/VERIFY, ReAct một lượt/
VERIFY và ReAct có thể thu lại/VERIFY đều khớp nhãn thiết kế 20/20. Cả 20 ca có
ba reader có nguồn ban đầu; không phải 20 phép đo thiết bị hay nhãn chuyên gia.
Mỗi cấu hình chạy một lần/ca; chưa thấy lượt đọc sau VERIFY trong bộ mới.

Stress v1 khớp 8/9: S09 có nhãn thiết kế sai do gộp một tiêu chí Không đạt thành
toàn control Không đạt. Giữ v1 và số đo; generator v2 chỉ sửa nhãn cho lần chạy
tương lai. Không gọi Macro-F1 của stress v1 là độ đúng Agent. Baseline đọc cố
định nhanh hơn và khớp ngang nhau ở held-out; chưa chứng minh ReAct ưu việt.

A.6.3 có 10 tình huống/11 lượt Edge, hai tiêu chí và 50 đối tượng/lượt, có nộp
bổ sung theo hash rồi đánh giá lại. Giữ ABC cũ 112/113; bộ minh chứng tích lũy
có báo cáo mẫu cho 113/113 dòng tiêu chí, không phải một đợt mới hoặc tỷ lệ Đạt
ISO. Chuyên gia AC06 0/27, A.8.8 0/2; checklist 11/15 PASS không thay đổi.
