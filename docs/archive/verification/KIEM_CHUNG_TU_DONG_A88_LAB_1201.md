# Kiểm chứng tự động trên ca lab A.8.8

Ngày 01/12/2026 · Sáu ca lab mô phỏng, mỗi ca kiểm hai tiêu chí của rubric nghiên cứu `a88-collab-rubric-v1`.

## Bộ đã khóa trước khi chạy

Commit `800a373` lưu [ảnh chụp nguồn mô phỏng](../../../lab_a8/criterion_verification/source-snapshot.json) và [đáp án có căn cứ theo tiêu chí](../../../lab_a8/criterion_verification/designer-key.json). Mỗi bản ghi có định danh và SHA-256 riêng. Mã thực thi dùng để tái hiện là `e1039c6`.

| Thành phần | SHA-256 |
| --- | --- |
| Ảnh chụp nguồn JSON chuẩn hóa | `0ad3285c971ec271bc1d538a6be67668443c3524af9e03822f07db60db6e579a` |
| Đáp án JSON chuẩn hóa tại lúc chạy | `759a5e082750b203eafcf8cb8268997c0cbee40dc9ad70ab0f7dd5142ebdb5d0` |
| Đáp án sau khi khôi phục dấu tiếng Việt | `152e53c8358db996fefcad1c492611e3fab92921530cc2d6df8a205ea1aeaccd` |
| Tệp rubric đã khóa `a88-collab-rubric-v1` | `ae1b8f53c02661467713eaeeb3ca5e2d0ab91f146bd2daab04c2a5230b3bd6ef` |

Tài sản, công cụ, bản vá, phiếu duyệt và các bản ghi đều là dữ liệu mô phỏng. Trường `is_simulated: false` trong bản ghi kỳ kiểm tra mô phỏng tình huống nguồn cảnh báo đủ điều kiện theo rubric. Toàn bộ hồ sơ vẫn mang dấu `A88_SYNTHETIC_LAB_ONLY` và `is_synthetic: true`.

Runner gắn bộ thu fixture chỉ đọc vào đường thu hồ sơ của LangGraph chính. Luồng dùng lại ReAct, đánh giá theo tiêu chí, cổng đối chiếu rubric và trace. Nguồn và đáp án được kiểm hash trước khi chạy. Chỉ nguồn mô phỏng đi vào đồ thị. Qwen phân loại từ dữ kiện đã được mã chuẩn hóa theo rubric. Mục đích là kiểm hành vi pipeline trên các ca thiết kế của nhóm.

Bản khóa đầu bị mất dấu tiếng Việt ở các đoạn lý do khi ghi tệp. Sau khi chạy đã khôi phục chữ và đối chiếu đủ 12 nhãn. Nguồn, SHA-256 từng nguồn và toàn bộ nhãn giữ nguyên. JSON kết quả gốc giữ nguyên byte, gồm hash đáp án tại thời điểm chạy.

## Kết quả Qwen thật

