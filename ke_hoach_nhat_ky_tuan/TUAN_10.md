# Tuần 10 — Hoàn thiện điều kiện nghiệm thu và báo cáo đồ án

- **Thời gian:** 14–20/12/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** đang thực hiện. Checklist giữ 11/15 PASS.
- **Cập nhật:** 20/12/2026, giờ Việt Nam.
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
| [AC11 trước VM](../docs/archive/AC11_HUONG_DAN_QUAN_LY_LAB.md) | Tích hợp PowerShell Direct, mặc định khóa. Mô phỏng trên Edge kiểm 12 tình huống bất thường và phục hồi từ 300 về 900 giây. Chưa thử trên VM thật. |
| [Giao diện và phân quyền](../docs/TONG_KIEM_DINH_TUAN_10.html) | Sửa lỗi đọc danh sách doanh nghiệp sau nhập, chỉ thử lại GET một lần. Từ 4/5 lên 5/5 nhóm vai trò, dữ liệu khớp sau khi mở lại API. |
| Kiểm tra bàn giao | Chạy demo từ bản cài sạch. Mở 56/56 hồ sơ control, kiểm 30 ca A.6.3, OCR và ánh xạ. Cả 122 thao tác API đều từ chối danh tính sai. |
| Phiếu [AC06](../receive_ac06.py) và [A.8.8](../prepare_a88_criterion_handoff.py) | Kiểm hash hai ZIP, Excel khớp CSV 27/27 và 2/2 dòng. Bổ sung macro-F1, thời gian, phân biệt thiếu snapshot với thiếu viện dẫn và loại giờ nộp tương lai. Phiếu thử A.8.8 khớp 1/2. |
| [Demo A.8.8](../docs/archive/BAN_GIAO_BAO_VE_1213.md) | Khôi phục cổng 8002, mở lại đúng lượt trên Edge. Lượt thử mới có 3 phản hồi Qwen, cập nhật ứng dụng mẫu trên Linux 1.0.0 → 1.1.0. PDF, Excel và JSON cùng ghi **REWORK**. |
| Truy nguồn trên Edge | Kiểm 3/3 ca Đạt, Không đạt và Chưa đủ bằng chứng. Bổ sung nút mở nguồn khi thiếu trường đo. Sau tải lại, hash bản gốc và viện dẫn PostgreSQL đều khớp. |
| [ReAct và VERIFY](../docs/EXPERIMENT.md) | Tái hiện R07 dừng sớm và R09 bỏ sót nguồn mâu thuẫn. Sửa VERIFY để phát hiện cả nguồn đọc lỗi hoặc chỉ đọc được một phần. |
| [Đối chứng](../docs/a8-results/doi-chung-1214.json) | 15 ca × 3 lần, hai bản ReAct có chỉ mục cùng khớp 45/45, số lần gọi Qwen giảm 135 → 111. Với 8 ca mới × 3 lần, mức khớp tăng 18/24 → 24/24, Macro-F1 tăng 0,7778 → 1. |
| [Hồi quy và báo cáo](../docs/defense/experiment-results.html) | Đồng bộ HTML và SHA-256, kiểm đủ 6 trang ngoại tuyến. Sửa mốc giờ dữ liệu thử A.7.2, kiểm hai bản trùng giờ phải giữ Chưa đủ bằng chứng. |

**Kiểm thử cuối ngày:** 1.997 bài Python đạt. 8 bài PostgreSQL bỏ qua ở lượt mặc định đã chạy riêng đạt 8/8. JavaScript 46/46, lint, build, Ruff và mypy đạt.

**Giới hạn:** Kết quả đối chứng tính theo đáp án thiết kế. Tuyến tính cũng khớp 24/24 và nhanh hơn khi có sẵn nguồn. Chưa kiểm mọi tổ hợp nút và vai trò. Checklist giữ **11/15 PASS**, chuyên gia AC06 **0/27**, A.8.8 **0/2**.

## Minh chứng chuyển tiếp

- [Checklist AC01–AC15](../docs/ACCEPTANCE.md).
- [Bắt đầu bảo vệ](../docs/defense/start.html) · [Khởi động, 5/10 phút và dự phòng](../docs/archive/BAN_GIAO_BAO_VE_1213.md).
- [Demo A.8.8 ngày 13/12 và hash](../docs/a8-results/a88-defense-recovery-1213.json) · [Zlib1g CLOSED](../docs/archive/ZLIB1G_CLOSED_1213.md).
- [AC06](../docs/archive/CHAM_DOC_LAP_AC06.md) · [A.8.8 độc lập](../docs/archive/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) · [AC03](../docs/archive/AC03_NGUON_CONG_KHAI_1211.md) · [AC11](../docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md).

