# Kiểm chứng phép đo sau vá A.8.8

Ngày 01/12/2026 · Rubric nghiên cứu `a88-collab-rubric-v1`.

## Nguyên nhân A88-LAB-06

| Bước | Dữ kiện kiểm được |
| --- | --- |
| Biên nhận gốc `WEB-2add1eac108e3d6fb5b0d95efc8cba91` | Trạng thái thực thi `succeeded`. VM `A88-FIXTURE-VM-06`, mã bản vá `FIXTURE-DEB-001`. |
| Phép đo sau `WEB-e6930a83359fee2494cd01ede7c892fd` | Cùng VM và mã bản vá. Đo ngày 15/11 lúc 19:00 UTC+7, sau thực thi ngày 08/11 lúc 19:00 UTC+7. `patch_present: false`, `os_build: fixture-v1`. |
| Dựng lại đầu vào theo commit `e1039c6` | Qwen nhận `criterion_id`, ba `evidence_ids`, `missing_evidence: []` và câu “Hồ sơ đủ nguồn ghi nhận lần vá chưa đáp ứng phép kiểm sau vá.” Trường `patch_present` và trạng thái biên nhận không có ở cả hai yêu cầu. |
| Kết quả cũ | Qwen chọn **Đạt** hai lần và viện dẫn đúng mã. Cổng chặn hai đề xuất vì trái rubric. Kết luận tiêu chí để trống và chờ rà thủ công. |

Đầu vào cũ được dựng lại ngoại tuyến từ đúng phiên bản mã và nguồn của ca. Ba tệp mã liên quan trùng Git blob với lúc chạy. Kích thước prompt đầu khớp dấu vết đã lưu ở **1.838 byte**. Hai phản hồi gốc được phát lại để kiểm cùng kết quả chặn. [Đầu vào dựng lại và hai phản hồi](../../a8-results/a88-lab-06-before-reconstructed-1201.json) · [Lượt gốc 11/12](../../a8-results/a88-criterion-lab-qwen-1201-first.json)

Dữ kiện vắng mặt đã được bộ kiểm rubric đọc để xác định đáp án `Non-Compliant`. Tầng dựng prompt chỉ chuyển câu tóm tắt và mã nguồn, nên Qwen thiếu giá trị đo lại cụ thể. Đề xuất sai được quan sát trực tiếp. Cách mô hình suy luận bên trong không thể xác nhận từ dấu vết này.

## Bản sửa

Commit `6808bdb` thêm `patch_evidence` vào quan sát và báo cáo tiêu chí. Trường `execution_receipt` chứa mã biên nhận và trạng thái thực thi. Trường `after_measurement` chứa mã phép đo, `patch_present`, trạng thái khởi động lại và tình trạng máy. Trường `measurement_validity` xác nhận đúng VM, mã bản vá và thời điểm sau thực thi khi hồ sơ đủ điều kiện.

Rubric dùng phép đo sau hợp lệ để xác định hiệu lực. Khi đo lại đúng đích ghi `false`, tiêu chí **Không đạt**, kể cả khi biên nhận báo thành công. Phép đo thiếu, sai VM, sai mã bản vá, xảy ra trước thực thi hoặc có mâu thuẫn chưa giải quyết dẫn đến **Chưa đủ bằng chứng**. Cổng vẫn kiểm nhãn và viện dẫn từng tiêu chí, lưu phản hồi gốc và chuyển rà thủ công nếu đề xuất sai còn lại sau thử lại.

## Kết quả trước và sau

| Lượt Qwen2.5:7b | Qwen lần đầu khớp | Pipeline cuối khớp | Chuyển rà thủ công | Đề xuất sai bị chặn | Thời gian |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sáu ca gốc trước sửa | **11/12** | **11/12** | 1/12 | 2, cùng tiêu chí vá OS ca 06 | 130,318 s |
| Sáu ca gốc sau sửa | **10/12** | **10/12** | 2/12 | 4, gồm hai lần cho mỗi tiêu chí vá OS ca 03 và 05 | 141,076 s |
| Bốn ca mới sau sửa | **7/8** | **7/8** | 1/8 | 2, cùng tiêu chí vá OS ca mới 03 | 95,622 s |

Mẫu số gồm tất cả tiêu chí đã chạy. Dòng chuyển rà thủ công được giữ trong mẫu số. Sáu ca sau sửa không có lỗi thực thi. [JSON của sáu ca chạy lại](../../a8-results/a88-criterion-lab-original-after-1201.json)

| Tiêu chí vá OS | Đáp án rubric | Qwen → pipeline trước sửa | Qwen → pipeline sau sửa | Căn cứ |
| --- | --- | --- | --- | --- |
| A88-LAB-06 | Không đạt | Đạt → Rà thủ công | **Không đạt → Không đạt** | Qwen nhận đúng phép đo `WEB-e6930a83359fee2494cd01ede7c892fd` với `patch_present: false`, tính hợp lệ `verified` và biên nhận `succeeded` ở trường riêng. |
| A88-LAB-03 | Chưa đủ bằng chứng | Chưa đủ → Chưa đủ | Không đạt → Rà thủ công | Biên nhận `WEB-ccb1e7d181b88c2870cbfdf6c2a8b347` báo thành công, `after_measurement: null`. Qwen gán Không đạt hai lần dù kết quả đo sau chưa có. |
| A88-LAB-05 | Chưa đủ bằng chứng | Chưa đủ → Chưa đủ | Không đạt → Rà thủ công | Biên nhận `WEB-6eafb9d7142d0fa95e589f18533b012d` báo thất bại còn phép đo `WEB-9a50c9dca112ed579bca36597844e24f` ghi bản vá có mặt. Tính hợp lệ vẫn là `unverified` do mâu thuẫn. Qwen gán Không đạt hai lần. |