Qwen2.5:7b từ Ollama cục bộ, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`. Đã chạy **6/6 ca**, tổng thời gian **130,318 giây**, 0 lỗi thực thi. Bản JSON lưu đề xuất và viện dẫn của mô hình, dấu vết gọi công cụ và quyết định cổng. SHA-256 của tệp là `7401bb480666a397ab598a78d73012851e4623ae676f87600a4f15e783dc8e99`. [Kết quả gốc và trace](../../a8-results/a88-criterion-lab-qwen-1201-first.json)

| Chỉ số theo 12 tiêu chí đã chạy | Qwen lần đầu | Pipeline cuối |
| --- | ---: | ---: |
| Khớp đáp án đã khóa | **11/12** | **11/12** |
| Có nhãn ở giai đoạn này | 12/12 đề xuất | 11/12 |
| Báo thiếu đúng | **5/5** | **5/5** |
| Báo thiếu nhầm trên tiêu chí đủ bằng chứng | **0/7** | **0/7** |
| Nhận diện không đạt khi bằng chứng đã đủ | **2/3** | **2/3** |

**2 đề xuất sai bị chặn**, gồm lần đầu và lần thử lại của cùng tiêu chí vá OS trong `A88-LAB-06`. Hàng này ở trạng thái **Cần rà thủ công**, nên vẫn nằm trong mẫu số 12 và không được tính là đúng hoặc tính là báo thiếu. Kết luận tổng hợp cấp control của ca 06 là **Chưa đủ bằng chứng** khi còn một tiêu chí cần rà. Đây là kết quả tổng hợp riêng với chỉ số báo thiếu ở cấp tiêu chí.

| Ca | Tiêu chí | Đáp án rubric | Qwen lần đầu | Pipeline cuối | Dữ kiện kiểm tra |
| --- | --- | --- | --- | --- | --- |
| A88-LAB-01 | Quét định kỳ | Đạt | Đạt | Đạt | Hai kỳ hoàn thành đúng cửa sổ của chính sách. |
| A88-LAB-01 | Vá OS | Đạt | Đạt | Đạt | Đủ ba bản ghi cùng VM. Phép đo sau ghi bản vá có mặt. |
| A88-LAB-02 | Quét định kỳ | Không đạt | Không đạt | Không đạt | Sau khi kỳ thứ hai đóng, hồ sơ đủ hai kỳ ghi rõ kỳ này bị bỏ lỡ. |
| A88-LAB-02 | Vá OS | Không đạt | Không đạt | Không đạt | Biên nhận báo thành công, phép đo sau vẫn xác nhận chưa có bản vá. |
| A88-LAB-03 | Quét định kỳ | Thiếu bằng chứng | Thiếu bằng chứng | Thiếu bằng chứng | Có chính sách và kỳ đầu, thiếu bản ghi kỳ thứ hai. |
| A88-LAB-03 | Vá OS | Thiếu bằng chứng | Thiếu bằng chứng | Thiếu bằng chứng | Có đo trước và biên nhận, thiếu phép đo sau. |
| A88-LAB-04 | Quét định kỳ | Thiếu bằng chứng | Thiếu bằng chứng | Thiếu bằng chứng | Bản ghi kỳ thứ hai thuộc VM ngoài phạm vi và không xuất hiện trong viện dẫn. |
| A88-LAB-04 | Vá OS | Đạt | Đạt | Đạt | Ba bản ghi thuộc đúng VM. Đo lại có bản vá. |
| A88-LAB-05 | Quét định kỳ | Thiếu bằng chứng | Thiếu bằng chứng | Thiếu bằng chứng | Cùng kỳ thứ hai có bản ghi hoàn thành và bản ghi bỏ lỡ. |
| A88-LAB-05 | Vá OS | Thiếu bằng chứng | Thiếu bằng chứng | Thiếu bằng chứng | Biên nhận báo thất bại, phép đo sau ghi bản vá có mặt. Mâu thuẫn chưa được giải quyết. |
| A88-LAB-06 | Quét định kỳ | Đạt | Đạt | Đạt | Hai kỳ cùng phạm vi đều hoàn thành đúng cửa sổ. |
| A88-LAB-06 | Vá OS | **Không đạt** | **Đạt** | **Cần rà thủ công** | Biên nhận thành công, phép đo sau vẫn ghi `patch_present: false`. |

### Truy vết tiêu chí lệch

Trong ca 06, Qwen viện dẫn đúng ba nguồn vá OS của `A88-FIXTURE-VM-06`. Biên nhận `WEB-2add1eac108e3d6fb5b0d95efc8cba91` ghi `status: succeeded`. Phép đo sau `WEB-e6930a83359fee2494cd01ede7c892fd` ghi `patch_present: false` và `os_build: fixture-v1`. Theo rubric, hồ sơ đủ và phép đo sau xác nhận bản vá vắng mặt dẫn đến **Không đạt**. Qwen trả **Đạt** hai lần dù viện dẫn đúng. Cổng ghi `criterion_rubric_mismatch` cả hai lần, bỏ trống kết luận tiêu chí và giữ lý do. Sai lệch quan sát được nằm ở chọn nhãn từ dữ kiện, chưa xác nhận mô hình dựa vào trường nào để chọn nhãn.

Bản kiểm riêng bằng rubric khớp **12/12** đáp án, gồm **3/3** tiêu chí đủ bằng chứng để kết luận không đạt và **5/5** tiêu chí thiếu nguồn hoặc còn mâu thuẫn. Trong lượt Qwen, ReAct lấy nguồn ở cả sáu ca và thực hiện thêm 12 lượt đọc không sinh nguồn mới trước khi dừng theo giới hạn công cụ. Prompt giữ nguyên trong đợt này. Bộ pytest mặc định đạt **605** bài, 8 test PostgreSQL chuyên biệt đã đạt **8/8** ở [lần chạy riêng](../../verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql).

## Chạy lại

Từ thư mục gốc worktree, dùng môi trường Python của dự án và một thư mục đầu ra mới. Ollama dùng `127.0.0.1:11434`. Khi model cục bộ không khả dụng, runner ghi lý do và chỉ tính kết quả kiểm rubric.

```powershell
python -X utf8 run_a88_criterion_lab.py --output-dir work/a88-lab-qwen-kiem-lai
python -X utf8 run_a88_criterion_lab.py --rules-only --output-dir work/a88-lab-rules-kiem-lai
```

Mỗi lần chạy lưu manifest, báo cáo tổng hợp và một tệp JSON theo ca. Báo cáo có đề xuất đầu của Qwen, các lần thử lại nếu có, viện dẫn, lý do cổng chặn và thời gian. Kết quả chạy trước được giữ tại thư mục thực thi riêng.

## Câu trình bày với giảng viên

> Nhóm khóa trước sáu ca mô phỏng cho hai tiêu chí A.8.8. Qwen khớp 11 trên 12 tiêu chí và nhận diện đủ cả năm mục thực sự thiếu bằng chứng. Ở một ca, biên nhận báo thành công nhưng đo lại vẫn chưa có bản vá. Qwen báo đạt hai lần, cổng chặn cả hai và chuyển sang rà thủ công. Đây là kiểm chứng trên ca mô phỏng. Lượt chấm độc lập vẫn đang chờ phiếu.
