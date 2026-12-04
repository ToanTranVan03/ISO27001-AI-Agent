# Tuần 7 — Từ đánh giá đến khắc phục và xác minh

- **Thời gian:** 23/11/2026–29/11/2026 (thứ Hai–Chủ nhật).
- **Trạng thái:** Đã tổng kết tuần. Các hạng mục còn chờ được chuyển sang tuần 8.
- **Cập nhật:** 29/11/2026.

## Mục tiêu và kế hoạch

Giữ phạm vi **56 control** của đồ án (8 A.6 con người, 14 A.7 vật lý, 34 A.8 công nghệ), trong đó **18 A.8** được thực nghiệm sâu. Tập trung trình bày chuỗi **đọc bằng chứng → chỉ ra điểm chưa đạt → duyệt và giao việc → thực hiện → đo lại → thẩm định → xuất báo cáo**. Làm rõ bước nào do Agent, công cụ lab, nhân viên và chuyên viên thực hiện.

## Công việc chuyển tiếp từ tuần 6

- Bổ sung nguồn thực tế cho 37 control còn thiếu và thay nguồn A.6.2 theo mốc bàn giao. Cập nhật số liệu khi rà lại đợt chính. [Nhật ký tuần 6](TUAN_06.md)
- Xác nhận rubric, phạm vi và nguồn. Chuẩn bị tập kiểm định mới, thu nhãn độc lập và hoàn tất thẩm định, quyết định áp dụng, phê duyệt SoA.

## Nhật ký công việc chính

