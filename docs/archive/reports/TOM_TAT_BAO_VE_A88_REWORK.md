# Một trang bảo vệ · A.8.8 và A.8.16

[Demo 6 phút](HO_SO_BAO_VE_A8.md#kịch-bản-demo-6-phút) · [Hồ sơ nguồn của đợt lab](../verification/NGHIEM_THU_REACT_A88_LINUX.md#bàn-giao-xác-minh-nghiệp-vụ)

| Điều cần chứng minh | Kết quả đã lưu |
| --- | --- |
| Công cụ đã làm gì? | Sau duyệt, ứng dụng mẫu `iso-demo-inventory` lên **1.0.0 → 1.1.0** trên cùng đích Linux. [Biên nhận](../../../work/a88-approved-receipt-2911.json) |
| Agent dùng phép đo ra sao? | Qwen2.5:7b ở lần đo 1.0.0 đề xuất **giữ việc mở**. Với phép đo 1.1.0 từ biên nhận đã duyệt, Qwen đề xuất **REQUEST_REVIEW** và viện dẫn đúng nguồn. Cổng chấp nhận đề xuất chuyển chuyên viên xem xét tiêu chí phiên bản mẫu. [Nhật ký 1.0.0](../../../work/a88-react-v3-live-2911.json) · [Nhật ký 1.1.0](../../../work/a88-approved-after-2911.json) |
| Vì sao vẫn REWORK? | Tú ghi **Cải thiện một phần**. Hồ sơ còn thiếu lịch sử quét lỗ hổng định kỳ và bằng chứng vá hệ điều hành. [PDF](../../../work/a88-bao-cao-sau-xac-minh-2911.pdf) · [Excel](../../../work/a88-bao-cao-sau-xac-minh-2911.xlsx) |
| Biết Agent sai bằng cách nào? | Ở hai lượt của cùng một ca A.8.16, kết luận Qwen trái rubric. Hệ thống chặn cả hai, để trống kết luận và lưu lỗi `RubricConclusionMismatch`. [Bảng truy vết](../verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |

- **Lịch sử:** 214/216 lượt trên 108 ca khớp đáp án thiết kế. Mốc 206/216 thiếu định danh bản model. [Bảng từng lượt](../../a8-results/replay-2811-before-after.csv)
- **Đối chiếu AI:** Luật–Qwen 4/4. Codex–Qwen và Codex–luật cùng 4/4 trên bốn ca A.8.8, với điều kiện Codex đã xem kết quả máy.
- **Chấm độc lập:** 0/4 ca có nhãn hợp lệ theo hồ sơ hiện có, tỷ lệ để trống.

**Còn chờ:** Toàn thu kết quả kỳ **06/12/2026, 19:15 giờ Việt Nam** trên đúng container và phạm vi đã xác nhận, dùng danh mục cảnh báo mô phỏng. Lượt cách mốc đầu khoảng 5 phút là kiểm thử chạy lại. Ca vá OS chờ mã VM, mã bản vá và phiếu duyệt. [Lệnh kiểm kê và phiếu VM](../development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)

**Kiểm lại trong đợt chốt:** Đọc hồ sơ qua FastAPI/PostgreSQL, xác nhận REWORK và một kết luận partial. Đã mở biên nhận, nhật ký CLI, truy vết A.8.16, PDF (3 trang) và Excel (9 sheet). API 8001 phản hồi, Docker có container lab và PostgreSQL, Ollama có Qwen2.5:7b. Đường dự phòng được tập theo các tệp đã lưu. Bước chạy công cụ, gọi Qwen và thao tác Edge dùng minh chứng lịch sử.
