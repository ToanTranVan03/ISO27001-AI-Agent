# Đối chiếu và tích hợp đóng góp của Lê Đăng Khoa

Cập nhật 29/12/2026. Tài liệu này ghi riêng kết quả lịch sử và phần bổ sung hiện tại;
không dùng số bài kiểm thử làm tỷ lệ đúng ISO hoặc thay nhãn chuyên gia.

## Tuần 11 — kiểm tra lại minh chứng của Lê Đăng Khoa

Từ gốc kho, lấy commit nguồn nếu máy chưa có rồi chạy kiểm tra ngoại tuyến.

```shell
git fetch origin KhoaTuan11
python scripts/multitool_hard_cases.py
```

Chương trình đọc trực tiếp đối tượng Git tại `54f5902`, kiểm SHA-256 của bộ đề,
đáp án, kết quả và hai tệp Lynis. Với 54 lượt đã lưu, chương trình đối chiếu
mã nguồn bằng chứng, giới hạn ba lần đọc trong năm công cụ, tính lại VERIFY và
đếm nhãn khớp đáp án thiết kế. Không gọi lại Qwen hay ghi vào cơ sở dữ liệu.

| [Thử nghiệm run-003](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/54f590289f869581359562b91ba79da13d1f3f04/docs/a8-validation-artifacts/react-hard/run-003/summary.json) | Khớp trên 6 ca mô phỏng × 3 lần | Trung bình mỗi lượt |
|---|---:|---:|
| Đọc cố định rồi dùng mô hình đánh giá | 0/18 | 19,355 giây |
| ReAct một lượt | 6/18 | 46,329 giây |
| ReAct có đọc bổ sung | 6/18 | 71,447 giây |

Cấu hình cuối chỉ đọc hai nguồn trước khi kiểm tra ba nguồn bắt buộc nên
cả 18 lượt đều quay lại. Đọc thêm tốn thời gian và không tăng số nhãn khớp
so với ReAct một lượt. Đây là phép thử riêng, không gộp với bộ 20 ca hay
dùng làm kết quả của luồng LangGraph chính.

[Lynis 3.1.7](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/54f590289f869581359562b91ba79da13d1f3f04/docs/DOI_CHIEU_LYNIS_LAB_A8.md)
ghi chỉ số gia cố 62 trên Debian 12. Chỉ số này không đo tỷ lệ tuân thủ ISO.
Giữ riêng với lượt Lynis 3.0.8. Không sao chép nhật ký máy, thay bộ phiếu
chuyên gia hoặc đổi tên kho minh chứng đang được main tham chiếu.

## 1. Nguồn và nguyên tắc tích hợp

- Đợt 18/12: main nền `b28d01b`, KhoaTuan9 `42aad77`, KhoaTuan10 `6dcf9da`.
- Đợt 20/12: main nền `adaeb9d`, nguồn KhoaTuan10 `3b40564` (CLI chấm mù và ba test).
- Lấy chọn lọc mã, ý tưởng và kiểm thử, ghép theo kiến trúc main; không merge nguyên
  nhánh hoặc lấy nguyên commit chứa các chức năng ngoài phạm vi.
- Ghi nhận đóng góp nguồn của **Lê Đăng Khoa**; phần gia cố và nghiệm thu trên main
  được mô tả riêng dưới đây. Hai nhánh của Khoa được giữ nguyên.

## 2. Những phần đã tích hợp và cải tiến

