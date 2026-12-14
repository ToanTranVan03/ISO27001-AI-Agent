# Tuần 10 — Hoàn thiện điều kiện nghiệm thu và báo cáo đồ án

- **Thời gian:** 14–20/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** đang thực hiện. Checklist giữ 11/15 PASS.
- **Cập nhật:** 14/12/2026, giờ Việt Nam.
- **Mốc chuyển tiếp:** main `7579d32`, CI đạt; checklist **11/15 PASS (73,3%)**. AC06 chuyên gia **0/27**, A.8.8 **0/2**, tỷ lệ đồng ý để trống. Zlib1g đã CLOSED riêng; A.8.8 vẫn REWORK. [Tổng kết tuần9](TUAN_09.md).

## Kế hoạch và việc chuyển tiếp

Chỉ đánh dấu khi có bằng chứng đáp ứng điều kiện; không dùng phiếu Codex/model,
port giả hoặc vai trò thử thay nhãn chuyên gia, VM thật hay quyết định chính thức.

| Việc | Người/điều kiện cần có | Khi nào hoàn thành |
| --- | --- | --- |
| AC06: kiểm chứng ngữ nghĩa độc lập | Người có chuyên môn chấm đúng gói9 câu/27 ý, có xác nhận độc lập | Phiếu hợp lệ, đối chiếu riêng Qwen/từ khóa và giải thích bất đồng theo điều kiện AC06 |
| AC13/A.8.8: đối chiếu chuyên gia | Người chấm độc lập đúng lượt/gói/rubric đã khóa | Đủ2/2 nhãn hợp lệ dù khác Agent; tính mức đồng ý riêng và rà toàn bộ điều kiện AC13 |
| AC03: nguồn chuẩn và ánh xạ | Chủ nguồn cấp quyền sử dụng, chuyên gia rà ma trận có phiên bản | Truy được nguồn/quyền và kết quả rà; đáp ứng điều kiện AC03 |
| AC11: thực thi trên VM | Kiểm chứng PowerShell Direct trên máy khách thật khi có VM cô lập, snapshot, allowlist, quyền và thao tác được duyệt | Có biên nhận trước–thực hiện–đo lại trên cùng VM, kiểm phục hồi và nghiệm thu đúng rubric |
| Xét lại A.8.8 REWORK | IT/ATTT cung cấp chính sách/lịch sử quét cùng phạm vi; hồ sơ vá VM có phê duyệt | Đủ nguồn khắc phục thiếu hụt và người có quyền lưu kết luận mới |
| SoA đợt chính | Chủ nguồn vận hành, người đánh giá và phụ trách ISMS | Nguồn gốc → thẩm định có viện dẫn → quyết định áp dụng → dòng SoA xuất truy ngược được |
| Diễn tập bảo vệ | Toàn yêu cầu mở lại và tự bấm giờ lời nói cùng thao tác | Có thời lượng thực đo, ghi đoạn vướng và điều chỉnh nếu cần; hiện vẫn hoãn |

## Theo dõi công việc tuần 10

- [ ] Nhận và kiểm phiếu chuyên gia AC06.
- [ ] Nhận và kiểm hai nhãn độc lập A.8.8; rà điều kiện AC13.
- [ ] Bổ sung quyền nguồn ISO và bản rà ánh xạ AC03.
- [ ] Nghiệm thu port AC11 trên máy khách thật khi có lab được duyệt.
- [ ] Bổ sung nguồn để người có quyền xét lại A.8.8 REWORK.
- [ ] Hoàn tất hồ sơ vận hành/thẩm định/quyết định SoA đúng vai trò.
- [ ] Diễn tập khi Toàn yêu cầu; giữ trống thời lượng đến khi có số đo thật.
- [ ] Hoàn thiện báo cáo và bộ source nộp theo bằng chứng cuối cùng, ghi rõ giới hạn.

## Việc đã làm và kết quả

### Thứ Hai · 14/12

