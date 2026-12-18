# Tuần 10 — Hoàn thiện điều kiện nghiệm thu và báo cáo đồ án

- **Thời gian:** 14–20/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** đang thực hiện. Checklist giữ 11/15 PASS.
- **Cập nhật:** 14/12/2026, giờ Việt Nam.
- **Mốc chuyển tiếp:** main `7579d32`, CI đạt; checklist **11/15 PASS (73,3%)**. AC06 chuyên gia **0/27**, A.8.8 **0/2**, tỷ lệ đồng ý để trống. Zlib1g đã CLOSED riêng; A.8.8 vẫn REWORK. [Tổng kết tuần 9](TUAN_09.md).

## Kế hoạch và việc chuyển tiếp

Chỉ đánh dấu khi có bằng chứng đáp ứng điều kiện; không dùng phiếu Codex/model,
port giả hoặc vai trò thử thay nhãn chuyên gia, VM thật hay quyết định chính thức.

| Việc | Người/điều kiện cần có | Khi nào hoàn thành |
| --- | --- | --- |
| AC06: kiểm chứng ngữ nghĩa độc lập | Người có chuyên môn chấm đúng gói 9 câu/27 ý, có xác nhận độc lập | Phiếu hợp lệ, đối chiếu riêng Qwen/từ khóa và giải thích bất đồng theo điều kiện AC06 |
| AC13/A.8.8: đối chiếu chuyên gia | Người chấm độc lập đúng lượt/gói/rubric đã khóa | Đủ 2/2 nhãn hợp lệ dù khác Agent; tính mức đồng ý riêng và rà toàn bộ điều kiện AC13 |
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

| Công việc | Kết quả |
| --- | --- |
| [AC11 trước VM](../docs/AC11_HUONG_DAN_QUAN_LY_LAB.md) | Tích hợp PowerShell Direct, mặc định khóa. Mô phỏng trên Edge kiểm 12 tình huống bất thường và phục hồi từ 300 về 900 giây. Chưa thử trên VM thật. |
| [Giao diện và phân quyền](../docs/TONG_KIEM_DINH_TUAN_10.html) | Sửa lỗi đọc danh sách doanh nghiệp sau nhập, chỉ thử lại GET một lần. Từ 4/5 lên 5/5 nhóm vai trò, dữ liệu khớp sau khi mở lại API. |
| Kiểm tra bàn giao | Chạy demo từ bản cài sạch. Mở 56/56 hồ sơ control, kiểm 30 ca A.6.3, OCR và ánh xạ. Cả 122 thao tác API đều từ chối danh tính sai. |
| Phiếu [AC06](../receive_ac06.py) và [A.8.8](../prepare_a88_criterion_handoff.py) | Kiểm hash hai ZIP, Excel khớp CSV 27/27 và 2/2 dòng. Bổ sung macro-F1, thời gian, phân biệt thiếu snapshot với thiếu viện dẫn và loại giờ nộp tương lai. Phiếu thử A.8.8 khớp 1/2. |
| [Demo A.8.8](../docs/BAN_GIAO_BAO_VE_1213.md) | Khôi phục cổng 8002, mở lại đúng lượt trên Edge. Lượt thử mới có 3 phản hồi Qwen, cập nhật ứng dụng mẫu trên Linux 1.0.0 → 1.1.0. PDF, Excel và JSON cùng ghi **REWORK**. |
| Truy nguồn trên Edge | Kiểm 3/3 ca Đạt, Không đạt và Chưa đủ bằng chứng. Bổ sung nút mở nguồn khi thiếu trường đo. Sau tải lại, hash bản gốc và viện dẫn PostgreSQL đều khớp. |
| [ReAct và VERIFY](../docs/EXPERIMENT.md) | Tái hiện R07 dừng sớm và R09 bỏ sót nguồn mâu thuẫn. Sửa VERIFY để phát hiện cả nguồn đọc lỗi hoặc chỉ đọc được một phần. |
| [Đối chứng](../docs/a8-results/doi-chung-1214.json) | 15 ca × 3 lần, hai bản ReAct có chỉ mục cùng khớp 45/45, số lần gọi Qwen giảm 135 → 111. Với 8 ca mới × 3 lần, mức khớp tăng 18/24 → 24/24, Macro-F1 tăng 0,7778 → 1. |
| [Hồi quy và báo cáo](../docs/defense/experiment-results.html) | Đồng bộ HTML và SHA-256, kiểm đủ 6 trang ngoại tuyến. Sửa mốc giờ dữ liệu thử A.7.2, kiểm hai bản trùng giờ phải giữ Chưa đủ bằng chứng. |

**Kiểm thử cuối ngày:** 1.997 bài Python đạt. 8 bài PostgreSQL bỏ qua ở lượt mặc định đã chạy riêng đạt 8/8. JavaScript 46/46, lint, build, Ruff và mypy đạt.

