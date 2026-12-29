# Nghiệm thu GitHub chỉ đọc và snapshot

## Kết luận hiện hành

Kiểm lại ngày 18/12/2026 trên main nền `fd2f331`. Hai commit sau `1277316` là `04a4fcc` (cache, xử lý giới hạn và tải snapshot) và `fd2f331` (báo cáo). Chức năng đã có, không triển khai lại. Lượt kiểm này chỉ chạy 22 bài liên quan, kiểm hash bản xuất và thử API một lần khi hết thời gian chờ. Không tạo bản sao project, môi trường Python hoặc benchmark mới.

Giới hạn còn lại là endpoint commit vẫn trả HTTP 429. Chưa có căn cứ kết luận PR/review tương ứng có hay không. Chưa chốt đọc commit/PR/review trực tiếp thành công. Đề xuất đóng băng chức năng sau CI đạt và công bố giới hạn này khi bảo vệ.

## Phạm vi phần mềm đã hoàn thành

- Qwen chọn `read_github_commits` hoặc `read_github_actions` trong LangGraph chính. Server khóa đợt và commit SHA; mặc định tắt. Repository cố định `ToanTranVan03/ISO27001-AI-Agent`.
- Chỉ GET API công khai, không cấu hình Authorization trong ứng dụng, không dùng credential Git push làm API token, không yêu cầu token trong chat. Không theo redirect sang đích khác.
- Giữ ngân sách ReAct 3 công cụ/35 giây; mỗi công cụ GitHub tối đa 20 giây trong ngân sách còn lại.
- Cache phản hồi hợp lệ 300 giây theo đợt và URL, kiểm hash trước khi dùng, giữ thời điểm thu gốc và nhãn `network`, `fresh_cache`, `etag_revalidated`. Có ETag/304 và gộp lời gọi trùng trong một tiến trình API.
- Cooldown lưu đĩa dùng chung giữa các đợt. Tôn trọng Retry-After, reset khi quota còn 0; thiếu chỉ dẫn thì chờ ít nhất 60 giây và tăng backoff nếu tiếp tục bị hạn chế. Không ngủ để cố vượt ngân sách ReAct. Lỗi kết nối/502/503/504 chỉ thử lại một lần khi còn thời gian.
- Lưu URL, thời điểm, SHA-256 byte gốc và phản hồi gốc trong `work/github-reads/`; snapshot tóm tắt có hash riêng trong trace. Giao diện tải snapshot bằng dữ liệu từ báo cáo đã được phân quyền và kiểm hash trước khi xuất.
- Giới hạn snapshot là 5 commit, 30 tệp của commit khóa, 10 PR liên quan, review của PR đầu, 5 workflow run và 10 job tóm tắt của run đầu. Có ghi trang chưa đọc. Đây không phải toàn bộ lịch sử, phê duyệt triển khai, phạm vi kiểm thử đầy đủ hoặc báo cáo SAST.
- VERIFY giữ “Chưa đủ bằng chứng” khi chỉ có snapshot/thu mạng thất bại mà chưa có hồ sơ chính sách, phê duyệt hoặc SAST đủ phạm vi. Commit, review và CI thành công không tự chứng minh tuân thủ ISO.