| Công việc | Kết quả và giới hạn |
| --- | --- |
| [AC11 trước VM](../docs/AC11_HUONG_DAN_QUAN_LY_LAB.md) | Nối PowerShell Direct theo cấu hình server, mặc định khóa. Edge với port thử đo 900 → 300 → 900 giây và kiểm 12 tình huống bất thường. Chưa chạy VM thật. |
| Nghiệm thu đa vai trò | Khắc phục lỗi kết nối khi bộ kiểm thử đọc danh sách doanh nghiệp sau nhập. Chỉ thử lại GET một lần. Lượt đầu 4/5 nhóm, lượt sau 5/5, dữ liệu khớp sau khởi động lại API. |
| [Kiểm định và bàn giao](../docs/TONG_KIEM_DINH_TUAN_10.html) | Mở 56/56 control, kiểm 30 ca A.6.3 tổng hợp, OCR, ánh xạ và 122 thao tác API từ chối danh tính sai. Chạy demo từ source sạch. Python 1.990 đạt, 8 bài bỏ qua chạy riêng đạt 8/8 PostgreSQL. JavaScript 45/45, lint, build, Ruff và mypy đạt. |
| Kiểm định độc lập AC06 và AC13 | Kiểm hash hai ZIP, Excel trống khớp CSV 27/27 và 2/2 dòng. [AC06](../receive_ac06.py) bổ sung macro-F1, thời gian và tách thiếu snapshot với chưa viện dẫn. [A.8.8](../prepare_a88_criterion_handoff.py) loại dòng ghi giờ nộp tương lai. 43 kiểm thử liên quan đạt, toàn bộ Python 1.993 đạt và 8 bỏ qua. Phiếu thử A.8.8 khớp 1/2. Chuyên gia vẫn 0/27 và 0/2. |
| [Demo A.8.8 và đối chứng](../docs/EXPERIMENT.md) | Khởi động lại 8002, kiểm Edge, PDF/Excel/JSON. Linux 1.0.0 → 1.1.0, vẫn REWORK. VERIFY kiểm cả nguồn đọc lỗi hoặc thiếu. Hai bản có chỉ mục cùng khớp 45/45, bộ mới 18/24 → 24/24 theo đáp án thiết kế. Python 1.997 đạt, 8 bỏ qua chạy riêng PostgreSQL 8/8, JavaScript 46/46. |
| Truy nguồn sau tải lại | Edge kiểm riêng ba ca A.8.8 tổng hợp (Đạt, Không đạt, Chưa đủ bằng chứng). Khi cả hai trường đo đều thiếu, báo cáo nay cho mở nguồn đã đọc mà không biến thành viện dẫn xác nhận. Kiểm lại hash bản gốc và viện dẫn PostgreSQL 3/3 trên DB tạm. |
| Hồi quy bàn giao | Đồng bộ HTML và hash sau khi cập nhật báo cáo. Tách hai mốc thời gian của bộ thử A.7.2, kiểm thêm trường hợp trùng giờ phải giữ Chưa đủ bằng chứng. Không đổi luật. |

Chưa kiểm mọi nút theo mọi vai trò. Không đổi trạng thái chuyên gia, SoA, REWORK hay AC11.

## Minh chứng chuyển tiếp

- [Checklist AC01–AC15](../docs/ACCEPTANCE.md).
- [Bắt đầu bảo vệ](../docs/defense/start.html) · [Khởi động,5/10 phút và dự phòng](../docs/BAN_GIAO_BAO_VE_1213.md).
- [Demo A.8.8 mới và hash](../docs/a8-results/a88-defense-recovery-1213.json) · [Zlib1g CLOSED](../docs/ZLIB1G_CLOSED_1213.md).
- [AC06](../docs/CHAM_DOC_LAP_AC06.md) · [A.8.8 độc lập](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) · [AC03](../docs/AC03_NGUON_CONG_KHAI_1211.md) · [AC11](../docs/AC11_KIEM_THU_TRUOC_VM_1213.md).

## Đồng bộ GitHub

- **14/12 · main** — [AC11](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/9a36e8f), [kiểm đa vai trò](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/ba02ae1), báo cáo, kiểm định độc lập, [demo](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/1d44dd4) và [VERIFY](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/3adebfe). [Theo dõi CI](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions?query=branch%3Amain).
