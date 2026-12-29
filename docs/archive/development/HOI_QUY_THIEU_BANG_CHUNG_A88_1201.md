# Hồi quy thiếu bằng chứng và nguồn mâu thuẫn A.8.8

Ngày 01/12/2026 · Bộ mô phỏng đã khóa · Rubric `a88-collab-rubric-v1`.

## Truy vết ba tiêu chí vá OS ở mốc d3469be

| Tiêu chí | Dữ kiện gốc | Dữ liệu gửi Qwen trong cả hai lần | Kết luận, quy tắc và lý do bị chặn |
| --- | --- | --- | --- |
| A88-LAB-03 · Vá OS | Đo trước `WEB-cfb572cd5c102646a1aeb77481806eea` ghi bản vá vắng mặt. Biên nhận `WEB-ccb1e7d181b88c2870cbfdf6c2a8b347` báo `succeeded`. Hồ sơ thiếu phép đo sau. | Hai mã nguồn đúng VM, `execution_receipt.status: succeeded`, `after_measurement: null`, `measurement_validity.status: unverified`, có danh sách nguồn thiếu. | Qwen chọn **Không đạt** hai lần. Rubric cần phép đo sau cùng VM. Thiếu phép đo thì **Chưa đủ bằng chứng**. Cổng ghi `criterion_rubric_mismatch` ở cả hai lần và chuyển rà thủ công. |
| A88-LAB-05 · Vá OS | Đo trước `WEB-d9f56c83fbce5084ef465f537492c533` ghi vắng mặt. Biên nhận `WEB-6eafb9d7142d0fa95e589f18533b012d` báo `failed`, đo sau `WEB-9a50c9dca112ed579bca36597844e24f` lại ghi `patch_present: true`. | Ba mã nguồn đúng VM, trạng thái thực thi `failed`, giá trị đo sau `true`, tính hợp lệ `unverified`, yêu cầu đối chiếu mâu thuẫn. | Qwen chọn **Không đạt** hai lần. Rubric kết luận **Chưa đủ bằng chứng** khi chưa giải quyết mâu thuẫn trong hồ sơ bắt buộc. Cổng ghi `criterion_rubric_mismatch` hai lần và chuyển rà thủ công. |
| A88-POST-03 · Vá OS | Đo trước `WEB-e86099cca3ed26b000259b214f611ef1` ghi vắng mặt. Biên nhận `WEB-02588640eb948255b601ad4f6f7d7c61` báo `succeeded`. Hồ sơ thiếu phép đo sau. | Hai mã nguồn đúng VM, `execution_receipt.status: succeeded`, `after_measurement: null`, `measurement_validity.status: unverified`, có danh sách nguồn thiếu. | Qwen chọn **Không đạt** hai lần dù phép đo sau chưa có. Cổng ghi `criterion_rubric_mismatch` hai lần và chuyển rà thủ công. |

Đã đối chiếu từng yêu cầu với phản hồi gốc. Cả ba tiêu chí đều truy đúng nguồn và chuẩn hóa đúng dữ kiện. Qwen viện dẫn đúng mã ở hai lần trả lời của từng tiêu chí. Sai lệch quan sát được nằm ở bước chọn nhãn từ dữ kiện đã chuẩn hóa. [Trace sáu ca tại mốc 10/12](../../a8-results/a88-criterion-lab-original-after-1201.json) · [Trace bốn ca tại mốc 7/8](../../a8-results/a88-criterion-lab-new-after-1201.json)

## Xử lý trong LangGraph

Commit `a93279a` sử dụng kết quả kiểm tính hợp lệ của `a88_criteria.py` trước bước đánh giá vá OS bằng mô hình. Commit `106584e` áp dụng cùng cơ chế cho quét định kỳ khi rubric xác định hồ sơ chưa đủ.

- Thiếu phép đo sau hoặc chỉ có phép đo sai VM dẫn tới **Chưa đủ bằng chứng** theo rubric. Dữ kiện sai VM bị loại ở bước giới hạn phạm vi nguồn.
- Biên nhận và phép đo mâu thuẫn dẫn tới **Chưa đủ bằng chứng** khi rubric xác định hồ sơ chưa hợp lệ. Lý do đối chiếu mâu thuẫn được giữ trong kết quả.
- Khi phép đo hợp lệ, Qwen vẫn nhận biên nhận và phép đo ở hai trường riêng. Đúng VM, đúng mã bản vá, đo sau thực thi và ghi `patch_present: false` dẫn tới **Không đạt** theo rubric, kể cả biên nhận báo thành công. Cổng kiểm cả nhãn và viện dẫn. Đề xuất trái rubric có tối đa một lần thử lại, sau đó chuyển rà thủ công với kết luận tiêu chí để trống.