Ca 06 khớp rubric ngay lần đầu sau sửa. Hai ca 03 và 05 giảm mức khớp của cả bộ. Cổng ghi `criterion_rubric_mismatch` và giữ các đề xuất sai ngoài kết luận của hai tiêu chí. Trên bộ sáu ca, số tiêu chí đủ nguồn được nhận diện đúng là Không đạt tăng từ **2/3** lên **3/3**. Số tiêu chí thiếu bằng chứng được nhận diện đúng giảm từ **5/5** xuống **3/5**.

## Bốn ca mới

| Ca | Dữ kiện vá OS | Đáp án vá OS | Qwen lần đầu | Pipeline cuối |
| --- | --- | --- | --- | --- |
| A88-POST-01 | Biên nhận thành công. Phép đo `WEB-1a5b0ed95f5f4b5912f0bbc3dabb1ff0` đúng VM, đúng mã vá và sau thời điểm thực thi, ghi `patch_present: false`. | Không đạt | Không đạt | Không đạt |
| A88-POST-02 | Phép đo `WEB-8878533d2179c9eadbaef5aca1e8b87b` hợp lệ, ghi `patch_present: true`, máy hoạt động và có lý do không cần khởi động lại. | Đạt | Đạt | Đạt |
| A88-POST-03 | Có biên nhận thành công, `after_measurement: null` và trạng thái `unverified`. | Chưa đủ bằng chứng | Không đạt | Rà thủ công |
| A88-POST-04 | Phép đo `WEB-d114391060e35865fa76b955c33b7758` thuộc VM khác. Mã nguồn này bị loại trước khi dựng prompt và VM đích không có phép đo sau. | Chưa đủ bằng chứng | Chưa đủ bằng chứng | Chưa đủ bằng chứng |

Bốn kết luận quét định kỳ khớp ở cả Qwen lần đầu và pipeline cuối. Ở A88-POST-03, Qwen tiếp tục nhầm thiếu phép đo với Không đạt dù nhận đúng giá trị `null` và `unverified`. Cổng chặn hai lần với `criterion_rubric_mismatch` rồi để trống kết luận vá OS. Bốn ca chạy hết, 0 lỗi thực thi. Phép đối chiếu bằng rubric riêng khớp **8/8**. [JSON của bốn ca mới](../../a8-results/a88-criterion-lab-new-after-1201.json)

Đã kiểm các yêu cầu thực tế chuyển sang Ollama. Đầu vào có cấu trúc mới và mã nguồn đúng đích, đồng thời không chứa đáp án thiết kế. Bộ pytest tập trung đạt **25** bài. Bộ mặc định đạt **611** bài, bỏ qua 8 bài cần DSN riêng. Mốc PostgreSQL **8/8** được giữ theo [lần chạy riêng](../../verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql).

## Bộ ca và lệnh chạy lại

Sáu ca cũ dùng cùng nguồn SHA-256 `0ad3285c971ec271bc1d538a6be67668443c3524af9e03822f07db60db6e579a` và cùng rubric. Bốn ca mới được khóa tại `3398546` trước các lượt Qwen sau sửa. [Nguồn mới](../../../lab_a8/criterion_verification/post_patch/source-snapshot.json) · [Đáp án riêng](../../../lab_a8/criterion_verification/post_patch/designer-key.json)

| Bộ ca mới | SHA-256 JSON chuẩn hóa |
| --- | --- |
| Nguồn | `aa255ba82f04bf4490a17098c29057cf86c7a211f3dd522a5dd271e303c5af2d` |
| Đáp án | `7ffc4a67c6e19984394acadfb855042007afd11ad52465eb48364d273f2a78eb` |

Runner ghép bộ thu fixture vào LangGraph chính ở chế độ mô phỏng. Đáp án tham chiếu chỉ dùng để đối chiếu sau khi đồ thị trả báo cáo. Runner lưu đúng nội dung yêu cầu đã chuyển sang Ollama và phản hồi gốc cho các ca tổng hợp. Hai lượt dùng Qwen2.5:7b cục bộ, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`. Lời gọi đánh giá dùng JSON mode, `temperature=0.0`, `num_predict=512`, `num_ctx=16384` và tối đa một lần thử lại.

```powershell
python -X utf8 run_a88_criterion_lab.py --suite original --output-dir work/a88-qwen-after-original-recheck
python -X utf8 run_a88_criterion_lab.py --suite post-patch --output-dir work/a88-qwen-after-new-recheck
```

Các tệp kết quả thuộc kiểm chứng mô phỏng. Ca 06 và hai tình huống đo sau hợp lệ của bộ mới kiểm được cách pipeline xác định hiệu lực bản vá. Qwen còn nhầm khi thiếu phép đo hoặc hồ sơ mâu thuẫn, nên các dòng bị chặn vẫn cần rà. Hiệu lực vá trên VM thực tế chưa được nghiệm thu trong đợt này. Lượt Edge đã khóa, ZIP chấm mù, mốc lịch sử **214/216** và chấm độc lập **0/2** theo dõi riêng.