| Hạng mục | Nhánh và tệp nguồn | Phần trên main | Minh chứng/giới hạn |
| --- | --- | --- | --- |
| Công việc theo lô | KhoaTuan9: `backend/batch_work.py`, `backend/teamwork.py` | `f34f034`: giữ nguồn/hash khi nhận việc, ghi sự kiện khi gián đoạn | 8 bài theo lô ở lượt nghiệm thu trước; không đổi ngân sách ReAct |
| Báo cáo từng đối tượng | KhoaTuan9: `backend/remediation_detail_helpers.py`, `backend/remediation_document_export.py` | `81aadb4`: ghép theo mã lượt vào bộ xuất main | 78 bài ma trận/báo cáo ở lượt trước; không chép đè kiến trúc xuất hiện có |
| Ngữ cảnh Ollama | KhoaTuan10: `agent_core/runtime_config.py` | `7be495c`: giữ mặc định từng bước, kiểm cấu hình chung, từ chối NaN/inf | Giữ giới hạn 3 lần đọc/35 giây; không chạy lại trong đợt 20/12 |
| SARIF A.8.28 | KhoaTuan9: `evidence_collectors/domain_readers.py` | `evidence_collectors/sarif_reader.py`, `agent_core/technical_sources.py`: kiểm cấu trúc, giữ High/Critical kể cả suppression, viện dẫn về tệp gốc | 7/7 ca Edge với Qwen chọn công cụ; kết luận nghiệp vụ từ rubric/VERIFY |
| Git A.8.32 | Ý tưởng đọc Git export trong `domain_readers.py` của KhoaTuan9 | `evidence_collectors/development_exports.py`: SHA triển khai, thời điểm, tệp, mô tả; phê duyệt có actor/reference/revision riêng | Commit, review và phê duyệt không thay thế nhau |
| CI A.8.25 | `_parse_cicd_pipeline` trong reader KhoaTuan9 | Kiểm workflow/run/SHA, trạng thái, phạm vi test; hủy/bỏ qua không thành Đạt | Git/CI tổng 6/6 ca Edge với `MOCK_TEST_ONLY`; không phải đo chất lượng Qwen |
| CLI chấm mù | KhoaTuan10 `3b40564`: `scripts/interactive_blind_grader.py`, `tests/test_interactive_blind_grader.py` | Main `265460e`: giữ cách hỏi từng ý, kiểm viện dẫn và CSV; thêm kiểm ZIP khóa/manifest/rubric, lưu từng ý, sửa trước chốt, kiểm nháp theo người, khóa phiên và chống ghi đè | 27/27 test CLI; phiếu thử không thành nhãn chuyên gia. [Hướng dẫn](archive/operation/HUONG_DAN_CLI_CHAM_MU.md) |

Thu GitHub trực tiếp, cache/ETag/cooldown và tải snapshot được main phát triển tiếp
sau phần Git/CI export; không gán toàn bộ phần này cho mã nguồn nhánh Khoa.
Xem [biên bản GitHub](archive/verification/GITHUB_READONLY_ACCEPTANCE.md).

## 3. Kết quả lịch sử đã nghiệm thu ngày 18/12

- SARIF **7/7** ca khớp đáp án thiết kế: sạch, High, thiếu kết quả, quét chưa hoàn tất,
  cấu trúc công cụ sai, sai hệ thống và hai biểu diễn nguồn mâu thuẫn.
- Git/CI **6/6** ca khớp thiết kế bằng mô hình thử, gồm đủ/bất lợi/thiếu nguồn.
  Hai nhóm là kiểm phần mềm trên dữ liệu tổng hợp; không cộng vào benchmark lịch sử.
- Mỗi ca nộp nguồn qua giao diện, chạy đánh giá, tải PDF/Excel/JSON, reload và đối
  chiếu mã lượt/kết luận. Ảnh là khung nhìn, không phải ảnh toàn bộ báo cáo.
- A.8.8 lượt `d9c9ce14-ff71-4503-9da4-bc41e9ef9c81`: Qwen thật, vai trò lab phê
  duyệt, cập nhật ứng dụng Linux **1.0.0 → 1.1.0**, đo lại, REQUEST_REVIEW và **REWORK**.
  Không đổi hồ sơ zlib1g. DB thử của lượt đã dọn; artifact là minh chứng lưu trữ,
  không khẳng định mã lượt này tồn tại trong DB demo đang mở.
- Giữ lỗi ban đầu do thiếu RAM OpenBLAS/ảnh toàn trang; chạy lại tuần tự với
  `OPENBLAS_NUM_THREADS=1`. Không loại lỗi để làm đẹp kết quả.
- Mốc trước sửa viện dẫn: Python **2.008**, nhóm liên quan **121** đạt. Mốc nghiệm thu
  bổ sung: Python **2.017**, PostgreSQL riêng **8/8**, JavaScript/lint/build/Ruff/mypy đạt.
  Các số này là lịch sử, không thay số bằng kết quả mới mà không ghi phiên bản.

Artifact giữ cục bộ, ngoài Git: `work/khoa-sarif-qwen-retry/`,
`work/khoa-git-ci-edge-retry/`, `work/khoa-a88-final/`; các lượt lỗi ban đầu được giữ
ở thư mục tương ứng `*-final`. Không gửi log thô hoặc thông tin truy cập lên Git.

## 4. Nghiệm thu bổ sung CLI ngày 20/12

Nền `adaeb9d`, mã CLI/test/hướng dẫn bàn giao tại `265460e`.
[CI đúng commit](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50627029398)
đạt Ubuntu, Windows và integration; đây là CI của mã CLI, không phải nhãn chuyên gia.