## Thứ Sáu · 18/12 — Tích hợp, nghiệm thu và dọn dung lượng

| Công việc | Kết quả |
| --- | --- |
| [Đóng góp của Lê Đăng Khoa](../docs/KHOA_TUAN9_TUAN10_TICH_HOP.md) | Tích hợp chọn lọc từ KhoaTuan9/KhoaTuan10, giữ kiến trúc main. SARIF A.8.28 qua Edge/Qwen khớp 7/7 ca thiết kế; Git/CI qua Edge khớp 6/6 ca với mô hình thử `MOCK_TEST_ONLY`. Phân biệt commit, review, phê duyệt và kết quả CI. |
| Hồi quy sau tích hợp | Sửa đọc SARIF sai cấu trúc và giữ artifact. Python 2.017 đạt, PostgreSQL riêng 8/8; JavaScript, lint/build, Ruff/mypy đạt theo báo cáo. Giữ log lỗi thiếu RAM ban đầu; lượt chạy lại tuần tự đạt. |
| Demo A.8.8 | Qwen thật chạy lại chu trình ứng dụng mẫu 1.0.0 → 1.1.0, có PDF/Excel/JSON; kết luận vẫn **REWORK**. Giữ nguyên hồ sơ zlib1g đã CLOSED. |
| [GitHub chỉ đọc và giới hạn API](../docs/archive/GITHUB_READONLY_ACCEPTANCE.md) | Hai công cụ Git/Actions được giới hạn theo đợt và SHA phía server. Có cache, ETag, chống gọi trùng và thời gian chờ theo giới hạn GitHub. Ba ca A.8.25/A.8.28/A.8.32 dùng Qwen thật, tổng 12 phản hồi Ollama HTTP 200; đều **Chưa đủ bằng chứng**. |
| Snapshot trên Edge | Tải 1/1 snapshot có sẵn khớp SHA-256; kiểm tải lại trang, quyền truy cập và 3 ca sai cấu trúc. JSON/PDF/Excel khớp nguồn và hash; giữ trace gốc. |
| Dọn dung lượng | Project giảm **10,62 → 5,90 GiB**; xóa khoảng **4,73 GiB** tệp tạm, môi trường cài thử và bản sao trùng đã kiểm. Đối chiếu SHA-256 của **81.025 tệp giữ lại**, không lệch. Giữ môi trường chính, minh chứng nghiên cứu, Docker/Ollama và dữ liệu vận hành. Một số mục bị từ chối quyền được giữ nguyên. Báo cáo riêng tại `work/storage-audit-20261218/index.html`, không đưa dữ liệu kiểm kê riêng lên Git. |
| Kiểm lại sau dọn | **22/22** bài GitHub liên quan đạt; hash snapshot và bản xuất khớp. Dùng lại minh chứng Qwen/Edge đã lưu, không chạy benchmark mới hoặc khôi phục thư mục đã dọn. Sửa dấu tiếng Việt trong báo cáo GitHub và nhật ký. |

**Giới hạn:** API commit vẫn trả HTTP 429 dù còn 59/60 quota; chưa xác nhận đọc trực tiếp commit/PR/review thành công và không suy diễn repository không có PR/review. Giữ nguyên lỗi ban đầu và thời gian chờ, không vượt giới hạn API. Các ca mô phỏng và kiểm thử giao diện không thay nhãn chuyên gia hoặc chứng minh tuân thủ đầy đủ ISO.

**Trạng thái:** Checklist **11/15 PASS**; chuyên gia AC06 **0/27**, A.8.8 **0/2**. AC03/AC11 và hồ sơ vận hành còn chờ điều kiện tương ứng. Tiếp tục hoãn diễn tập bấm giờ; đề xuất đóng băng chức năng để chuẩn bị bảo vệ.

## Chủ Nhật · 20/12 — Hỗ trợ chấm mù và bàn giao