| Ngày | Công việc và kết quả |
|---|---|
| 25/11 | Rà liên kết khách hàng, đợt, control, nguồn, hành động và báo cáo. Sửa lỗi đồng bộ hồ sơ, kết luận thẩm định và thông báo. Kiểm tra ma trận 56 control và 10 tình huống kỹ thuật với Qwen. Chuẩn bị kiến trúc, kịch bản, đề cương báo cáo và câu hỏi bảo vệ. [Kiểm tra liên kết](../docs/INTEGRATION_AUDIT_2026.md) · [Nghiệm thu kỹ thuật](../docs/THESIS_FINAL_VALIDATION.md) · [Hồ sơ bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md) |
| 26/11 | Bổ sung nhiều doanh nghiệp và kỳ đánh giá riêng, lưu bản chụp từng kỳ và so sánh theo thời gian. Hỗ trợ nộp nhiều tệp, đọc XLSX, tìm bằng chứng đúng phạm vi quyền và nhập bộ doanh nghiệp mô phỏng. Đo riêng tốc độ tiếp nhận và lập chỉ mục. [Nâng cấp doanh nghiệp](../docs/THESIS_ENTERPRISE_AI_AGENT_UPGRADE.md) |
| 27/11 | Tích hợp chọn lọc từ `Tu/Tuan7`: yêu cầu đánh giá, gợi ý hạn theo ngày làm việc, đào tạo, đọc NDA theo phiên bản, yêu cầu MFA và bàn giao. Gắn tài khoản với đúng nhân viên, phân vai thực hiện và xác minh, giữ lịch sử. [Tích hợp nhánh](../docs/TICH_HOP_CHON_LOC_TU_TUAN7.md) · [Luồng nhân viên](../docs/TICH_HOP_LUONG_NHAN_VIEN_TU_TUAN7.md) |
| 27/11 | **Bàn giao laptop · A.6.5:** mở yêu cầu từ đầu việc được giao, kiểm mã thiết bị, chặn mã sai, tải bản gốc biên nhận và giữ lịch sử trả bổ sung. Chuyên viên xác minh tiêu chí thu hồi. Kết luận A.6.5 vẫn thiếu hồ sơ cắt quyền. [Nghiệm thu bàn giao](../docs/NGHIEM_THU_BAN_GIAO_A65.md) |
| 27/11 | **MFA · A.8.5:** thu nguồn ban đầu từ lab, tạo phát hiện theo tiêu chí, duyệt rồi chạy công cụ. Sau khi bật yêu cầu MFA, lần đo riêng từ chối đăng nhập thiếu yếu tố thứ hai và cho phép khi cung cấp đủ. Lưu nguồn sau vào hồ sơ, thẩm định và xác minh trên React, xuất PDF/Excel. [Demo MFA](../docs/DEMO_MFA_LAB.md) |
| 27/11 | **Cập nhật ứng dụng mẫu · tham chiếu A.8.8:** sau khi duyệt, công cụ cập nhật gói thử từ 1.0.0 lên 1.1.0, khởi chạy lại và kiểm phiên bản, trạng thái, hash. Biên nhận trước–sau có trong hồ sơ và PDF/Excel. Phép thử chỉ áp dụng ứng dụng mẫu trong lab. [Phạm vi và cách chạy](../docs/DOI_CHIEU_HANH_DONG_KHAC_PHUC.md) |
| 27/11 | Làm rõ mục đích của bốn màn hình. Khu Tư vấn & khắc phục trong Tổng quan 56 control hiển thị người duyệt, người thực hiện, đích và bằng chứng trước–sau. |
| 28/11 | Tích hợp chọn lọc từ `KhoaTuan7`: ba mẫu luyện tập theo vai trò và cách đăng ký công cụ đích cố định cho ca MFA, cập nhật ứng dụng. [Phạm vi tích hợp](../docs/TICH_HOP_KHOA_TUAN7.md) |
| 28/11 | **Nghiệm thu Linux và truy vết A.8.8:** tạo phát hiện, duyệt giao, chạy công cụ, gắn nguồn và xác minh qua Edge. Giữ cùng mã phát hiện qua bốn màn hình, tải lại và mở từ báo cáo. Lượt live A.8 thu thêm phiên bản và hash của ứng dụng mẫu; backend kiểm tra khớp đợt, cấu hình đích, ứng dụng, phiên bản và hash trước khi gắn lượt với phát hiện. Đối chiếu PDF, Excel và JSON. [Biên bản và báo cáo](../docs/NGHIEM_THU_LIEN_KET_BAN_THU_A8.md) |
| 28/11 | **Chuẩn bị ca vá hệ điều hành:** bổ sung kiểm gói nguồn đo trước, biên nhận và đo lại; tạo manifest nhập hồ sơ A.8.8 và kiểm lại SHA-256 khi nhập. Hướng dẫn nộp nguồn trên A.8.8 và kiểm nội dung trích xuất của bản thay thế A.6.2. [Hướng dẫn tiếp nhận](../docs/NOP_BANG_CHUNG_BAN_VA_A88.md) |
| 28/11 | **Kiểm chứng kết luận A.8:** sau buổi báo cáo, bổ sung cổng xử lý nguồn thiếu hoặc mâu thuẫn. Chạy lại 216 lượt trên 108 ca lịch sử, khớp đáp án thiết kế 214/216 lượt so với 206/216 ở mốc cũ. Khóa nguồn, rubric và hash của 4 ca A.8.8 để giao chấm mù. [Bảng kiểm chứng](../docs/BAO_CAO_CHOT_KIEM_CHUNG_A8.md) |
| 29/11 | **Truy vết và kiểm thử chấm mù:** tái hiện hai lượt sai của cùng một ca A.8.16, xác nhận cổng rubric chặn phản hồi Qwen và lưu lỗi. Kiểm tra nộp nhãn đúng gói, từ chối sai hash và khóa nộp lại bằng tài khoản thử. Codex đồng thuận 4/4 với luật và pipeline Qwen, dùng làm đối chiếu AI tham khảo. Chấm độc lập của người có chuyên môn vẫn 0/4. [Trang kết quả](../docs/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| 29/11 | **Thử nghiệm ReAct chỉ đọc A.8.8:** dùng Qwen2.5:7b chọn bước tiếp theo sau khi đọc nguồn. Truy vết ca Qwen nhầm phép đo 1.0.0 là thiếu nguồn, chuẩn hóa dữ liệu gửi model và giữ cổng rubric. Hồi quy 7/7 fixture đúng hành động và viện dẫn. CLI giải thích bằng tiếng Việt từ dữ kiện đã kiểm tra và lưu phản hồi model nguyên văn. [Truy vết trước–sau](../docs/TRUY_VET_REACT_A88_V2.md) |
| 29/11 | **Nghiệm thu ReAct trên Linux lab:** đo thật 1.0.0, CLI đề nghị giữ việc mở. Trong đợt lab riêng, chuyên viên duyệt đầu việc rồi công cụ ghi phép đo 1.0.0 → 1.1.0 trên cùng đích trong một biên nhận. CLI chỉ đọc nguồn sau, Qwen viện dẫn đúng và cổng chấp nhận đề nghị chuyên viên xác minh tiêu chí phiên bản ứng dụng mẫu. [Biên bản Linux và nhật ký CLI](../docs/NGHIEM_THU_REACT_A88_LINUX.md) |
| 29/11 | **Hồ sơ bảo vệ và bàn giao:** cập nhật kịch bản Edge + CLI 6 phút, rà đợt chính ở chế độ chỉ đọc, xuất ma trận nguồn và SoA dự thảo đủ 56 control. Chuẩn bị lệnh chạy mô hình đối chứng trên cùng 4 ca đã khóa. [Kịch bản](../docs/HO_SO_BAO_VE_A8.md) · [Ma trận nguồn và SoA](../docs/CHOT_BON_DAU_VAO_BAO_VE_A8.md) |

## Kết quả và minh chứng

**Mốc kiểm chứng ngày 28/11:** 496 test Python thuộc nhánh, 16 test JavaScript đạt. Lint và build đạt ở lượt kiểm giao diện gần nhất. Ca Edge sử dụng FastAPI và PostgreSQL thử riêng; hồi quy Linux, Windows, MFA và bàn giao laptop có biên nhận kiểm thử. Liên kết lượt A.8 với phát hiện vẫn đọc được sau khi khởi động lại API.

**Mốc kiểm chứng ngày 29/11:** 521 test Python thuộc nhánh và lint frontend đạt ở mốc ReAct Linux. Sau khi bổ sung CLI đọc biên nhận đã duyệt, 22 test liên quan đạt. Ca đo sau cập nhật 1.1.0 đã chạy với Qwen thật và lưu riêng nhật ký.

## Vướng mắc và giới hạn

- Trong ca nối A.8.8, bước khởi chạy lượt nghiên cứu và nhập bản thu được kiểm qua API. Các bước tạo phát hiện, duyệt giao, cập nhật và xác minh được kiểm qua Edge.
- Ca cập nhật ứng dụng mẫu ghi **cải thiện một phần**. Ca vá hệ điều hành chờ xác nhận thiết bị trong ghi âm, máy thử cô lập được cấp quyền, mã bản vá, phê duyệt và phương án phục hồi.
- Đợt chính còn 37 control thiếu nguồn ngoài preset và A.6.2 cần bản đọc được thay thế. Rà thư mục gói ngày 28/11 có 56 manifest trống và chưa có tệp nguồn mới. Độ đúng đối chiếu độc lập và phê duyệt SoA còn chờ.
- Mô hình đối chứng thật còn chờ xác nhận mô hình và quyền dùng nguồn. Mốc 206/216 thiếu định danh bản model, nên chưa thể quy toàn bộ chênh lệch với 214/216 cho bản sửa.

## Việc chuyển tiếp sang tuần 8

- [ ] Chạy diễn tập bảo vệ bằng giao diện và bộ dữ liệu riêng; chốt minh chứng, ảnh giao diện, slide và báo cáo theo kịch bản đã cập nhật.
- [ ] Thu hồ sơ còn thiếu và rà lại mức bao phủ trên đợt chính.
- [ ] Xác nhận rubric, phạm vi và nguồn được chấp nhận; chốt tập kiểm định mới và thu nhãn của người đánh giá đủ điều kiện.
- [ ] Xác nhận mô hình đối chứng và chạy trên bộ 4 ca A.8.8 đã khóa.
- [ ] Hoàn thiện quyết định áp dụng, thẩm định và trình người phụ trách duyệt SoA. [Điều kiện duyệt SoA](../docs/DIEU_KIEN_DUYET_SOA_56.md)
- [ ] Chốt thiết bị và quyền thử, thực hiện ca vá đã duyệt, nộp ba nguồn trước–thực thi–sau và thẩm định riêng tiêu chí vá hệ điều hành.

## Phản hồi mới của giảng viên

- **Đã làm:** Đưa vòng lặp chọn công cụ đọc nguồn vào LangGraph chính và kiểm thử A.8.5/A.8.8.
- **Kết quả:** Qwen2.5:7b chạy A.8.8 với hai lượt đọc nguồn, đi tới báo cáo. Phân loại cuối bị chặn vì vượt ngân sách đầu vào. 562 test đạt. Commit `28c2a48`.
- **Đã làm:** Lưu dấu vết lần đầu và lần chạy lại, soạn kịch bản 5 phút và cách tính chỉ số cùng phạm vi.
- **Kết quả:** Có hồ sơ dự phòng để trình bày. Còn chờ nghiệm thu giao diện, adapter đo tại đích và dữ liệu đối chiếu. [Biên bản](../docs/NGHIEM_THU_REACT_LANGGRAPH.md)

### Kiểm chứng tiếp theo cho ReAct

- **Đã làm:** Trích dữ kiện kiểm kê A.8.8 có mã nguồn và vị trí, nối hai công cụ đọc trực tiếp trên container lab. **Kết quả:** Qwen đọc 4 nguồn đã lưu rồi thu thêm 2 nguồn trực tiếp trong 34,485 giây. Kết luận phạm vi A.8.8 vẫn thiếu bằng chứng quét định kỳ và vá OS. Commit `5b433b2`.
- **Đã làm:** Chạy lại tích hợp trên PostgreSQL pgvector riêng. **Kết quả:** 8/8 test đạt. Còn chờ lượt bấm Edge và đối chiếu với người có chuyên môn trên cùng đối tượng. [Trace](../docs/NGHIEM_THU_REACT_LANGGRAPH.md)

- **Đã làm:** Chạy A.8.8 từ React trên Edge với FastAPI, PostgreSQL riêng và Qwen thật. Thêm mở/tải báo cáo theo mã job.
- **Kết quả:** Lượt `032917c6…` thu hai nguồn LIVE và xuất đúng báo cáo. Đo 22,711 giây thao tác. Đã khóa gói chấm cùng tài sản, chờ nhãn độc lập. Commit `4acaa51`. [Biên bản](../docs/NGHIEM_THU_REACT_EDGE_A88.md)

- **Đã làm:** Đối chiếu hash ba nguồn của lượt Edge, khóa bảng ánh xạ hai tiêu chí A.8.8 và chuẩn bị tin nhắn giao chấm.
- **Kết quả:** 0/2 nhãn hợp lệ. Container thiếu Lynis/OpenSCAP và chưa có phép kiểm tương đương để tính chỉ số. [Bảng đối chiếu](../docs/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md)

- **Đã làm:** Rà ZIP hai tiêu chí, hash từng tệp, phiếu trả về và khả năng chạy công cụ trên container Edge đã định danh.
- **Kết quả:** ZIP đủ nguồn để giao chấm. Chưa có nhãn hợp lệ hoặc phép kiểm Lynis/OpenSCAP tương đương. Giữ lượt Edge và cập nhật lời trình bày 5 phút.

- **Đã làm:** Rà ánh xạ Lynis/OpenSCAP cho ba mục A.8.8/A.8.19 và kiểm tra container, VM cùng hash bộ Edge.
- **Kết quả:** Chưa có tiêu chí tương đương đầy đủ để chạy đối chiếu. Container thiếu công cụ, Hyper-V từ chối truy cập. [Bảng rà](../docs/KE_HOACH_DOI_CHIEU_KY_THUAT_LINUX.md)

- **Đã làm:** Chạy LangGraph/Qwen và bộ so danh mục dùng dpkg-query trên cùng bản sao Debian chỉ đọc cho A.8.19.
- **Kết quả:** Khớp 3/3 ca ở một phép kiểm gói. Báo thiếu đúng 1/1, thiếu nhầm 0/2. 12 test đạt. [Báo cáo](../docs/DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · Commit `3d67a49`.

- **Đã làm:** Rà báo cáo gốc A.8.19, xác minh ZIP A.8.8 và chạy hồi quy Edge sau thay đổi LangGraph.
- **Kết quả:** Xác nhận 3/3 ca cấp gói và 0/2 nhãn chuyên gia. Lượt Edge hồi quy xuất đúng mã và hai nguồn LIVE (`edee52e`). [Trang bảo vệ](../docs/CHOT_BAO_VE_A88_A819_A816.md)

**04/12/2026 · Làm:** Đối chiếu góp ý và ghi âm, bổ sung vòng thu sau VERIFY, hiển thị dấu vết trong báo cáo. **Kết quả:** 583 kiểm thử Python đạt, Edge hiển thị được vòng thu bổ sung bằng dữ liệu thử. Đối chiếu A.8.8 còn chờ phiếu độc lập. [Tổng hợp](../docs/NHOM_11_TONG_HOP_GOP_Y_THAY.md)

## Đồng bộ GitHub

| Ngày | Giờ (UTC+7) | Người push | Nhánh | Nội dung chính |
|---|---|---|---|---|
| 25/11/2026 | 12:03 | Trần Văn Toàn | `main` | Sửa đồng bộ hồ sơ, kiểm thử với Qwen và bổ sung tài liệu bảo vệ. |
| 27/11/2026 | 07:20, 10:12, 10:21, 10:23 | Trần Văn Toàn | `ToanTuan7` | Tích hợp luồng nhân viên, nghiệm thu MFA và bàn giao, bổ sung ca cập nhật ứng dụng và báo cáo trước–sau; cập nhật nhật ký và dọn `s.txt`. |
| 28/11/2026 | 11:18:19 | Trần Văn Toàn | `ToanTuan7` | Đồng bộ tích hợp từ KhoaTuan7, nghiệm thu và truy vết A.8.8, kiểm tra gói bản vá và nhật ký tuần 7 (`4547f74`). |
| 29/11/2026 | 10:30:05, 10:32:44 | Trần Văn Toàn | `main`, `ToanTuan7` | Đồng bộ kiểm chứng A.8, nghiệm thu ReAct Linux, hồ sơ bảo vệ và phần mã nguồn, kiểm thử, tài liệu còn lại (`3fec0bc`). |
| 29/11/2026 | Khoảng 19:49 | Trần Văn Toàn | `main` | Đồng bộ kịch bản bảo vệ, kiểm chứng A.8.8 và hướng dẫn chuẩn bị VM Debian. Ca vá OS còn chờ quyền truy cập VM. |
| 29/11/2026 | Khoảng 19:58 | Trần Văn Toàn | `main` | Sửa workflow CI để Ubuntu và Windows chạy độc lập, bổ sung phụ thuộc và kiểm thử cục bộ. |

### Nhánh thành viên được tích hợp chọn lọc

Mốc do GitHub ghi nhận, quy đổi sang UTC+7. Sự kiện tạo nhánh là lần nhánh xuất hiện trên GitHub.

| Ngày | Giờ (UTC+7) | Thành viên · tài khoản GitHub | Nhánh | Hoạt động |
|---|---|---|---|---|
| 26/11/2026 | 21:05:39, 21:20:51 | Lê Đoàn Văn Tú · `vantu1410` | `Tu/Tuan7` | Tạo nhánh tại `3dbcf10`; push `720943e` bổ sung yêu cầu đánh giá và báo cáo. |
| 28/11/2026 | 00:22:24 | Lê Đăng Khoa · `Gera-YCYC` | `KhoaTuan7` | Tạo nhánh tại `9c192f7`; nhóm tích hợp chọn lọc mẫu luyện tập và danh mục công cụ. |