| Phép kiểm | Kết quả thực chạy |
| --- | --- |
| Python toàn bộ trên mã cuối | **2.066 đạt**, 8 PostgreSQL bỏ qua ở lệnh mặc định |
| PostgreSQL DB riêng | **8/8**, không bỏ qua; runner tự dọn container thử |
| CLI riêng | **27/27**: hợp lệ, gói/manifest/phiên bản sai, thiếu file, nhãn/viện dẫn sai, lưu từng ý, ngắt/khôi phục, sửa, sai người, nháp hỏng, khóa đồng thời, CSV đã có, thoát tiến trình đột ngột |
| Kiểm tĩnh | Ruff toàn repo theo bộ kiểm CI, Ruff đầy đủ hai tệp mới và `src migrations ui`; mypy 43 tệp đạt |
| Qua bộ tiếp nhận AC06 | Phiếu thử đủ **27/27**, nhập lại thêm **0**, xuất JSON/HTML và chỉ số bằng bộ so sánh hiện có |
| Qua bộ tiếp nhận A.8.8 | Phiếu thử đủ **2/2**, cố ý đồng ý **1/2**; xuất JSON/HTML có nguồn gốc |
| Tính toàn vẹn | Hai ZIP gốc giữ nguyên SHA-256; CLI không đọc kết quả AI trong phiên chấm |

Các thay đổi so với nhánh nguồn: lưu sau từng **ý** thay vì từng câu; kiểm nháp và
người chấm; cho xem/sửa trước chốt; không ghi đè; khóa hệ điều hành tự nhả khi
ngắt tiến trình; hiện toàn bộ nguồn thay vì chỉ vài phần tử đầu. Dùng lại ba ý
kiểm thử của Khoa và mở rộng thành 27 test, không tuyên bố giữ nguyên cả ba test.

Phiếu/nháp và báo cáo thử: `work/blind-cli-20261220/trials/`. Tất cả ghi dữ liệu thử,
**0 nhãn chuyên gia**; không dùng kết quả thử để nâng checklist. Thử ngắt tiến trình
không tương đương kiểm mất điện vật lý. Không đổi frontend nên không chạy lại
Edge/JavaScript trong đợt CLI này; dùng lại kết quả hợp lệ trước đó.

Lệnh chạy lại từ gốc repo:

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/test_interactive_blind_grader.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe -B -X utf8 scripts/check_disposable.py postgres --output work/blind-cli-postgres-moi
```

Chọn output PostgreSQL mới, không ghi đè biên bản cũ. Xem lệnh CLI cho từng gói
và quy trình nhận phiếu tại [hướng dẫn sử dụng](archive/operation/HUONG_DAN_CLI_CHAM_MU.md).

## 5. Những phần không tích hợp và lý do

| Phần nguồn | Quyết định |
| --- | --- |
| VMware/WinRM | Hoãn; main giữ Hyper-V/PowerShell Direct. Chưa có nghiệm thu VM thật; không thay môi trường hoặc đổi AC11 |
| Xuất lại gói chấm mù | Không lấy; main đã có Excel/CSV, hai ZIP khóa và tiếp nhận/đối chiếu. Không cho đổi hash rubric để hợp thức hóa gói khác |
| Bộ đếm diễn tập | Không lấy theo yêu cầu tiếp tục hoãn bấm giờ |
| `run_56_qwen_checkpoint.py` | Không lấy; main đã có `run_control_batch.py` kiểm manifest/khôi phục. Artifact nguồn chỉ ghi 6 hoàn thành, 50 còn lại, chưa đủ căn cứ kết luận toàn bộ lượt |
| Structured collectors trùng | Dùng reader main cho nhân sự, vật lý, OCR và bảng nhiều sheet; giữ hợp đồng 56 control/113 tiêu chí nghiên cứu |
| PostgreSQL runner riêng | Dùng `scripts/check_disposable.py` hiện có, tránh tạo công cụ trùng |

## 6. Giới hạn và trạng thái hiện hành

Giữ **11/15 PASS**, AC06 chuyên gia **0/27**, A.8.8 chuyên gia **0/2**. AC03 còn
quyền nội dung chuẩn/bản rà; AC11 còn nghiệm thu VM được duyệt. Zlib1g đã CLOSED
riêng, A.8.8 REWORK không tự đóng. Không thay benchmark, Hyper-V, Render hoặc dữ
liệu vận hành. Có nguồn trong 56 control không đồng nghĩa nghiệm thu đầy đủ ISO.

Không suy CI thành công hoặc không có phát hiện SARIF thành tuân thủ đầy đủ.
Kiểm viện dẫn tồn tại chỉ chứng minh định dạng/căn cứ truy được, không chứng nhận
ý nghĩa đúng hay người chấm độc lập. Excel tiếp tục dùng được. Điều kiện tiếp theo
là người có chuyên môn tự chấm và điều phối xác nhận đúng hồ sơ.