| Công việc | Kết quả |
| --- | --- |
| [CLI chấm mù](../docs/HUONG_DAN_CLI_CHAM_MU.md) | Tích hợp chọn lọc từ KhoaTuan10 `3b40564`. Người thật nhập 27 ý AC06 hoặc 2 tiêu chí A.8.8; kiểm ZIP/manifest/rubric, lưu từng ý, xem/sửa trước chốt, tiếp tục đúng người và không ghi đè CSV. Giữ Excel làm phương án thay thế. |
| Kiểm thử | **2.066 Python đạt**, 8 PostgreSQL bỏ qua ở lệnh mặc định; DB cô lập riêng **8/8**, nhóm CLI **27/27**. Ruff/mypy đạt. Không sửa frontend, không chạy lại benchmark hoặc gọi model. |
| Tiếp nhận phiếu thử | AC06 nhận **27/27**, nhập lại thêm **0**; A.8.8 nhận **2/2**, cố ý đồng ý **1/2**. Xuất JSON/HTML truy nguồn; hai ZIP không đổi hash. Phiếu thử/nháp giữ ngoài Git, không cộng vào nhãn chuyên gia. |
| [Báo cáo đóng góp của Khoa](../docs/KHOA_TUAN9_TUAN10_TICH_HOP.md) | Sửa các đoạn mất dấu, phân biệt lịch sử và kết quả hiện tại; ghi đúng phần đã lấy, đã cải tiến và phần hoãn. Không đổi số liệu nghiên cứu. |
| [Nghiệm thu ABC](../docs/archive/ABC_NGHIEM_THU_NGHIEP_VU_1220.md) | Tạo doanh nghiệp mô phỏng 150 nhân viên, tám phòng ban; chạy Edge/Qwen và mở lại đủ 56 control, khớp thiết kế 56/56 trong phạm vi mẫu. Không đồng nghĩa kiểm toán đủ ISO. Một phần khai báo và sự kiện vai trò dùng API. |
| Khắc phục và nguồn | Sáu chu trình thử; A.6.3/A.7.2 đóng hành động, ba ca A.6.5/A.8.28/A.8.32 còn thiếu căn cứ phiên bản. Sửa A.8.13 mất tên tệp khi khử trùng cùng bytes, chạy lại khôi phục và đóng riêng hành động lab. A.8.8 cập nhật Linux 1.0.0 → 1.1.0, đo lại và giữ REWORK. |
| Lỗi và hồi quy | Bổ sung lựa chọn dữ liệu mô phỏng; sửa chỉ mục nhóm 0 nguồn, giữ liên kết tệp cùng hash khác tên và phân biệt hết công cụ với hết ngân sách. **2.082 Python đạt**, PostgreSQL riêng **8/8**, JavaScript **46/46**, lint/build/Ruff/mypy và toàn vẹn bàn giao đạt. Giữ lỗi đầu; một bài CI cần đồng bộ hợp đồng chỉ mục mới, đã sửa riêng. |
| Bàn giao | Có HTML, Excel 56 dòng, PDF mẫu, ảnh và video nghiệm thu **7:48,20** chưa có voice; 896 tệp nguồn còn khớp hash. Phỏng vấn/đào tạo và OCR qua Edge/DB thử đạt. Giữ video bảo vệ cũ; không nâng chuyên gia hoặc AC. |
| [Chốt phần bị gián đoạn](../docs/archive/ABC_BAN_GIAO_CUOI_1220.md) | Xác nhận CI `4f6a1ca` đạt. Rà 56 báo cáo: Qwen chọn công cụ 56/56, luật phân loại 56/56, không coi là độ đúng thực tế 100%. Sửa ba viện dẫn SARIF vào cây dẫn xuất; 133 hồi quy đạt, phát lại cùng nguồn không đổi nhãn. |
| Video và phụ đề | Phát/reload trên Edge, kiểm đầu–giữa–cuối và 25 khung; hash video không đổi. Thêm lời dự kiến và **39 đoạn SRT/VTT**. Ghi rõ clip chưa chứa đủ phỏng vấn, OCR và cập nhật Linux; không tạo voice hoặc số đo diễn tập. |

**Giữ nguyên:** 11/15 PASS; AC06 chuyên gia 0/27, A.8.8 chuyên gia 0/2.
Container PostgreSQL thử tự dọn; giữ các dịch vụ có sẵn và hồ sơ zlib1g CLOSED.
Tiếp tục hoãn diễn tập; kiểm thoát tiến trình không thay nghiệm thu mất điện vật lý.

## Đồng bộ GitHub

- **14/12 · main:** [10 commit](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/c41a01e...543e2b6) về AC11, demo và đối chứng ReAct; [CI đạt 3 job](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/49309393035).
- **18/12 · main:** Đồng bộ chọn lọc đóng góp của Khoa, SARIF/Git/CI, nghiệm thu GitHub và tài liệu; [các thay đổi đến 5494ad7](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/543e2b6...5494ad7), [CI tại 5494ad7 đạt Ubuntu, Windows và integration](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50315191945). Bổ sung nhật ký trong cùng ngày; phiếu, log thô và dữ liệu riêng giữ ngoài Git.
- **20/12 · main:** Đồng bộ CLI chấm mù và nghiệm thu ABC, sửa nguồn/ReAct, tài liệu và nhật ký trong cùng ngày; [các commit mới](https://github.com/ToanTranVan03/ISO27001-AI-Agent/compare/de167b9...main), [CI sửa ReAct đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50633873346). Phiếu, video và dữ liệu thử giữ ngoài Git; đối chiếu CI theo đúng SHA mỗi bản bàn giao.
