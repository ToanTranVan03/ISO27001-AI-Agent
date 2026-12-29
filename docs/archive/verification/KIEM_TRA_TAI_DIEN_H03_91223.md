# Kiểm tra tái diễn lỗi bỏ viện dẫn H03

Dùng M4 với Qwen2.5:7b thật, giữ mốc đánh giá bộ 91216 là **35/36**. Hai lượt mới khóa snapshot, rubric và digest nhãn trước khi gọi Qwen. Lỗi H03 được đếm khi đọc đủ dữ kiện bất lợi, rubric kết luận không tuân thủ, nhưng Qwen báo thiếu bằng chứng kèm mảng viện dẫn trống.

| Lượt | Số khớp cuối | Lỗi trên ca đủ dữ kiện bất lợi | Thiếu trường được giữ đúng |
| --- | --- | --- | --- |
| H03 có chủ đích, 5 ca tổng hợp | 5/5 | **0/3** | 2/2 |
| Seed 91223, 6 doanh nghiệp và 36 ca tổng hợp | 36/36 | **0/5** | 5/5 |

Ở hai ca đối chứng H03, Qwen dẫn đúng một nguồn còn có nhưng đề xuất lần lượt đạt và không tuân thủ. Rubric yêu cầu cả hai trường tuổi kết quả đào tạo và điểm, nên cổng giữ **Chưa đủ bằng chứng** ở cả hai ca. Trên bộ 36 ca, cổng giữ đúng thêm 5/5 ca nguồn mâu thuẫn. Hai lượt đo dùng đáp án thiết kế; kết quả cho biết lỗi đã biết xuất hiện bao nhiêu lần trong các ca đã thử.

[Trace năm ca H03](../../defense/m4-h03-targeted-91223.json) · [Trace các ca bất lợi và thiếu trường của bộ 36 ca](../../defense/m4-91223-citation-probe.json) · [Ca H03 gốc](../../DOI_CHIEU_M4_TRUOC_SAU_91216.md)

Ca H03 có chủ đích dùng chính hàm `run_benchmark` và rubric `abc`, với nguồn và nhãn tổng hợp riêng được truyền qua loader thử. Tái tạo bộ sinh 36 ca từ gốc repo bằng `python scripts/check_disposable.py benchmark --real-model qwen2.5:7b --companies 6 --seed 91223 --methods M4 --output work/m4-citation-rerun`.