Tham khảo [hướng dẫn giới hạn GitHub](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api#rate-limit-errors).

## Chẩn đoán HTTP 429

Lần đầu có thông báo `temporarily being throttled`, quota còn 51/60 và không có Retry-After. Lần tiếp còn 49/60 nhưng vẫn 429. Lần kiểm lại sau dọn dung lượng còn 59/60 và endpoint vẫn trả cùng loại lỗi; công cụ tăng số lần hạn chế và đặt cooldown mới. Đây là hạn chế tạm thời của endpoint, không phải bằng chứng cạn quota chính hoặc cấu hình token sai. Phản hồi không cung cấp nguyên nhân nội bộ chi tiết hơn.

[Chẩn đoán kiểm lại](../../../work/github-recheck-1812/recheck.json) giữ header được phép, thời điểm và SHA đã yêu cầu. Không đổi endpoint hoặc danh tính để né giới hạn; dừng sau lần thử được phép. File xuất sẵn tiếp tục là phương án dự phòng.

## Minh chứng Qwen và Edge đã đạt

Dùng lại [biên bản DB lab](../../../work/github-rate-edge-final/acceptance.json), [ba mã lượt](../../../work/github-rate-edge-final/browser/github-proof.json) và [phản hồi Ollama](../../../work/github-rate-edge-final/browser/record-matrix-ollama.jsonl). Đây là các lượt đã lưu, không nhận là lượt AI mới của phiên kiểm lại.

| Control | Mã lượt | Thời gian Agent | Nguồn mạng | Kết luận |
| --- | --- | --- | --- | --- |
| A.8.25 | 77d83da2-55f6-4e62-b479-df0bcde43d2e | 18,89 giây | Commit lỗi | Chưa đủ bằng chứng |
| A.8.28 | 539fc7b3-45e6-432a-8641-f6c527dc6597 | 18,95 giây | Commit lỗi | Chưa đủ bằng chứng |
| A.8.32 | cfd4e483-0410-4b0f-8d12-7edb1d8f7ce8 | 23,28 giây | Commit lỗi; Actions có nguồn mới | Chưa đủ bằng chứng |

Đo từ started_at đến finished_at, không gồm đăng nhập/xuất báo cáo. PostgreSQL khớp mã lượt; có 12 phản hồi Ollama HTTP 200. Qwen không bị ép chọn đủ hai công cụ ở mọi control. Trace giữ cả lỗi, nguồn thành công và lý do VERIFY.

Các lượt cũ `work/github-direct-qwen-trial`, `work/github-direct-qwen-verified`, `work/github-direct-qwen-final` được giữ riêng. Lượt đầu lỗi bước xác thực còn dùng schema ma trận cũ; đã sửa kiểm job GitHub và phản hồi Ollama riêng. Lượt tiếp cho thấy Qwen có thể đề xuất Không đạt khi mọi nguồn mạng lỗi; VERIFY đã được sửa và phản hồi đầu vẫn giữ. Không đổi nhãn benchmark.

## Snapshot đã nghiệm thu trên Edge

- Đã xem và tải snapshot riêng ở A.8.32, mở file tải xuống và khớp SHA-256 trong trace: 1/1 snapshot có sẵn. Hai ca không có nguồn thành công không có mẫu số đối chiếu hash.
- Reload mở lại được báo cáo. Yêu cầu API báo cáo không có phiên đăng nhập bị từ chối.
- Ba ca snapshot thiếu/sai cấu trúc được tiêm vào phản hồi đọc của trình duyệt; không sửa PostgreSQL. Giao diện cảnh báo và không cho tải. Nút tải kiểm hash bằng Web Crypto.
- JSON/PDF/Excel cùng có mã nguồn và hash snapshot; byte phản hồi gốc trên đĩa khớp hash ghi nhận.
- Lượt kiểm lại xác minh các tệp/hash đã lưu; không tạo thêm một lần bấm Edge.

[Snapshot tải xuống](../../../work/github-rate-edge-final/browser/github-A.8.32-snapshot.json) · [JSON](../../../work/github-rate-edge-final/browser/github-A.8.32.json) · [PDF](../../../work/github-rate-edge-final/browser/github-A.8.32.pdf) · [Excel](../../../work/github-rate-edge-final/browser/github-A.8.32.xlsx) · [Ảnh Edge](../../../work/github-rate-edge-final/browser/github-A.8.32.png).

## Kiểm thử và số liệu cho báo cáo

Bản chốt trước đã đạt 2.039 Python, 8 PostgreSQL bỏ qua mặc định, DB riêng 8/8, JavaScript 46/46, lint/build/Ruff/mypy. Nhóm GitHub/cache 22/22. Lượt kiểm lại đạt 22/22 bài liên quan và kiểm hash bản xuất; không chạy lại các nhóm còn nguyên.

Lệnh thử đầu thiếu thư mục cha của --basetemp nên lỗi thiết lập test; sau khi tạo thư mục kiểm lại, cùng bộ test đạt. Đây không phải lỗi sản phẩm. Không sửa đáp án để đạt.

[Bảng số liệu Word/PowerPoint](../../github-direct-official-numbers.csv) giữ riêng 3 control, 12 HTTP 200, 1/1 snapshot tải được và 3 ca lỗi giao diện. Các số này không phải độ chính xác ISO hoặc nhãn chuyên gia. Checklist vẫn 11/15 PASS; chuyên gia AC06 0/27, A.8.8 0/2.

## Đường demo và tái kiểm ngắn

1. Mở báo cáo A.8.32, chỉ mã lượt và công cụ Qwen chọn trong “Các bước thu bằng chứng”.
2. Chỉ nguồn Actions thành công và lỗi commit/cooldown. Mở “Snapshot GitHub chỉ đọc”, xem repo, SHA, thời điểm, hash rồi tải JSON riêng.
3. Chỉ kết luận Chưa đủ bằng chứng, giải thích thiếu chính sách/phê duyệt/SAST. Mở PDF/Excel/JSON cùng mã lượt để đối chiếu.
4. Khi API hạn chế truy cập, dùng báo cáo đã lưu và công bố đúng thời điểm, không nhận file dự phòng là phép đọc mạng mới.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
New-Item -ItemType Directory -Force work/github-recheck-1812 | Out-Null
.\.venv\Scripts\python.exe -B -X utf8 -m pytest -q tests/test_github_http.py tests/test_github_reads.py -p no:cacheprovider --basetemp work/github-recheck-1812/tests
.\.venv\Scripts\python.exe -B -X utf8 scripts/check_github_snapshot_exports.py work/github-rate-edge-final/browser/github-A.8.32.json
```

Chỉ chạy lại Edge/Qwen khi có thay đổi chịu ảnh hưởng hoặc cần xác nhận API đã gỡ hạn chế. Dùng runner hiện có `scripts/check_disposable.py records --real-model qwen2.5:7b` cùng cấu hình thử GitHub và output mới; không khôi phục dependency cài thử cũ đã dọn. Đợt đã nghiệm thu dùng SHA `2ee9254b48271ca8d9b5628f8f0e7abea1ac28b3`, assessment thử `7f7c009b-bdcd-5b33-934e-15251ad2c976`. Không dùng DB vận hành. A.8.8, AC11, zlib1g CLOSED, các bộ phiếu khóa, benchmark và Render giữ nguyên.