Các tiêu chí chốt trực tiếp bằng rubric có `gate: rubric_direct` và sự kiện `A88 CRITERIA RUBRIC DECISION` ghi mã quy tắc, phiên bản rubric, nguồn và lý do. Chúng không đi vào yêu cầu phân loại của Qwen. ReAct thu nguồn và phần đánh giá của các tiêu chí có nguồn hợp lệ vẫn chạy qua LangGraph. JSON giữ riêng đề xuất Qwen, quyết định trực tiếp và kết luận pipeline.

## So sánh trước và sau

| Lượt | Qwen lần đầu khớp | Pipeline cuối khớp | Tiêu chí chốt trực tiếp bằng rubric | Tiêu chí chuyển rà | Đề xuất sai bị chặn |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sáu ca cũ, trước thay đổi phép đo | 11/12 | 11/12 | 0 | 1 | 2 trên cùng tiêu chí vá OS A88-LAB-06 |
| Sáu ca cũ, mốc d3469be | 10/12 | 10/12 | 0 | 2 | 4 |
| Bốn ca mới, mốc d3469be | 7/8 | 7/8 | 0 | 1 | 2 |
| Sáu ca cũ, bản a93279a | **9/10** | **12/12** | 2, thuộc 2 ca | 0 | 1 |
| Bốn ca mới, bản a93279a | **6/6** | **8/8** | 2, thuộc 2 ca | 0 | 0 |
| Sáu ca cũ, bản 106584e | **7/7** | **12/12** | 5, thuộc 3 ca | 0 | 0 |
| Bốn ca mới, bản 106584e | **5/5** | **8/8** | 3, thuộc 2 ca | 0 | 0 |

Ở bản `a93279a`, A88-LAB-03 và A88-LAB-05 có kết luận vá OS **Chưa đủ bằng chứng** trực tiếp từ rubric. Riêng phần quét định kỳ của A88-LAB-03 còn thiếu bản ghi kỳ thứ hai. Qwen lần đầu trả **Không đạt**, bị cổng chặn rồi sửa thành **Chưa đủ bằng chứng** ở lần thử lại. Bản này giữ A88-LAB-06 **Không đạt** ngay từ đề xuất đầu đến kết luận cuối. Nguồn quyết định là phép đo sau `WEB-e6930a83359fee2494cd01ede7c892fd` trên đúng VM và đúng gói, ghi `patch_present: false` sau khi biên nhận báo thành công. Sáu ca chạy trong 118,663 giây. [Trace sáu ca bản mới](../../a8-results/a88-criterion-lab-original-direct-rule-1201.json)

Ở bộ mới, A88-POST-03 thiếu phép đo sau và A88-POST-04 chỉ có phép đo từ VM khác. Rubric chốt **Chưa đủ bằng chứng** cho cả hai phần vá OS. A88-POST-01 và A88-POST-02 vẫn đi qua Qwen để phân loại phép đo hợp lệ ghi bản vá vắng mặt hoặc hiện diện. Bốn ca chạy trong 80,096 giây. [Trace bốn ca bản mới](../../a8-results/a88-criterion-lab-new-direct-rule-1201.json)

Kiểm tra hash xác nhận cùng nguồn, rubric và đáp án với hai báo cáo của mốc `d3469be`. Với sáu ca gửi cả hai tiêu chí cho Qwen, yêu cầu phân loại lần đầu giống bản trước. Trên cùng tập 10 tiêu chí được giao cho Qwen ở bộ cũ, mốc 11/12 trước đó cũng khớp **9/10**. Hai tiêu chí rubric chốt trực tiếp không nằm trong số đúng của Qwen.

