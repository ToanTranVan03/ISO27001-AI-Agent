# Tuần 10 — Hoàn thiện điều kiện nghiệm thu và báo cáo đồ án

- **Thời gian:** 14–20/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** chuẩn bị trước tuần; chưa ghi nhận công việc thực hiện trong tuần10.
- **Cập nhật:** 13/12/2026, giờ Việt Nam.
- **Mốc chuyển tiếp:** main `7579d32`, CI đạt; checklist **11/15 PASS (73,3%)**. AC06 chuyên gia **0/27**, A.8.8 **0/2**, tỷ lệ đồng ý để trống. Zlib1g đã CLOSED riêng; A.8.8 vẫn REWORK. [Tổng kết tuần9](TUAN_09.md).

## Kế hoạch và việc chuyển tiếp

Chỉ đánh dấu khi có bằng chứng đáp ứng điều kiện; không dùng phiếu Codex/model,
port giả hoặc vai trò thử thay nhãn chuyên gia, VM thật hay quyết định chính thức.

| Việc | Người/điều kiện cần có | Khi nào hoàn thành |
| --- | --- | --- |
| AC06: kiểm chứng ngữ nghĩa độc lập | Người có chuyên môn chấm đúng gói9 câu/27 ý, có xác nhận độc lập | Phiếu hợp lệ, đối chiếu riêng Qwen/từ khóa và giải thích bất đồng theo điều kiện AC06 |
| AC13/A.8.8: đối chiếu chuyên gia | Người chấm độc lập đúng lượt/gói/rubric đã khóa | Đủ2/2 nhãn hợp lệ dù khác Agent; tính mức đồng ý riêng và rà toàn bộ điều kiện AC13 |
| AC03: nguồn chuẩn và ánh xạ | Chủ nguồn cấp quyền sử dụng, chuyên gia rà ma trận có phiên bản | Truy được nguồn/quyền và kết quả rà; đáp ứng điều kiện AC03 |
| AC11: thực thi trên VM | Hoàn thiện WindowsPort thật; có VM cô lập, snapshot, allowlist, quyền và thao tác được duyệt | Có biên nhận trước–thực hiện–đo lại trên cùng VM, kiểm phục hồi và nghiệm thu đúng rubric |
| Xét lại A.8.8 REWORK | IT/ATTT cung cấp chính sách/lịch sử quét cùng phạm vi; hồ sơ vá VM có phê duyệt | Đủ nguồn khắc phục thiếu hụt và người có quyền lưu kết luận mới |
| SoA đợt chính | Chủ nguồn vận hành, người đánh giá và phụ trách ISMS | Nguồn gốc → thẩm định có viện dẫn → quyết định áp dụng → dòng SoA xuất truy ngược được |
| Diễn tập bảo vệ | Toàn yêu cầu mở lại và tự bấm giờ lời nói cùng thao tác | Có thời lượng thực đo, ghi đoạn vướng và điều chỉnh nếu cần; hiện vẫn hoãn |

## Theo dõi công việc tuần 10

- [ ] Nhận và kiểm phiếu chuyên gia AC06.
- [ ] Nhận và kiểm hai nhãn độc lập A.8.8; rà điều kiện AC13.
- [ ] Bổ sung quyền nguồn ISO và bản rà ánh xạ AC03.
- [ ] Hoàn thiện port và nghiệm thu AC11 khi có lab được duyệt.
- [ ] Bổ sung nguồn để người có quyền xét lại A.8.8 REWORK.
- [ ] Hoàn tất hồ sơ vận hành/thẩm định/quyết định SoA đúng vai trò.
- [ ] Diễn tập khi Toàn yêu cầu; giữ trống thời lượng đến khi có số đo thật.
- [ ] Hoàn thiện báo cáo và bộ source nộp theo bằng chứng cuối cùng, ghi rõ giới hạn.

## Việc đã làm và kết quả

Chưa có kết quả thuộc ngày14–20/12. Việc tạo trước file này ngày13/12 ghi ở
tuần9; không tính là công việc đã thực hiện trong tuần10.

## Minh chứng chuyển tiếp

- [Checklist AC01–AC15](../docs/ACCEPTANCE.md).
- [Bắt đầu bảo vệ](../docs/defense/start.html) · [Khởi động,5/10 phút và dự phòng](../docs/BAN_GIAO_BAO_VE_1213.md).
- [Demo A.8.8 mới và hash](../docs/a8-results/a88-defense-recovery-1213.json) · [Zlib1g CLOSED](../docs/ZLIB1G_CLOSED_1213.md).
- [AC06](../docs/CHAM_DOC_LAP_AC06.md) · [A.8.8 độc lập](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) · [AC03](../docs/AC03_NGUON_CONG_KHAI_1211.md) · [AC11](../docs/AC11_KIEM_THU_TRUOC_VM_1213.md).

## Đồng bộ GitHub

Chưa có lượt push thuộc tuần10. Việc tạo file trước tuần ngày13/12 thuộc dòng
đồng bộ của tuần9. Sau này gộp cùng ngày/cùng nhánh thành một dòng; giữ phiếu,
thông tin truy cập và bằng chứng riêng ngoài Git.