**Giới hạn:** Kết quả đối chứng tính theo đáp án thiết kế. Tuyến tính cũng khớp 24/24 và nhanh hơn khi có sẵn nguồn. Chưa kiểm mọi tổ hợp nút và vai trò. Checklist giữ **11/15 PASS**, chuyên gia AC06 **0/27**, A.8.8 **0/2**.

## Minh chứng chuyển tiếp

- [Checklist AC01–AC15](../docs/ACCEPTANCE.md).
- [Bắt đầu bảo vệ](../docs/defense/start.html) · [Khởi động, 5/10 phút và dự phòng](../docs/BAN_GIAO_BAO_VE_1213.md).
- [Demo A.8.8 ngày 13/12 và hash](../docs/a8-results/a88-defense-recovery-1213.json) · [Zlib1g CLOSED](../docs/ZLIB1G_CLOSED_1213.md).
- [AC06](../docs/CHAM_DOC_LAP_AC06.md) · [A.8.8 độc lập](../docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) · [AC03](../docs/AC03_NGUON_CONG_KHAI_1211.md) · [AC11](../docs/AC11_KIEM_THU_TRUOC_VM_1213.md).

## Đồng bộ GitHub

- **14/12 · main** — [10 commit kỹ thuật và tài liệu](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/c41a01e...543e2b6) về AC11, kiểm định, demo và đối chứng ReAct. [CI tại 543e2b6 đạt cả 3 job](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49309393035).

## 18/12 ? T?ch h?p ch?n l?c ??ng g?p c?a Khoa

Gi? ba commit ?? ki?m. B? sung ??c SARIF A.8.28 theo h?p ??ng ngu?n main, gi? ph?t hi?n high/critical v? vi?n d?n t?p g?c. 6 ca m?i v? 121 b?i li?n quan ??t; to?n b? Python tr??c s?a vi?n d?n ??t 2008, b? qua 8 PostgreSQL. JavaScript/lint/build v? Ruff/mypy ??t. Demo 8002 kh?i ??ng ???c. [Ph?m vi v? ph?n ch?a ki?m](../docs/KHOA_TUAN9_TUAN10_TICH_HOP.md). Ch?a thay checklist ho?c k?t qu? nghi?n c?u.

### 18/12 ? Ho?n t?t ki?m b? sung hai nh?nh Khoa

SARIF qua Edge/Qwen ??t 7/7 ca; Git v? GitHub Actions qua Edge ??t 6/6 ca d? li?u th?. Gi? ri?ng commit/review/ph? duy?t v? CI/tu?n th?. A.8.8 ch?y l?i 1.0.0 ? 1.1.0, v?n REWORK, xu?t ?? PDF/Excel/JSON. S?a gi? artifact v? l?i ??c SARIF sai c?u tr?c. Python 2017 ??t, PostgreSQL ri?ng 8/8, JavaScript/lint/build/Ruff/mypy ??t. Gi? l?i thi?u RAM ban ??u, ch?y l?i tu?n t? ??t. [B?o c?o v? l?nh t?i l?p](../docs/KHOA_TUAN9_TUAN10_TICH_HOP.md). Checklist gi? 11/15.

### 18/12 ? C?ng c? GitHub ch? ??c

?? n?i hai c?ng c? Git/Actions v?o ReAct, kh?a ??t v? SHA t? server, gi? snapshot/hash v? file g?c. Ba control A.8.25/A.8.28/A.8.32 ch?y Edge v?i Qwen th?t, 12 HTTP 200 Ollama, ??u Ch?a ?? b?ng ch?ng. Actions c? ngu?n th?c; endpoint commit b? 429 n?n ch?a ch?t ??c commit/PR/review tr?c ti?p. S?a VERIFY tr?nh suy thu ngu?n th?t b?i th?nh vi ph?m v? s?a b??c nghi?m thu bi?n b?n GitHub. [B?o c?o, k?ch b?n v? l?nh](../docs/GITHUB_READONLY_ACCEPTANCE.md). Kh?ng ??i checklist ho?c benchmark.

### 18/12 ? Ch?t 429 v? snapshot GitHub

Ph?n bi?t 429 t?m th?i (Remaining 51/60) v?i quota ch?nh; th?m cache/hash/ETag, ch?ng g?i tr?ng v? cooldown/backoff. Edge/Qwen ch?y ba control, 12 HTTP 200 Ollama; t?i 1/1 snapshot c? s?n kh?p hash, reload/quy?n truy c?p v? 3 ca snapshot sai c?u tr?c ??t. ??i chi?u PDF/Excel/JSON v? byte g?c kh?p. Commit/PR/review th?t c?n b? 429, kh?ng kh?ng ??nh kh?ng c? PR. [K?t qu?, gi?i h?n v? l?nh](../docs/GITHUB_READONLY_ACCEPTANCE.md). Gi? checklist 11/15 v? ?? xu?t ??ng b?ng ch?c n?ng khi CI ??t.