`a93279a` giảm lỗi chọn Không đạt từ **2 xuống 1** ở bộ cũ và từ **1 xuống 0** ở bộ mới so với mốc `d3469be`. Khi chạy thêm trên Edge, hồ sơ quét chỉ có bản kiểm kê container với cảnh báo mô phỏng. Qwen chọn Không đạt ở lần đầu, rồi trả Chưa đủ bằng chứng kèm một viện dẫn sai ở lần thử lại. Cổng chặn cả hai. Đây là lý do mở rộng cách chốt trực tiếp sang tiêu chí quét định kỳ ở `106584e`. [Trace Edge của bản trung gian](../../a8-results/a88-edge-patch-only-rule-1201.json)

`106584e` chạy sáu ca cũ trong **84,852 giây**. Hai ca chốt cả hai tiêu chí bằng rubric. ReAct vẫn dùng Qwen để thu nguồn ở hai ca này. Qwen phân loại đúng cả bảy tiêu chí có đủ nguồn. Trên đúng bảy tiêu chí đó, mốc đầu khớp **6/7**. Pipeline khớp **12/12**, giữ kết quả **Không đạt** của A88-LAB-06 dựa trên phép đo sau đã xác minh. [Trace sáu ca bản hoàn chỉnh](../../a8-results/a88-criterion-lab-original-rule-final-1201.json)

Bộ bốn ca mới chạy trong **57,025 giây**, một ca được chốt cả hai tiêu chí bằng rubric. Qwen phân loại đúng cả năm tiêu chí có đủ nguồn. Trên hai bộ, toàn bộ **8/8** tiêu chí thiếu bằng chứng khớp đáp án do rubric chốt. Cả hai lượt hoàn tất, 0 lỗi thực thi, 0 đề xuất bị chặn và 0 tiêu chí chuyển rà. Hồ sơ mâu thuẫn ở A88-LAB-05 vẫn cần đối chiếu nguồn để xác nhận tình trạng bản vá. [Trace bốn ca bản hoàn chỉnh](../../a8-results/a88-criterion-lab-new-rule-final-1201.json)

## Kết luận sử dụng bản demo

Đề xuất dùng **`106584e` cho demo lab A.8.8**. Ca 06 giữ đúng, số lần Qwen đề xuất Không đạt khi bằng chứng còn thiếu giảm về **0** ở cả hai bộ nhờ các tiêu chí đó được quyết định theo rubric. Pipeline bộ cũ đạt **12/12**, vượt mốc **11/12**.

Hồi quy Edge đạt ở lượt `516d3840-80d0-4f6a-b238-7ba73f90ed85`. LangGraph dùng Qwen để chọn phép đọc lab, sau đó rubric chốt hai tiêu chí **Chưa đủ bằng chứng**. Đã mở và tải báo cáo JSON trên giao diện. DB PostgreSQL thử đã dọn và số bản ghi chính giữ nguyên theo kiểm tra của runner. [Báo cáo Edge bản hoàn chỉnh](../../a8-results/a88-edge-rule-final-1201.json)

Bộ pytest tập trung đạt **29** bài. `pytest -q` đạt **615** bài, 8 bài PostgreSQL cần DSN bỏ qua trong lượt mặc định. [Lần chạy PostgreSQL riêng](../../verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql) đã đạt **8/8**. Frontend lint và build đạt. Build có cảnh báo kích thước bundle.

Kết quả trên dùng nguồn lab mô phỏng. Hiệu lực vá trên VM thật vẫn chờ nghiệm thu riêng. Lượt Edge đã khóa, kết quả lịch sử **214/216** và chấm độc lập **0/2** được theo dõi riêng.

## Lệnh chạy lại

Dùng môi trường Python của dự án và Ollama cục bộ. Mỗi lệnh tạo thư mục đầu ra mới.

```powershell
python -X utf8 run_a88_criterion_lab.py --suite original --output-dir work/a88-direct-rule-original-recheck
python -X utf8 run_a88_criterion_lab.py --suite post-patch --output-dir work/a88-direct-rule-new-recheck
python -X utf8 run_isolated_acceptance.py --execute --a88-react-only --output work/a88-rule-final-edge-recheck.json
```

Giữ cùng ảnh chụp nguồn, đáp án và rubric. Chạy Qwen2.5:7b digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, JSON mode, `temperature=0.0`, `num_predict=512`, `num_ctx=16384` và tối đa một lần thử lại. Mẫu số Qwen gồm các tiêu chí được giao cho mô hình. Mẫu số pipeline gồm mọi tiêu chí đã chạy.
