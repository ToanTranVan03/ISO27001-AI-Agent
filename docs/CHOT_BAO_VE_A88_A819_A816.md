# Nhóm 11 · Trang kết quả bảo vệ

[Kịch bản 5 phút](#kịch-bản-5-phút) · [Nhật ký tuần 8](../ke_hoach_nhat_ky_tuan/TUAN_08.md)

| Minh chứng | Kết quả và phạm vi |
| --- | --- |
| **A.8.8 · ReAct qua React** | Lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` đọc nguồn đã lưu, chọn hai phép đọc trực tiếp trên container Debian `08b11382ce92` và xuất báo cáo cùng mã lượt. Hai nguồn LIVE có thời điểm, mã tài sản và SHA-256. Kết luận **Chưa đủ bằng chứng** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Đồ thị **19,360 s**, thao tác Edge sau đăng nhập **22,711 s**. [Báo cáo gốc](a8-results/a88-react-ui-acceptance-2911.json) |
| **A.8.8 · Khắc phục và xác minh** | Lượt `17260523-43c4-4b3b-b8da-63e8c7b780ff` nối báo cáo với phát hiện và đầu việc. Công cụ đo **1.0.0 → 1.1.0** trên cùng đích Linux. Agent ghi `REQUEST_REVIEW`. Người xác minh ghi **Cải thiện một phần** và chuyển sang **REWORK**. [Hồ sơ và ba mã truy vết](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) |
| **A.8.19 · Đối chiếu kỹ thuật** | **3/3** tình huống khớp ở phép kiểm một gói `base-files`. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Tham chiếu dùng `dpkg-query` kết hợp so danh mục. Chưa tổng hợp cấp control. [Báo cáo hai bên](a8-results/a819-debian-comparison-2911/comparison.json) |
| **A.8.19 · ReAct qua React** | Lượt Edge `c35d3acc-e41a-42d8-a960-1ab7d1797073`. Qwen2.5:7b chọn đọc danh mục đã khóa rồi chọn đo `base-files` trực tiếp. Phiên bản `12.4+deb12u15` khớp danh mục. Kết quả chỉ áp dụng cho tiêu chí đại diện của một gói. [Báo cáo và trace](a8-results/a819-react-ui-1130.json) |
| **A.8.16 · Cổng rubric** | Hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng đề xuất thiếu bằng chứng. Rubric xác định hai tiêu chí được thử không đạt. Cổng lưu `RubricConclusionMismatch` và để trống kết luận. [Bảng truy vết](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Chấm chuyên gia · Edge A.8.8** | **0/2 tiêu chí có nhãn hợp lệ**. Số khớp trên số tiêu chí có nhãn hợp lệ và tỷ lệ khớp để trống. ZIP đã xác minh hash, rubric và hai dòng phiếu trống. [Trạng thái nhận phiếu](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#gửi-người-chấm) |
| **Chấm chuyên gia · Bộ bốn ca A.8.8** | **0/4 ca có nhãn độc lập hợp lệ**, tỷ lệ để trống. [Trạng thái bộ bốn ca](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Đối chiếu AI tham khảo · Hai tiêu chí Edge A.8.8** | Codex đã biết kết quả Agent. Đã chấm **2/2 tiêu chí**, khớp căn cứ thiếu bằng chứng **2/2** khi đối chiếu lý do cấp control. Agent có **0 cặp nhãn cấp tiêu chí** để so trực tiếp. [Bảng từng tiêu chí](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex) |
| **A.8.8 · Kết luận từng tiêu chí, lượt mới** | Lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5` lưu hai kết luận **Chưa đủ bằng chứng**, viện dẫn lần lượt bản kiểm kê dùng cảnh báo mô phỏng và hai phép đọc hiện trạng Debian. Đề xuất **Không đạt** cho vá OS ở lần đầu bị chặn. Qwen sửa ở lần thử lại. Chưa có phiếu chuyên gia của lượt mới. [Bảng nghiệm thu](NGHIEM_THU_KET_LUAN_TIEU_CHI_A88.md) · [JSON](a8-results/a88-criterion-edge-1201.json) |
| **Chấm độc lập · Lượt A.8.8 mới** | ZIP đã khóa ba nguồn và rubric của chính lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5`. Đã thử tiếp nhận phiếu hợp lệ và sai hash bằng fixture. Hiện **0/2 tiêu chí có nhãn hợp lệ**, số khớp và tỷ lệ để trống. [Hướng dẫn nhận phiếu và bảng đối chiếu](BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| **Kiểm thử PostgreSQL · Tuần 8** | Chạy bù **8/8 bài đạt, 0 lỗi, 0 bỏ qua** trên DB thử cô lập `compliance_ai_test`. [Lệnh chạy và kết quả](BAN_GIAO_CHAM_DOC_LAP_A88_1201.md#chạy-bù-postgresql) |
| **Đối chiếu AI tham khảo · A.8.8** | Codex khớp **4/4** với luật và **4/4** với pipeline Qwen trên bộ bốn ca. Codex đã xem kết quả máy. [Bảng đối chiếu](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md#đối-chiếu-ai-tham-khảo-trên-4-ca-a88) |
| **Lịch sử nghiên cứu** | **214/216 lượt trên 108 ca** khớp đáp án thiết kế. Đây là kết quả của toàn pipeline, gồm cổng và Qwen. [Bảng kết quả lịch sử](KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |

## Kiểm chứng tự động trên ca lab

Sáu ca mô phỏng A.8.8, 12 tiêu chí đã khóa đáp án trước khi chạy Qwen thật qua LangGraph. Qwen lần đầu và pipeline cuối đều khớp **11/12**. Báo thiếu đúng **5/5** và báo thiếu nhầm **0/7**. Ở một tiêu chí vá OS, Qwen đề xuất đạt hai lần dù đo lại chưa có bản vá. Cổng chặn cả hai đề xuất và chuyển tiêu chí sang rà thủ công. Lượt Edge đã khóa và kết quả chấm độc lập **0/2** được theo dõi riêng. [Bộ ca, bảng kết quả và trace gốc](KIEM_CHUNG_TU_DONG_A88_LAB_1201.md)

Sau khi tách biên nhận, phép đo sau và tính hợp lệ, Qwen trả **Không đạt** cho A88-LAB-06 ngay lần đầu, đúng với phép đo lại `patch_present: false`. Trên bộ cũ, Qwen lần đầu và pipeline cuối cùng khớp **10/12**, hai tiêu chí thiếu hoặc mâu thuẫn chuyển rà. Trên bốn ca mới, cả hai giai đoạn khớp **7/8** và một tiêu chí thiếu phép đo chuyển rà. [Bảng trước–sau và trace theo ca](KIEM_CHUNG_SUA_A88_LAB_06_1201.md)

Bản hồi quy cuối `106584e` chốt trực tiếp các tiêu chí A.8.8 khi rubric xác định hồ sơ chưa đủ. Qwen lần đầu khớp **7/7** tiêu chí được giao ở bộ cũ và **5/5** ở bộ mới. Rubric chốt lần lượt **5** và **3** tiêu chí. Pipeline khớp **12/12** và **8/8**, giữ ca 06 đúng, 0 đề xuất bị chặn và 0 tiêu chí chuyển rà. Hồi quy tải báo cáo trên Edge đã đạt. Đề xuất dùng bản này cho demo lab mô phỏng. [Bảng hồi quy và nguồn gốc từng quyết định](HOI_QUY_THIEU_BANG_CHUNG_A88_1201.md)

## A.8.19 · Bảng đã kiểm với báo cáo gốc

Ba ca dùng cùng bản sao Debian `9ba9bb4b1851`. Hash trạng thái gói và OS giữ nguyên qua lượt đo. Đã đối chiếu hash danh mục đã khóa, mã tài sản, phiên bản thực đo, mã nguồn Agent viện dẫn và kết quả của cả hai bên.

| Tình huống | Phiên bản cài | Phiên bản duyệt | Agent / tham chiếu | Toàn đồ thị | Lệnh đọc qua Docker |
| --- | --- | --- | --- | ---: | ---: |
| Được duyệt | `12.4+deb12u15` | `12.4+deb12u15` | Đạt / Đạt | 7,875 s | 0,109 s |
| Ngoài danh mục | `12.4+deb12u15` | `12.4+deb12u14` | Không đạt / Không đạt | 3,094 s | 0,094 s |
| Thiếu danh mục | `12.4+deb12u15` | Thiếu | Chưa đủ bằng chứng / Chưa đủ bằng chứng | 3,078 s | 0,063 s |

Hai cột thời gian đo các đoạn khác nhau. Báo cáo chỉ trình bày thời gian từng bên trong phạm vi đo tương ứng. [Quy tắc ánh xạ và lệnh chạy lại](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md)

## Kịch bản 5 phút

Mở sẵn hồ sơ đã lưu của lượt `17260523-43c4-4b3b-b8da-63e8c7b780ff` trong ABC Linux lab. Bấm giờ ở câu mở đầu. Nếu giao diện không sẵn sàng, trình bày cùng lượt bằng trace, biên nhận và báo cáo sau xác minh. [Trace A.8.8](a8-results/a88-react-retained-draft-1130.json) · [Biên nhận](a8-results/a88-react-remediation-receipt-1130.json) · [PDF](a8-results/a88-react-remediation-verified-1130.pdf) · [Excel](a8-results/a88-react-remediation-verified-1130.xlsx)

### 0:00–0:30 · Mở ca A.8.8

**Thao tác** — Mở lượt ReAct đã lưu và chỉ mã lượt cùng đích Linux. Trong trace, chỉ nguồn đo riêng của ứng dụng mẫu ở 1.0.0.

**Nói** — “Em sẽ trình bày ba việc. Đầu tiên là Agent thu thêm nguồn cho A.8.8. Tiếp theo là kết quả kiểm kê phần mềm A.8.19. Cuối cùng là một ví dụ hệ thống chặn kết luận sai. Ở ca đầu, em sẽ dùng cùng mã lượt để nối thao tác trên màn hình, dấu vết thu nguồn và báo cáo.”

### 0:30–2:15 · Chỉ vòng lặp ReAct và bằng chứng A.8.8

**Thao tác** — Trong báo cáo, bung **Nguồn viện dẫn và dấu vết gọi công cụ**. Chỉ `read_probe_receipts` → `live_package_versions` → `live_os_configuration`. Sau đó bấm **Mở phát hiện của lượt này** và chỉ lần lượt mã phát hiện, mã đầu việc và nút **Mở lượt ReAct** để đối chiếu đường về.

**Nối sang khắc phục** — Trong cùng đầu việc, chỉ dòng phê duyệt, hai phép đo 1.0.0 → 1.1.0, nguồn sau đã gắn và kết luận **Cải thiện một phần / REWORK**. Mở PDF ở trang có biên nhận và kết luận để chốt chuỗi truy vết. [Ba mã và kết quả xác minh](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt)

**Nói** — “LangGraph đọc hồ sơ đã lưu. Qwen chọn đo phiên bản gói rồi đọc thông tin nhận diện Debian. Hai phép đọc cung cấp hiện trạng container. Nguồn ứng dụng mẫu ghi riêng phiên bản 1.0.0. Từ chính lượt này, hệ thống lập đầu việc để chuyên viên phê duyệt. Công cụ chạy qua API rồi đo lại được 1.1.0 trên cùng đích. Khi người thực hiện gắn nguồn sau, rubric đề nghị chuyển xác minh. Một người khác ghi cải thiện một phần và trả về REWORK. Phép đo xác nhận phiên bản ứng dụng mẫu. Hồ sơ vẫn thiếu lịch sử quét lỗ hổng định kỳ và bản vá hệ điều hành trên VM.”

**Có thể lược nếu quá giờ** — Bỏ thao tác quay lại báo cáo và phần đọc SHA-256. Giữ phép đo trước–sau, người duyệt và kết luận xác minh.

### 2:15–3:30 · Nêu kết quả A.8.19 ở cấp gói

**Thao tác** — Chỉ bản đo `base-files`, phiên bản `12.4+deb12u15`, rồi đối chiếu phiên bản trong danh mục đã khóa. Chuyển sang bảng ba tình huống ở trên.

**Nói** — “A.8.19 chạy qua cùng nút đánh giá. Agent đọc danh mục rồi đo trực tiếp phiên bản gói. Ở lượt trên Edge, phiên bản đo khớp phiên bản được duyệt. Trong bộ đối chiếu kỹ thuật riêng, kết quả khớp 3 trên 3 tình huống: phiên bản được duyệt, phiên bản ngoài danh mục và thiếu danh mục. Mẫu số này thuộc một phép kiểm gói. Báo cáo vẫn ghi thiếu bằng chứng ở cấp toàn bộ A.8.19.”

**Có thể lược nếu quá giờ** — Bỏ hai chỉ số phụ báo thiếu đúng 1/1 và báo thiếu nhầm 0/2. Giữ kết quả 3/3 cùng phạm vi một gói.

### 3:30–4:30 · Giải thích cổng rubric ở A.8.16

**Thao tác** — Mở bảng truy vết và chỉ ngưỡng `0`, log `delivery=failed`, rồi chỉ `RubricConclusionMismatch`.

**Nói** — “Đây là hai lượt của cùng một ca. Nguồn cho thấy ngưỡng đang là 0 và sự kiện gửi cảnh báo thất bại. Rubric yêu cầu ngưỡng trong khoảng 1 đến 5 và có log gửi thành công, nên hai tiêu chí được thử đều không đạt. Qwen đề xuất thiếu bằng chứng. Cổng rubric phát hiện đề xuất trái với hai dữ kiện, chặn kết luận và lưu lỗi để người đánh giá truy vết.”

**Có thể lược nếu quá giờ** — Bỏ chi tiết lượt xử lý thứ hai. Giữ dữ kiện, quy tắc và lý do chặn.

### 4:30–5:00 · Chốt số liệu và dừng giờ

**Thao tác** — Quay lại bảng kết quả đầu trang. Dừng đồng hồ sau câu cuối.

**Nói** — “Kết quả lịch sử khớp đáp án thiết kế 214 trên 216 lượt. Đối chiếu kỹ thuật A.8.19 khớp 3 trên 3 ở cấp gói. Hai tiêu chí A.8.8 đang chờ nhãn độc lập nên nhóm để trống tỷ lệ khớp chuyên gia. Em xin hết.”

**Thời gian thao tác Edge đã đo** — **23,448 giây** từ bấm đánh giá đến tải JSON của lượt chính. Thời gian đồ thị **21,672 giây** nằm trong khoảng này. Phê duyệt, thực thi và xác minh diễn ra sau đó.

**Ghi sau khi diễn tập** — Ngày ______ · Thời lượng nói và thao tác ______ phút ______ giây · Dùng giao diện hay báo cáo đã lưu ______ · Đoạn đã lược ______.

## Đã xong · Minh chứng · Còn chờ ai

| Đã xong | Minh chứng | Còn chờ ai và đầu vào |
| --- | --- | --- |
| Đã nối lượt ReAct đến đầu việc REWORK và có báo cáo trước–sau. | [Hồ sơ chính](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) | Toàn thu kỳ **06/12/2026 lúc 19:15 (UTC+7)**. Kiểm kê container dùng cảnh báo mô phỏng. Quản lý lab xác nhận quyền, mã VM, bản vá và phiếu duyệt. Cần kiểm kê trước, biên nhận áp dụng và kiểm kê sau trên cùng VM. Người thực hiện nộp đúng nguồn vào A.8.8 rồi gửi lại để người xác minh đánh giá mới. Lần xác minh cũ được giữ trong lịch sử. [Điều kiện và cách nộp](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md) |
| Đã kiểm nguồn, rubric, hash và mẫu phiếu của gói hai tiêu chí. Bộ bốn ca được theo dõi riêng. | [Quy trình giao và nhận phiếu](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#gửi-người-chấm) | Toàn gửi riêng cho người có chuyên môn chưa xem kết quả lượt tương ứng. Người chấm trả phiếu có viện dẫn, lý do và thời gian. Điều phối viên kiểm phiên bản và điều kiện trước khi tính. |
| Có runner model đối chứng và phép đối chiếu kỹ thuật cấp gói A.8.19. | [Runner và điều kiện](CHOT_BON_DAU_VAO_BAO_VE_A8.md#2-mô-hình-đối-chiếu) · [Phép kiểm gói](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) | Giảng viên hoặc nhóm chốt tên và phiên bản model, người giữ nguồn xác nhận quyền sử dụng. Quản lý lab xác nhận tài sản và phép kiểm tương đương trước khi tính Lynis/OpenSCAP. |
| Đã đối chiếu hai bản chép với góp ý viết về hành động, ReAct chính, đối chứng và demo 5 phút. | [Kịch bản](#kịch-bản-5-phút) | Toàn hỏi giảng viên thiết bị và phép kiểm mong muốn. Đoạn cuối Thoại 045 nghe giống server, router hoặc switch. Chờ xác nhận đích, phép kiểm và quyền trước khi thử. Toàn diễn tập và điền thời lượng thật. |
| Đã lập yêu cầu nguồn và chuẩn bị thẩm định A.8.13, A.8.15, A.8.19. SoA hiện vẫn là dự thảo. | [Hồ sơ ba control](BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) · [Ma trận nguồn cần xin](PHIEU_THU_NGUON_38_2911.md) · [SoA mốc bảo vệ](a8-results/soa56-defense-draft-2911.json) | IT vận hành, SOC và IT quản trị phần mềm bổ sung nguồn còn thiếu. Người đánh giá ghi kết luận từng tiêu chí, người phụ trách ghi quyết định áp dụng. Nhân sự/ATTT cung cấp bản A.6.2 được phép dùng. 37 control còn thiếu nguồn ngoài preset. |

Còn chờ phiếu chấm độc lập, bằng chứng quét định kỳ và hồ sơ vá OS trên VM. Kết quả A.8.19 đã đo kỹ thuật bằng Debian. Lynis/OpenSCAP chưa có lượt đo tương đương.

**Hồi quy 29/11:** Lượt Edge `10feae20-5623-41ce-aa40-a4c2c8f3e55b` thu hai nguồn LIVE, mở và tải báo cáo cùng mã lượt. Đồ thị 19,032 giây, thao tác Edge 20,821 giây. [Báo cáo](a8-results/a88-edge-after-a819-2911.json) · [Biên nhận](a8-results/a88-edge-after-a819-receipt-2911.json)

## Nghiệm thu ngày 30/11

- Lượt A.8.19 thành công từ nút **Agent đánh giá hồ sơ đã thu**. Thu nguồn **0,157 s**, đồ thị **16,984 s**, mở và tải báo cáo **0,459 s**, thao tác Edge sau đăng nhập **18,524 s**. Các khoảng đo lồng nhau. Kịch bản 5 phút gồm cả lời trình bày, thời gian Edge chỉ đo thao tác tự động. [Biên nhận](a8-results/a819-react-ui-receipt-1130.json)
- Lượt đầu chọn công cụ chưa được cấp trong bước hiện hành, dừng an toàn và ghi thiếu bằng chứng. Bản sửa giới hạn hướng dẫn theo bước hiện hành và chuyển thông tin danh mục đã khóa cho Qwen. [Trace lần đầu](a8-results/a819-react-ui-first-attempt-1130.json)
- Hồi quy A.8.8 lần đầu chạy đồng thời với A.8.19. Qwen đề nghị một công cụ ngoài danh sách sau phép đo gói, hệ thống chặn. Khi chạy riêng, lượt `5896c5ac-9896-458b-9aa9-600eb5344ca6` thu đủ hai nguồn LIVE và tải đúng báo cáo. Đồ thị **19,937 s**, Edge sau đăng nhập **21,811 s**. Cả hai lần giữ kết luận **Chưa đủ bằng chứng**. [Lần đầu](a8-results/a88-react-regression-first-attempt-1130.json) · [Lần chạy riêng](a8-results/a88-react-regression-1130.json) · [Biên nhận](a8-results/a88-react-regression-receipt-1130.json)
- Năm test fixture kiểm phiên bản khớp, ngoài danh mục, đề xuất trái rubric, thiếu danh mục và chặn sai đợt/sai tài sản. Toàn bộ pytest chạy với bộ phụ thuộc CI đã có: **578 đạt, 8 bỏ qua** vì phiên này thiếu biến kết nối riêng cho nhóm test PostgreSQL. Hai lượt Edge vẫn dùng FastAPI và PostgreSQL thử thật. Frontend lint và build đạt, build có cảnh báo kích thước bundle.
- Đọc trace theo thứ tự `read_configuration` → `live_a819_package` → đề xuất Qwen → cổng kiểm tra phiên bản và viện dẫn. Hai nguồn trong báo cáo gồm danh mục `WEB-f45da753263383b4e54e4edf2ae1720d` và phép đo `LIVE-A819-32da3e23df428d511dd1`.
- Đợt chạy dùng PostgreSQL thử được dọn sau khi tải báo cáo. Mở JSON đã lưu để trình bày ngoại tuyến. Lệnh dưới đây tự tạo đợt mới và mở Edge khi có Docker lab đúng tài sản, PostgreSQL cục bộ, Ollama Qwen2.5:7b và frontend đã build. Dùng tên đầu ra mới mỗi lần.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --headed --output work/a819-edge-demo-new.json
```

- Chấm chuyên gia của lượt Edge A.8.8 gốc vẫn **0/2**. Người chấm nhận ZIP có đúng ba tệp nguồn, rubric, manifest và phiếu trống. SHA-256 `55d7de1b650e43d09367192db87255fbd1fd1b21bad6d60f32da80d69988e844`. Chỉ gửi ZIP, giữ trang kết quả cho buổi trình bày.
- Hai tiêu chí gốc đều thiếu bằng chứng theo kết luận Agent. Các chỉ số khớp chuyên gia, phát hiện thiếu đúng, báo thiếu nhầm và thời gian người chấm chờ phiếu hợp lệ. Bộ bốn ca A.8.8 trước đó có hồ sơ riêng.
- Mốc trao đổi dùng tin nhắn giảng viên để chốt vòng lặp LangGraph chính, đối chiếu cùng đối tượng và demo 5 phút. Hai bản chép Thoại 045 và chieu281126 giúp xác định phần cần trình bày. Tên thiết bị và mô hình đối chứng trong các đoạn nghe chưa rõ vẫn cần xác nhận.
- Toàn thu kỳ kiểm kê **06/12/2026 lúc 19:15 (UTC+7)** theo phạm vi đã xác nhận. Các lượt ngoài lịch giữ riêng với nguồn cảnh báo mô phỏng. Quản lý lab cung cấp VM, mã bản vá và phiếu duyệt trước khi thử vá OS. Khi đủ bằng chứng, Toàn gửi lại và Tú thẩm định. [Hồ sơ REWORK](A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- Phạm vi 56 control dùng ma trận hiện hành. 37 control cần nguồn ngoài preset và A.6.2 cần hồ sơ điều khoản lao động có nội dung đọc được từ chủ hồ sơ nhân sự. Các chủ nguồn theo từng control được liệt kê trong gói yêu cầu. Người phụ trách ghi quyết định áp dụng và thẩm định trước khi duyệt SoA. [Nguồn cần bổ sung](YEU_CAU_NGUON_56_HIEN_HANH.md) · [SoA dự thảo](a8-results/soa56-defense-draft-2911.json)

## Ổn định chọn công cụ và tích hợp tuần 8

Sau khi A.8.8 đã đọc biên nhận và đo phiên bản gói, backend xây dựng danh sách còn lại chỉ có `live_os_configuration`. Mảng `tools` gửi cho Qwen dùng chính danh sách đó. Prompt cũ vẫn mô tả `read_configuration`, công cụ đọc hồ sơ lưu ở giai đoạn trước. Lượt lỗi trả đúng tên công cụ ấy, ngoài phạm vi bước hiện hành. Lượt chạy riêng trả đúng `live_os_configuration`. Trace cũ chỉ lưu tên bị chặn. Danh sách đã gửi được tái dựng từ mã tại commit và các công cụ đã chạy. [Trace bị chặn](a8-results/a88-react-regression-first-attempt-1130.json) · [Trace chạy riêng](a8-results/a88-react-regression-1130.json)

Bản cập nhật chỉ mô tả các công cụ còn được phép. Khi Qwen trả sai schema hoặc tên ngoài danh sách, backend từ chối rồi cho chọn lại một lần ở bước đó nếu còn ngân sách 35 giây của vòng thu nguồn. Trace ghi danh sách gửi, số lần thử, lựa chọn và kết quả. Nếu vẫn sai, lượt thu nguồn dừng và chỉ dùng nguồn hợp lệ đã có. Test có mô phỏng lỗi để kiểm cả phục hồi và dừng.

Hai lượt sau sửa chạy tuần tự qua cùng nút React. Mỗi bước chọn đúng ngay lần đầu, nên lần chọn lại được kiểm bằng fixture. Hai báo cáo tải xuống có cùng mã lượt với phản hồi API. Các mã LIVE được viện dẫn và khớp SHA-256. Trạng thái toàn control của cả hai lượt là **Chưa đủ bằng chứng**.

| Ca | Mã lượt | Nguồn LIVE | Đồ thị | Edge sau đăng nhập |
| --- | --- | ---: | ---: | ---: |
| A.8.8 | `4a7fc9cb-5e43-49b8-ac73-72673d63e96d` | 2 | 18,859 s | 20,864 s |
| A.8.19 | `9a303d5b-e558-4225-b17d-2b75a56fb6d9` | 1 và danh mục đã khóa | 17,453 s | 20,018 s |

[A.8.8 và trace](a8-results/a88-week8-final-ui.json) · [Biên nhận A.8.8](a8-results/a88-week8-final-receipt.json) · [A.8.19 và trace](a8-results/a819-week8-final-ui.json) · [Biên nhận A.8.19](a8-results/a819-week8-final-receipt.json)

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a88-react-only --output work/a88-week8-rerun.json
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --output work/a819-week8-rerun.json
```

**Kiểm thử** — `python -m pytest -q --tb=short` đạt **580**, bỏ qua 8 bài phụ thuộc biến DB ở lượt mặc định. Đã chạy riêng `python -m pytest -q --tb=short tests/test_postgres.py` trên container pgvector dùng một lần, cấu hình ba URL `TEST_*_DATABASE_URL`, chạy `python -m compliance_ai.cli configure-db-roles` và `python -m alembic upgrade head` trước test. **8/8 đạt**, container thử đã được dọn. `npm run lint` và `npm run build` đạt, build báo bundle lớn hơn 500 kB.

**Hai commit gốc** — GitHub `main` được kiểm tra ở `64a5feb`. Dải đến `5d302b4` gồm đúng `11b95bd` và `5d302b4`. `main` cục bộ cũng là tổ tiên của mốc này. Từ một cây làm việc sạch hoặc worktree riêng đang giữ nhánh `main`, dùng `git merge --ff-only 5d302b4` để giữ nguyên đúng hai commit đó. Bản ổn định mới nằm tiếp sau hai commit gốc trên `ToanTuan7`. Để tích hợp cả bản ổn định, dùng `git merge --ff-only ToanTuan7` sau khi kiểm tra đầu nhánh và bảo đảm dải commit đúng với bản bàn giao.

## Nối lượt ReAct với nháp khắc phục A.8.8

### Hồ sơ giữ lại để chuyên viên duyệt

**Kết quả sau xác minh, 30/11 lúc 22:04 (UTC+7).** Trên cùng đầu việc bên dưới, chuyên viên `release_admin` duyệt trên Edge. Công cụ Linux chạy qua API, lưu biên nhận `073681892d3809ed` đo `iso-demo-inventory` từ **1.0.0 lên 1.1.0** cùng đích. SHA-256 của bản gốc nguồn sau `WEB-92942e62584127e6f50cd206ea21c177` là `dc37c5319a056919767c9a118fdd76ce3d9f73086619e3499a6f55c712ad612c`. Khi `a88_operator` gắn nguồn và gửi qua giao diện, rubric ghi `REQUEST_REVIEW`. Tài khoản riêng `a88_verifier` ghi **Cải thiện một phần**, chuyển đầu việc sang **REWORK**. Chỉ phiên bản ứng dụng mẫu được kiểm chứng. Còn thiếu quét lỗ hổng định kỳ và hồ sơ vá hệ điều hành. Chưa có thẩm định hiện hành cấp control.

PDF và Excel sau xác minh được xuất qua API từ đợt lab giả lập. Hai tệp chứa ba mã truy vết, ID người duyệt và người xác minh, nguồn trước–sau, phiên bản, trạng thái và kết quả xác minh. ID người duyệt `c9fc5cca-780a-4b80-90e0-4a375b38818e` và ID người xác minh `1870001f-99f2-408d-9d2d-3b1bcf2f261e` là định danh vai trò thử nghiệm. [PDF trước–sau](a8-results/a88-react-remediation-verified-1130.pdf) · [Excel trước–sau](a8-results/a88-react-remediation-verified-1130.xlsx) · [Biên nhận JSON gốc](a8-results/a88-react-remediation-receipt-1130.json)

### Lịch sử tạo nháp và cách mở lại

DB thử của lượt `eda376fd` đã được dọn. Ngày 30/11, nhóm chạy lại qua Edge với FastAPI, PostgreSQL cô lập và Qwen2.5:7b, rồi giữ DB của lượt `17260523` để tiếp tục. [Báo cáo và trace đã lưu](a8-results/a88-react-retained-draft-1130.json)

| Khâu | Kết quả |
| --- | --- |
| Lượt ReAct | `17260523-43c4-4b3b-b8da-63e8c7b780ff` |
| Phát hiện | `fc582718-ac39-4cff-ad04-d0d3242bfc89` |
| Đầu việc | `08fff1c9-7d24-49dd-a9b1-86588b443478` · Chờ duyệt tại thời điểm thử tạo nháp |
| Nguồn ban đầu | `WEB-fc467a7ca6c38a6825d905d522a13f01` · Đo `iso-demo-inventory` 1.0.0 trên Linux lab |
| Đã kiểm qua Edge | Chạy Agent, tải báo cáo, tạo nháp và mở lại đúng báo cáo từ phát hiện sau khi tải lại. Đồ thị 21,672 s, từ bấm đánh giá đến tải JSON 23,448 s. |
| Đã kiểm qua API | Tạo lại trả cùng phát hiện, chặn sai đợt, chặn chạy trước duyệt (HTTP 409), kiểm riêng ba tài khoản và xuất PDF/Excel. Hai tệp đã mở lại và đối chiếu ba mã cùng trạng thái nháp. |
| Đã kiểm bằng fixture | Thiếu phép đo yêu cầu bổ sung, còn 1.0.0 giữ việc mở, nguồn hợp lệ ở 1.1.0 đề nghị chuyên viên xác minh. |
| Trạng thái sau đó | Cùng đầu việc đã được duyệt, đo lại, gửi và xác minh. Kết luận **Cải thiện một phần / REWORK** nằm trong biên nhận và báo cáo ở trên. |

**Tiếp tục trên máy lab.** Mở đường dẫn hồ sơ sau. Khi API thử đã dừng, chạy lệnh mở lại từ thư mục repo.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --resume-a88-draft work/a88-react-handoff-1130.json
```

```text
http://127.0.0.1:57628/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=fc582718-ac39-4cff-ad04-d0d3242bfc89&job=17260523-43c4-4b3b-b8da-63e8c7b780ff
```

Trên hồ sơ đã lưu, mở **Tư vấn & khắc phục → Cập nhật ứng dụng mẫu Linux theo rubric lab**. Xem dòng duyệt và giao việc trong lịch sử, biên nhận cập nhật, nguồn người thực hiện đã gắn và kết luận của người xác minh. Trình diễn bằng cách đọc lại hồ sơ hiện có.

Bản PDF và Excel chụp lúc tạo nháp lưu trong `work/iso_acceptance_602f085ec06d/verification-20261130-142504/`. Lúc 21:25 ngày 30/11 (UTC+7), API trả hồ sơ phiên bản 1 ở **Chờ duyệt**. Giá trị 1.1.0 trong bản nháp là phiên bản đích theo rubric. Báo cáo dùng để bảo vệ là bản sau xác minh liên kết ở trên.

Hồi quy A.8.19 qua Edge đạt với chế độ tự dọn DB mặc định. Kết quả ở `work/a819-retained-runner-regression-1130.json`. Kiểm tra số dòng các bảng chính cho kết quả trước và sau bằng nhau ở cả hai lượt.

### Lượt thử trước đã dọn DB

**Edge, FastAPI, PostgreSQL thử và Qwen2.5:7b thật** — Qua giao diện, thu phép đo Linux của `iso-demo-inventory`, chạy Agent, mở báo cáo và tạo nháp. Bản thu gói và nhận diện Debian được lưu riêng với phép đo ứng dụng 1.0.0. Báo cáo giữ kết luận **Chưa đủ bằng chứng** cho A.8.8. Luật lab phiên bản `a88-sample-version-v1` lập nháp cập nhật ứng dụng. Bản lưu giữ nguồn đã đọc, hash, đích, phiên bản rubric và viện dẫn của mô hình. [Báo cáo, trace và ba mã truy vết](a8-results/a88-react-remediation-link-1130.json)

| Hạng mục | Định danh hoặc kết quả |
| --- | --- |
| Lượt ReAct | `eda376fd-2f7b-412e-9c7c-39a2d8f89936` |
| Phát hiện | `2ed4402d-c2dc-4bd1-babb-554fb5e73b15` |
| Đầu việc | `4690c51e-73ce-443b-9dfd-a2e47a9af19d` · Chờ duyệt |
| Nguồn ứng dụng mẫu | `WEB-d0d139a6c162f015996e392cbbd2e4f6` · 1.0.0 trên đúng đợt Linux |
| Thời gian đã đo | Đồ thị **23,406 s**, **24,810 s** từ bấm đánh giá đến tải báo cáo JSON. Thời lượng thuyết trình gồm lời nói và thao tác vẫn chờ đo. |

Qua Edge đã mở lại từ hai phía sau khi tải lại. Qua API đã thử lặp thao tác tạo nháp, gắn sai đợt và chạy công cụ khi chưa duyệt. Bấm lặp trả lại cùng phát hiện, sai đợt bị từ chối, và chưa duyệt bị chặn HTTP 409. PDF/Excel ở trạng thái nháp xuất qua API và đã đọc lại các mã. Lần thử đầu đo ở đợt mặc định nên báo cáo của đợt Linux không có nguồn ứng dụng. Lần sau mở đúng đợt rồi khóa giao diện trong lúc chuyển đợt. Runner dọn DB thử, bảng chính giữ nguyên số dòng theo kiểm tra.

Hồi quy A.8.19 qua Edge đạt ở lượt `3cda6659-6da2-4a1b-b21f-0557c37df2e1`. Phép đo gói khớp danh mục, toàn control vẫn thiếu bằng chứng. Lượt kiểm thử mặc định đạt 587 test Python, 8 test PostgreSQL chuyên biệt được bỏ qua vì chưa cấp biến test riêng trong lượt này. Hai lượt Edge dùng PostgreSQL thật. 16 test JavaScript, lint và build đạt.

**Phạm vi lịch sử** — Lượt `eda376fd` kết thúc ở bước tạo nháp trước khi DB thử được dọn. Lượt `17260523` là hồ sơ giữ lại đã đi qua xác minh, trình bày ở trên.

```powershell
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a88-react-only --a88-react-remediation --output work/a88-react-remediation-new.json
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --a819-react-only --output work/a819-react-regression-new.json
```
