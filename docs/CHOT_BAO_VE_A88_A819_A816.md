# Nhóm 11 · Trang kết quả bảo vệ

## Demo hiện hành sau tổng kiểm định · 13/12/2026

[Khởi động ổn định, vai trò, 5/10 phút và dự phòng](BAN_GIAO_BAO_VE_1213.md).
Mở `work/defense-current/index.html` sau launcher; mã lượt lấy từ biên nhận DB thử tại máy.
Các cổng/ID trong mục lịch sử dưới đây không phải đường khởi động hiện hành.
Không đổi số liệu cũ hoặc trạng thái AC.

## Mở thêm: zlib1g CLOSED · cập nhật 13/12, 17:46

[Chu trình và đường bấm](ZLIB1G_CLOSED_1213.md): ở cổng8001 mở A.8.8 → Tư vấn & khắc phục → kế nhiệm → Đã đóng → Lịch sử xác minh → hai nguồn; mở tiền nhiệm xem sáu tham chiếu. Tài khoản Tú lưu accepted/CLOSED, không phải chấm mù chuyên gia. Dùng đoạn nói30giây trong tài liệu này khi được hỏi; không kéo dài kịch bản5phút hoặc thay video cũ. Ca ứng dụng1.0.0→1.1.0 vẫn REWORK riêng. Các mô tả zlib chờ xác minh bên dưới là snapshot lịch sử.

**Mở thêm khi hỏi nghiệp vụ ·13/12:** [biên bản sửa HR/phỏng vấn](archive/verification/FINAL_BUSINESS_VALIDATION_1213.md).
Ca phỏng vấn mới giữ ý của turn-1 khi nhân viên bổ sung turn-2; hiển thị câu gốc,
trích dẫn từng lượt và Qwen HUMAN_REVIEW. A.6.1 thiếu ngày bắt đầu/A.6.5 biên nhận
mâu thuẫn giữ Chưa đủ bằng chứng. Bản lưu tại `work/final-business-validation/index.html`
chỉ có trên máy nghiệm thu, không giả định clone có dữ liệu này. Không thay video,
mã các hồ sơ bảo vệ cũ hoặc thời lượng diễn tập Toàn đang hoãn.

[Báo cáo kết quả thực nghiệm để mở trên Edge](defense/experiment-results.html) · [Markdown gốc](EXPERIMENT.md). Trang này giữ vai trò kịch bản và hồ sơ bảo vệ; số liệu tổng hợp, mẫu số và bốn tiêu chí còn mở được chốt ở báo cáo.

## Hai ca chứng minh vòng ReAct · chốt 11/12

[Mở hai báo cáo cạnh nhau](defense/a88-react-archive.html) từ [Bắt đầu bảo vệ](defense/start.html) → **Hai lượt ReAct cùng SHA: 21fe76c8 và 2f5af8fe**. Cả hai chạy đúng mã `d907ca31e3817b68ddf55f46f1ea52c4bfe2b94b`, cùng Qwen2.5:7b/digest, hai nguồn ban đầu, rubric và giới hạn 3 lần đọc/35 giây. Mỗi bảng mở được nguồn gốc, hash và trace JSON đúng byte, không cần DB/API. [Đồ thị LangGraph chính](../agent_core/graph_builder.py) giữ nhánh VERIFY → thu bổ sung → đánh giá lại → VERIFY.

| Ca | Ngân sách đọc và điều kiện | Sau VERIFY | Nguồn mới | Kết luận cuối |
| --- | --- | --- | --- | --- |
| Mặc định `21fe76c8-6f1f-49eb-a88f-16222dcb47af`, SHA chạy `d907ca3` | 3/3 trước VERIFY: `read_probe_receipts` → `live_package_versions` → `live_os_configuration`; hết lượt, dừng `tool_limit`. Ba phản hồi Ollama HTTP 200 khớp đúng thứ tự của lượt này. | Không thu tiếp, còn 0 lượt. | Trước VERIFY: hồ sơ `WEB-d755…` và `WEB-451465…`; LIVE `c5603867863e09e232b9` và `0ba85f712f3f2fdb9313`. | Hai tiêu chí Chưa đủ bằng chứng. Qwen chọn công cụ; rubric chốt nhãn trực tiếp, VERIFY giữ nguyên. |
| Thử dừng sớm `2f5af8fe-16db-49d0-8ca6-78841f74a35f`, SHA chạy `d907ca3` | 1/3 trước VERIFY, còn 2. Tái dùng đúng hướng dẫn của 5ae5: nối objective trong DB thử và system instruction yêu cầu finish sau một quan sát, trước verification_feedback. Qwen thực sự trả finish; không giả phản hồi. | VERIFY thiếu lịch sử quét và bộ hồ sơ vá VM → `REACT RESUME started / verify_insufficient` → Qwen chọn `live_package_versions` → `reevaluate / new_relevant_sources` → VERIFY. Tổng 2/3; còn 1 nhưng mã chỉ cho một vòng quay lại. | `LIVE-A88-7a1634a4247b3b3f7c05`: base-files `12.4+deb12u15`, dpkg `1.21.23` cùng container; SHA `7a1634a4247b3b3f7c05cf1f634f770aad053d4ac5f86c6484c4199e0630e012`. | Hai tiêu chí vẫn Chưa đủ bằng chứng. Ba HTTP 200 khớp receipt → finish → package; rubric quyết định nhãn trực tiếp. |

**Căn cứ cùng phiên bản:** lượt mới chạy đúng một lần qua Edge trong worktree sạch d907ca3, DB thử riêng đã dọn. Hai nguồn ban đầu có SHA `8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3` và `12a30e28badbde87a16a4bbc46673ed297be1b0f67df7832356b46f2fb9fcdb7`; rubric `a88-collab-rubric-v1`, model digest và mã nguồn LF được đối chiếu trong provenance/bản kiểm. Chỉ cấu hình thử nối hướng dẫn dừng sớm; diễn biến giống 5ae5 (1 trước + 1 sau), mã nguồn mới và thời điểm đo khác. Ba HTTP 200 được ghi bởi transport thật và khớp cửa sổ của chính job; giữ nguyên nhãn REACT_TRACE trong JSON gốc, không tự coi nhãn đó là bằng chứng provider.

**Trường không ghi:** số giây ngân sách còn lại tại VERIFY và STOP riêng sau VERIFY cuối: **không ghi nhận**. Số lượt còn lại suy từ OBSERVE; giới hạn một vòng sau VERIFY lấy từ mã, không gán thành sự kiện STOP đã ghi. Thời gian đồ thị 5,813 giây (mặc định) và 3,344 giây (lượt thử) không phải thời lượng Toàn diễn tập hoặc phép so tốc độ mô hình. Hai trace lịch sử 80e8 và 5ae5 giữ nguyên trong phần Lịch sử của trang; 5ae5 không có manifest SHA runtime, không gán d907 hoặc commit đóng gói f4d86b7 cho lượt cũ.

**Ba câu khi chỉ màn hình:** “Ở lượt mặc định, Qwen chọn ba công cụ trong LangGraph và dừng vì hết ba lượt đọc trước VERIFY. Ở lượt thử có hướng dẫn dừng sớm, VERIFY phát hiện thiếu khi còn hai lượt nên Agent đọc thêm phiên bản gói và đưa nguồn mới vào đánh giá lại. Cả hai vẫn Chưa đủ bằng chứng vì phiên bản container chưa chứng minh lịch sử quét hoặc vá trên VM; rubric chốt hai nhãn, còn người thẩm định quyết định chính thức.”

Đường bấm: **Mở sự kiện quay lại và đánh giá lại** → chỉ `feedback`, `allowed_tools`, `event=started`, `event=reevaluate` → **Mở nguồn gốc LIVE-A88-7a163…** → so nội dung/hash với JSON → **Trace gốc** để thấy Qwen chọn công cụ. **Mô tả tiếng Việt và lý do Qwen gốc** giữ raw_reason; phần tiếng Việt khi có chữ ngoài Latin chỉ mô tả phép đọc, không giả làm bản dịch. Lượt 21fe có nháp lab Chờ duyệt, không lấy làm lịch sử REWORK của ca khắc phục `17260523…` bên dưới. SoA đợt chính, zlib1g, checklist và nhãn chuyên gia không đổi; chốt phần minh chứng ReAct tại đây.

## Bàn giao cuối · đối chiếu main 2d94963 · 11/12/2026

**[Bắt đầu bảo vệ](defense/start.html)** → mở luồng A.8.8 trên ứng dụng, hoặc chọn minh chứng đã lưu không cần API. Trang T01/T02, C06, hai cặp khôi phục A.8.13 và hai lượt ReAct nay nằm trong repo; không cần thư mục `work/` của máy cũ. Nguồn/trace có thể tải lại đúng byte và SHA-256. Đây là bản lưu các lượt đã chạy, không phải lượt Qwen hoặc thẩm định mới.

```powershell
Start-Process msedge.exe (Resolve-Path 'docs/defense/start.html').Path
```

### Em biết Agent đánh giá đúng hay sai bằng cách nào?

> “Em đối chiếu từng kết luận với nguồn và rubric đã khóa, rồi tách đề xuất Qwen khỏi quyết định VERIFY. T01 đo trước hạn nên Đạt; T02 đo đúng lúc danh mục hết hạn, Qwen vẫn đề xuất Đạt nhưng VERIFY đổi thành Chưa đủ bằng chứng. Trên năm ca lab, cùng mười tiêu chí, Qwen khớp 7/10 và VERIFY mới 10/10 theo đáp án thiết kế. Hồ sơ vá OS chỉ có dữ liệu container thì vẫn thiếu bằng chứng cho VM. Đây là đối chiếu lab; mức đồng ý chuyên gia được tính riêng khi có phiếu hợp lệ.”

| Ca và đường bấm trên Edge | Agent đã thấy và đề xuất đầu | Căn cứ quyết định kết quả cuối | Mẫu số, nguồn đối chiếu |
| --- | --- | --- | --- |
| [T01 · đúng](defense/a819-catalog-archive.html#T01) → **Nguồn thực sự đưa vào mô hình** → **Đề xuất Qwen, viện dẫn, VERIFY cũ/mới và trace** | Kiểm kê `base-files 12.4+deb12u15`, đúng tài sản `debian-holdout-42`; danh mục cho phép phiên bản đó. Qwen: Đạt. | `effective_at <= finished_at < expires_at`: đo trước hạn một microgiây, VERIFY giữ Đạt. | T01 là một ca trong 5 ca tổng hợp × 2 tiêu chí; dữ liệu, rubric và đáp án khóa trước chạy, tải ở cuối trang. |
| [T02 · Qwen sai, VERIFY phát hiện](defense/a819-catalog-archive.html#T02) → chỉ `finished_at` và `expires_at` → mở trace | Cùng phạm vi/gói/danh mục; Qwen và VERIFY cũ ghi Đạt. | Đo đúng `2026-12-08T13:00:00+00:00`, bằng thời điểm hết hạn. Không có danh mục còn hiệu lực khác, VERIFY mới ghi Chưa đủ bằng chứng; giữ nguyên đề xuất Qwen gốc. | Cùng 10 tiêu chí: Qwen **7/10**, VERIFY cũ **7/10**, VERIFY mới **10/10**. Riêng danh mục **2/5 → 5/5**, quyền ghi **5/5** ở cả ba cột. |
| [A.8.8 · chưa đủ bằng chứng](defense/a88-criterion-archive.html#os_patch_verification) → **Mở phép đọc gốc** | Lượt `a8cb2edc…` có phiên bản gói/nhận diện container, không có bộ hồ sơ vá trên VM. Qwen lần đầu đề xuất Không đạt cho vá OS. | `criterion_rubric_mismatch` chặn đề xuất đầu; nguồn không đủ để xác định bản vá vắng mặt trên VM hợp lệ. Lần sửa và kết luận cuối: Chưa đủ bằng chứng. | Codex chấm kỹ thuật **2/2** tiêu chí, không phải chuyên gia. Phiếu thử nhận **2/2**, cố ý đồng ý **1/2**; nhãn độc lập thật **0/2**, mức đồng ý trống. |

**Đường chính đã mở lại trên Edge:** lượt `17260523-43c4-4b3b-b8da-63e8c7b780ff` → phát hiện `fc582718-ac39-4cff-ad04-d0d3242bfc89` → đầu việc `08fff1c9-7d24-49dd-a9b1-86588b443478` → phê duyệt → biên nhận `1.0.0 → 1.1.0` cùng đích Linux → `REQUEST_REVIEW` → người xác minh ghi **Cải thiện một phần / REWORK**. PDF và Excel tải mới khớp mã đầu việc, phiên bản, nguồn sau, người xác minh và kết luận. Hồ sơ cũ chưa lưu snapshot nguồn hiển thị đúng thiếu hụt, không tạo snapshot hồi tố.

**Dự phòng mở thêm:** [C06: đúng chữ, sai nghĩa](defense/ac06-c06-archive.html) giữ `HUMAN_REVIEW`, ý `report` chưa viện dẫn không suy thành absent; [A.8.13: cặp khớp/sai khác](defense/a813-restore-archive.html) có mã bản sao riêng, tải được tệp dữ liệu và biên nhận để so hash. Các ca lab không thay thẩm định vận hành. Bộ PDF/Excel dự phòng trong repo và video **4 phút 54,36 giây** giữ nguyên.

**Kết quả kiểm tra trạng thái:** AC06 **0/27** nhãn chuyên gia; A.8.8 **0/2**, tỷ lệ và thời lượng chuyên gia trống. Checklist **11/15 PASS**; điều kiện bốn mục còn mở ở [bảng nghiệm thu](ACCEPTANCE.md#điều-kiện-còn-lại-của-bốn-mục-ac--rà-trên-9e27d41). zlib1g vẫn Chờ xác minh, 0 kết luận và 6 tài liệu tham chiếu không đổi hash. Đợt chính: 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu nguồn, 0 thẩm định hiện hành, 0 quyết định áp dụng, SoA dự thảo. Không có đầu vào mới để thay kết luận. Hoãn diễn tập/bấm giờ của Toàn.

**Mở thêm khi thầy hỏi về viện dẫn · 11/12:** [AC06 C06 gốc](http://127.0.0.1:54166/#view=company&assessment=7178c606-6450-43e4-a047-c3b7a95d95d3&employeeRequest=4ab65962-638d-48f4-8153-e2f872ad055c) → [N02 mới trên React](http://127.0.0.1:56785/#view=company&assessment=eb27fb98-d0de-46f0-932c-9c2790cb165c&employeeRequest=df7a13f1-056d-4177-a05e-16fe8217f105) → [A.8.8, báo cáo lưu trữ không cần API](defense/a88-criterion-archive.html#os_patch_verification). Không đổi đường demo chính hoặc video dự phòng; thời gian Toàn diễn tập vẫn để trống.

| Bấm ở đâu | Nói trong khoảng 20–30 giây | Bằng chứng cần chỉ |
| --- | --- | --- |
| N02 → **Kiểm tra viện dẫn Qwen** → **Mở phản hồi Qwen và kiểm tra ý nghĩa gốc** | “Trích đúng chữ chưa có nghĩa là đúng ý. Qwen vẫn đề xuất có hành vi an toàn, nhưng lần đọc kiểm nghĩa chỉ ra câu phủ định việc tránh thao tác. Hồ sơ giữ HUMAN_REVIEW để người thẩm định quyết định; ý chưa viện dẫn không tự tính là thiếu.” | Câu trả lời gốc; đề xuất thô Có ý; Trích có nguyên văn Có; viện dẫn trái ý; hai mã lần gọi. [Số đo đúng mẫu số](NGHIEM_THU_DAO_TAO_A63_A68.md#kiểm-tra-ý-nghĩa-viện-dẫn--11122026). |
| Báo cáo A.8.8 lưu trữ → **Xác minh bản vá hệ điều hành** → **Mở phép đọc gốc** | “Ở đây nguồn chỉ ghi hiện trạng container Debian. Tiêu chí cần bộ hồ sơ vá trên cùng VM đã được duyệt, nên kết luận là Chưa đủ bằng chứng. Đề xuất Không đạt ban đầu đã bị rubric chặn.” | Mã lượt `a8cb2edc…`; hai mã nguồn LIVE; trường `scope`, phiên bản thực đọc; mục Còn thiếu và `criterion_rubric_mismatch`. |

Báo cáo A.8.8 trên dùng đúng JSON đã nghiệm thu, không chạy lại Agent. DB thử của lượt 01/12 đã dọn nên API của lượt đó không còn mở được; trang lưu trữ giữ hai tiêu chí, nguồn/hash, hai đề xuất và đường mở JSON gốc. Không lấy ca này thay lịch sử **Cải thiện một phần / REWORK** của ứng dụng mẫu `1.0.0 → 1.1.0`. Kết quả chuyên gia vẫn AC06 **0/27**, A.8.8 **0/2**.

**Đường bấm mới:** Mở báo cáo lượt này → **Các bước thu bằng chứng** → chỉ dòng **Agent chọn** (lý do/mô tả phép đọc), rồi dòng đánh số có thời điểm, nguồn và kết quả thực thi. Với lý do lẫn tiếng Nga, màn hình ghi rõ mô tả công cụ thay thế; mở **Nguồn viện dẫn và dấu vết gọi công cụ** để đọc nguyên văn JSON. [Nghiệm thu Qwen thật và báo cáo cũ](RA_SOAT_GOP_Y_VA_DEMO_1202.md#giải-thích-chọn-công-cụ-trên-giao-diện--09122026). Luồng phê duyệt/khắc phục/xác minh và thời lượng Toàn tự diễn tập giữ nguyên.

**Bàn giao cập nhật 09/12:** [Qwen thật 19,38 giây, 722 Python, 8/8 PostgreSQL và CI đúng SHA](RA_SOAT_GOP_Y_VA_DEMO_1202.md#cập-nhật-bàn-giao-qwen-thật--09122026). Lượt A.6.1 này minh chứng chạy được mô hình trên môi trường đã phục hồi. Luồng A.8.8 dưới đây giữ nguyên mã lượt và lịch sử xác minh.

**Bản demo tuần 8** · Mã đã nghiệm thu `106584e` · Mốc báo cáo đã lưu `7061fd2`

**Chốt hồ sơ kỹ thuật ngày 01/12/2026** · Bản kiểm thử cuối `b32b024`

[Kịch bản 5 phút](#kịch-bản-5-phút) · [Báo cáo ReAct A.8.8](a8-results/a88-react-ui-acceptance-2911.json) · [Đối chiếu A.8.19](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [Ca chặn sai A.8.16](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md#2-hai-lượt-a816-của-cùng-một-ca)

[SoA dự thảo đợt chính](a8-results/soa56-defense-draft-2911.json) · [SoA thử ba control](a8-results/soa-three-lab-controls-1201.json) · [A.8.13 và trạng thái thẩm định](#a813--thẩm-định-khi-thêm-nguồn) · [Kiểm thử PostgreSQL](#kiểm-thử-postgresql-bản-demo) · [Đầu vào và người phụ trách](#đã-xong--minh-chứng--còn-chờ-ai) · [Nhật ký tuần 8](../ke_hoach_nhat_ky_tuan/TUAN_08.md)

**Minh chứng bổ sung tuần 9** · [A.6.3/A.6.8 trên React](NGHIEM_THU_DAO_TAO_A63_A68.md) · [M1–M4 trên 20 doanh nghiệp tổng hợp](KIEM_CHUNG_M1_M4_TUAN_09.md#hai-mươi-doanh-nghiệp--seed-91211) · [Biên nhận công cụ báo thành công nhưng đo lại chưa đạt](defense/a88-false-success-receipt.json) · [Bảng AC01–AC15](ACCEPTANCE.md)

| Minh chứng | Kết quả và phạm vi |
| --- | --- |
| **A.8.8 · ReAct qua React** | Lượt Edge `032917c6-262d-4d02-af28-88ed8adfa387` đọc nguồn đã lưu, chọn hai phép đọc trực tiếp trên container Debian `08b11382ce92` và xuất báo cáo cùng mã lượt. Hai nguồn LIVE có thời điểm, mã tài sản và SHA-256. Kết luận **Chưa đủ bằng chứng** vì thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM. Đồ thị **19,360 s**, thao tác Edge sau đăng nhập **22,711 s**. [Báo cáo gốc](a8-results/a88-react-ui-acceptance-2911.json) |
| **A.8.8 · Khắc phục và xác minh** | Lượt `17260523-43c4-4b3b-b8da-63e8c7b780ff` nối báo cáo với phát hiện và đầu việc. Công cụ đo **1.0.0 → 1.1.0** trên cùng đích Linux. Agent ghi `REQUEST_REVIEW`. Người xác minh ghi **Cải thiện một phần** và chuyển sang **REWORK**. [Hồ sơ và ba mã truy vết](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) |
| **A.8.19 · Đối chiếu kỹ thuật** | **3/3** tình huống khớp ở phép kiểm một gói `base-files`. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Tham chiếu dùng `dpkg-query` kết hợp so danh mục. Chưa tổng hợp cấp control. [Báo cáo hai bên](a8-results/a819-debian-comparison-2911/comparison.json) |
| **A.8.19 · ReAct qua React** | Lượt Edge `c35d3acc-e41a-42d8-a960-1ab7d1797073`. Qwen2.5:7b chọn đọc danh mục đã khóa rồi chọn đo `base-files` trực tiếp. Phiên bản `12.4+deb12u15` khớp danh mục. Kết quả chỉ áp dụng cho tiêu chí đại diện của một gói. [Báo cáo và trace](a8-results/a819-react-ui-1130.json) |
| **A.8.19 · Hiệu lực danh mục tại VERIFY** | Hồi quy 4 ca cũ khớp **8/8 tiêu chí**. Trên 5 ca tổng hợp mới, Qwen và VERIFY cũ khớp **2/5** tiêu chí danh mục, VERIFY mới khớp **5/5**. Quyền ghi đạt **5/5** ở cả ba cột. [Minh chứng và lệnh chạy lại](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#nghiệm-thu-trên-năm-ca-mới-về-hiệu-lực-danh-mục--08122026) |
| **A.8.16 · Cổng rubric** | Hai lượt của cùng một ca. Qwen đọc ngưỡng 0 và `delivery=failed` nhưng đề xuất thiếu bằng chứng. Rubric xác định hai tiêu chí được thử không đạt. Cổng lưu `RubricConclusionMismatch` và để trống kết luận. [Bảng truy vết](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Chấm chuyên gia · Edge A.8.8** | **0/2 tiêu chí có nhãn hợp lệ**. Số khớp trên số tiêu chí có nhãn hợp lệ và tỷ lệ khớp để trống. ZIP đã xác minh hash, rubric và hai dòng phiếu trống. [Trạng thái nhận phiếu](archive/verification/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#gửi-người-chấm) |
| **Chấm chuyên gia · Bộ bốn ca A.8.8** | **0/4 ca có nhãn độc lập hợp lệ**, tỷ lệ để trống. [Trạng thái bộ bốn ca](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) |
| **Đối chiếu AI tham khảo · Hai tiêu chí Edge A.8.8** | Codex đã biết kết quả Agent. Đã chấm **2/2 tiêu chí**, khớp căn cứ thiếu bằng chứng **2/2** khi đối chiếu lý do cấp control. Agent có **0 cặp nhãn cấp tiêu chí** để so trực tiếp. [Bảng từng tiêu chí](archive/verification/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex) |
| **A.8.8 · Kết luận từng tiêu chí, lượt mới** | Lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5` lưu hai kết luận **Chưa đủ bằng chứng**, viện dẫn lần lượt bản kiểm kê dùng cảnh báo mô phỏng và hai phép đọc hiện trạng Debian. Đề xuất **Không đạt** cho vá OS ở lần đầu bị chặn. Qwen sửa ở lần thử lại. Chưa có phiếu chuyên gia của lượt mới. [Bảng nghiệm thu](verification/NGHIEM_THU_KET_LUAN_TIEU_CHI_A88.md) · [JSON](a8-results/a88-criterion-edge-1201.json) |
| **Chấm độc lập · Lượt A.8.8 mới** | ZIP đã khóa ba nguồn và rubric của chính lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5`. Đã thử tiếp nhận phiếu hợp lệ và sai hash bằng fixture. Hiện **0/2 tiêu chí có nhãn hợp lệ**, số khớp và tỷ lệ để trống. [Hướng dẫn nhận phiếu và bảng đối chiếu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) |
| **Kiểm thử PostgreSQL · Bản chốt tuần 8** | Chạy bù tại `2199858`, **8/8 bài đạt** trong 11,64 giây trên DB thử cô lập. [Lệnh chạy và kết quả](#kiểm-thử-postgresql-bản-demo) |
| **Đối chiếu AI tham khảo · A.8.8** | Codex khớp **4/4** với luật và **4/4** với pipeline Qwen trên bộ bốn ca. Codex đã xem kết quả máy. [Bảng đối chiếu](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md#đối-chiếu-ai-tham-khảo-trên-4-ca-a88) |
| **Lịch sử nghiên cứu** | **214/216 lượt trên 108 ca** khớp đáp án thiết kế. Có **17/18 mã có đủ 12/12 lượt khớp**. A.8.16 đạt **10/12**, hai lượt còn lại bị chặn và để trống kết luận. Mẫu gồm pipeline với cổng rubric và Qwen. [Cách đếm và CSV gốc](RA_SOAT_GOP_Y_VA_DEMO_1202.md#đối-chiếu-và-chốt-bước-tiếp-theo-ngày-0412) |

## A.8.13 · Thẩm định khi thêm nguồn

Đợt thử dùng DB cô lập `iso_acceptance_03147019efa5`. Quyết định giữ A.8.13 ở phạm vi áp dụng được ghi riêng trong đợt thử. Bảng sau theo ba bản SoA đã tải từ Edge.

| Mốc | Thẩm định hiện hành | Kết luận trong hồ sơ | Dòng còn chặn |
| --- | --- | --- | ---: |
| Đã lưu thẩm định trên nguồn đầu | Có | **Chưa đủ bằng chứng**. | **55** |
| Thêm biên nhận khôi phục và tải lại | Không. Phiên bản bộ nguồn đã đổi, A.8.13 phát sinh `review_missing`. | Giữ kết luận cũ **Chưa đủ bằng chứng** trong lịch sử. Cột kết quả hiện hành hiển thị **Chưa đánh giá**. | **56** |
| Người xác minh thử thẩm định lại | Có. Tiêu chí khôi phục viện dẫn cả hai nguồn, chặn `review_missing` được gỡ. | Vẫn **Chưa đủ bằng chứng** cho phạm vi vận hành. | **55** |

Tính hiện hành cho biết kết luận đã được ghi trên bộ nguồn nào. Kết luận tuân thủ cho biết bộ nguồn đó chứng minh được đến đâu. Rubric vẫn chờ xác nhận và API từ chối duyệt toàn SoA với HTTP 409. [Biên bản, mã nguồn và SHA-256](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md) · [Truy vết API và ba dòng SoA](a8-results/a813-review-revalidation-1201.json)

## Kiểm chứng tự động trên ca lab

Hai bộ ca A.8.8 dùng nguồn mô phỏng, đáp án thiết kế đã khóa và rubric `a88-collab-rubric-v1`. Cột Qwen chỉ đếm tiêu chí được giao cho mô hình. Cột pipeline đếm toàn bộ tiêu chí.

| Mốc | Qwen lần đầu khớp | Rubric chốt trực tiếp | Pipeline khớp | Minh chứng |
| --- | ---: | ---: | ---: | --- |
| Sáu ca cũ trước sửa | 11/12 | 0 | 11/12 | [Kết quả gốc](archive/verification/KIEM_CHUNG_TU_DONG_A88_LAB_1201.md) |
| Sáu ca cũ sau sửa phép đo | 10/12 | 0 | 10/12 | [Trace](a8-results/a88-criterion-lab-original-after-1201.json) |
| Bốn ca mới sau sửa phép đo | 7/8 | 0 | 7/8 | [Trace](a8-results/a88-criterion-lab-new-after-1201.json) |
| Sáu ca cũ ở `106584e` | **7/7** | **5** | **12/12** | [Báo cáo gốc](a8-results/a88-criterion-lab-original-rule-final-1201.json) |
| Bốn ca mới ở `106584e` | **5/5** | **3** | **8/8** | [Báo cáo gốc](a8-results/a88-criterion-lab-new-rule-final-1201.json) |

Ca **A88-LAB-06** có biên nhận `WEB-2add1eac108e3d6fb5b0d95efc8cba91` báo thực thi thành công. Phép đo sau `WEB-e6930a83359fee2494cd01ede7c892fd` được xác nhận đúng VM mô phỏng `A88-FIXTURE-VM-06`, đúng bản vá `FIXTURE-DEB-001` và đo sau khi thực thi. Giá trị `patch_present: false` xác nhận bản vá vắng mặt, nên rubric yêu cầu **Không đạt**. Ở **A88-POST-03**, hồ sơ có biên nhận nhưng thiếu phép đo sau. Ở **A88-POST-04**, phép đo đến từ VM khác. Rubric chốt **Chưa đủ bằng chứng** cho hai ca đó. [Bảng trước–sau đầy đủ và trace](archive/development/HOI_QUY_THIEU_BANG_CHUNG_A88_1201.md)

Ở mốc cuối, cả hai bộ có **0 đề xuất bị chặn, 0 tiêu chí chuyển rà**. Lượt Edge hồi quy `516d3840-80d0-4f6a-b238-7ba73f90ed85` mở và tải JSON chứa hai kết luận **Chưa đủ bằng chứng**. Đồ thị chạy **8,625 giây**, thao tác Edge **11,307 giây**. Hiệu lực vá OS trên VM thật còn chờ nghiệm thu. Chấm độc lập của lượt đã khóa vẫn **0/2**, tỷ lệ để trống. [Báo cáo Edge hồi quy](a8-results/a88-edge-rule-final-1201.json)

## A.8.19 · Bảng đã kiểm với báo cáo gốc

Ba ca dùng cùng bản sao Debian `9ba9bb4b1851`. Hash trạng thái gói và OS giữ nguyên qua lượt đo. Đã đối chiếu hash danh mục đã khóa, mã tài sản, phiên bản thực đo, mã nguồn Agent viện dẫn và kết quả của cả hai bên.

| Tình huống | Phiên bản cài | Phiên bản duyệt | Agent / tham chiếu | Toàn đồ thị | Lệnh đọc qua Docker |
| --- | --- | --- | --- | ---: | ---: |
| Được duyệt | `12.4+deb12u15` | `12.4+deb12u15` | Đạt / Đạt | 7,875 s | 0,109 s |
| Ngoài danh mục | `12.4+deb12u15` | `12.4+deb12u14` | Không đạt / Không đạt | 3,094 s | 0,094 s |
| Thiếu danh mục | `12.4+deb12u15` | Thiếu | Chưa đủ bằng chứng / Chưa đủ bằng chứng | 3,078 s | 0,063 s |

Ba tình huống khớp **3/3**. Agent báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Để truy vết ca **Được duyệt**, tìm `LAB-72cf7d3ce3491d5f9a8b` trong `cases[0].agent.validated_evidence_ids`. Bản thu Agent ghi `Status: install ok installed` và `Version: 12.4+deb12u15`. `cases[0].reference.raw` ghi cùng gói và phiên bản qua `dpkg-query`. Hai bên dùng bản sao `9ba9bb4b1851` và cùng hash danh mục. [Báo cáo gốc hai bên](a8-results/a819-debian-comparison-2911/comparison.json) · [Bản thu Agent](a8-results/a819-debian-comparison-2911/approved-agent-source.json)

Hai cột thời gian đo các đoạn khác nhau. Báo cáo chỉ trình bày thời gian từng bên trong phạm vi đo tương ứng. [Quy tắc ánh xạ và lệnh chạy lại](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md)

## Kịch bản 5 phút

**Video demo có thuyết minh tiếng Việt · 4 phút 54,36 giây.** [Xem trên YouTube](https://youtu.be/jIyFGoDJbEg) · [Bản dự phòng trên Google Drive](https://drive.google.com/file/d/18v1c_B6pmHSr5DdQAtPMwNYQdbphmwf3/view?usp=sharing)

Đoạn **Các bước thu bằng chứng** từ **0:33,60 đến 0:57,60** trình bày hai lượt A.8.8. Video tiếp tục với ca khắc phục ứng dụng mẫu, đầu việc `zlib1g`, đối chiếu A.8.19 và ca chặn sai A.8.16. Bản ghi gốc dài **4 phút 49,32 giây** và kết quả kiểm được giữ cục bộ trong `work/a88-demo-bao-ve-0142986/`. Thời lượng Toàn tự diễn tập vẫn để trống ở cuối kịch bản.

Mở trước báo cáo A.8.8, đầu việc `zlib1g`, trang Edge đặt T01–T02 cạnh nhau và trace A.8.16. Bài nói dự kiến đến 4:30, còn 30 giây dự phòng mở tab. Đoạn zlib1g rút từ 65 còn 40 giây. H08 và H03 chuyển sang phần hỏi thêm. Video 4 phút 54,36 giây dùng khi cần trình bày bằng bản ghi. [Bắt đầu bảo vệ](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff) · [Tab zlib1g](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707)

| Mốc | Bấm ở đâu | Nói gì | Mở bằng chứng nào |
| --- | --- | --- | --- |
| **0:00–0:45 · A.8.8, thu nguồn và phát hiện** | Bấm **Mở báo cáo lượt này** → **Các bước thu bằng chứng** → **Mở phát hiện của lượt này**. | “Agent chọn đọc biên nhận, đo phiên bản gói rồi đọc nhận diện Debian trong LangGraph. Phát hiện ứng dụng mẫu đang ở 1.0.0, dưới mức 1.1.0 của rubric lab.” | Ba bước thu, nguồn LIVE và [trace lượt 17260523](a8-results/a88-react-retained-draft-1130.json). |
| **0:45–1:25 · Phê duyệt** | Mở **Cập nhật ứng dụng mẫu Linux theo rubric lab** và bung **Lịch sử phát hiện và chuyển trạng thái**. | “Hệ thống lập đầu việc từ phát hiện. Chuyên viên duyệt đích Linux và giao người thực hiện.” | Dòng `approve`, người duyệt và chuyển `PENDING_APPROVAL → NOT_STARTED`. |
| **1:25–2:30 · Đo lại và xác minh** | Bấm **Tải biên nhận cập nhật JSON**, chỉ phép đo lại trên thẻ rồi bung **Lịch sử xác minh**. | “Công cụ lab cập nhật và đọc lại trên cùng đích. Phiên bản từ 1.0.0 lên 1.1.0. Agent đề nghị `REQUEST_REVIEW`. Người xác minh kết luận Cải thiện một phần / REWORK vì còn thiếu lịch sử quét định kỳ và hồ sơ vá OS trên VM.” | [Biên nhận](a8-results/a88-react-remediation-receipt-1130.json), `before.version`, `after.version`, `binding.environment_id`, nguồn sau và dòng `verify`. [PDF trang 3](a8-results/a88-react-remediation-verified-1130.pdf#page=3). |
| **2:30–3:10 · zlib1g, hồ sơ riêng** | Mở biên nhận trong **Bằng chứng sau khắc phục** và bảng từng CVE trong **Tài liệu tham chiếu · 6**. | “Cập nhật một gói làm số cảnh báo khớp giảm từ 3 xuống 1. MiniZip vẫn mở ở cấp gói nguồn, nên tổng số dòng vẫn 53/49/3. Đầu việc đang Chờ xác minh.” | Biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` và [bảng trước–sau](#đoạn-nói-30-giây-về-zlib1g). |
| **3:10–3:30 · A.8.19, làm sao biết đúng hay sai** | Mở T01 và T02 cạnh nhau. | Dùng [đoạn nói 20 giây về hiệu lực danh mục](#đoạn-nói-20-giây-về-hiệu-lực-danh-mục). | `finished_at`, `expires_at` và ba cột kết quả trên bộ mới. |
| **3:30–3:55 · A.8.16, minh họa rubric chặn sai** | Mở trace A.8.16, chỉ dữ kiện và kết quả cổng rubric. | “Ngưỡng bằng 0 và gửi cảnh báo thất bại đã đủ dữ kiện. Qwen báo thiếu bằng chứng ở hai lượt của cùng một ca, nên rubric chặn cả hai.” | `delivery=failed` và `RubricConclusionMismatch`. [Trace A.8.16](a8-results/a816-truy-vet-2911-excerpt.json). |
| **3:55–4:30 · Chốt phạm vi** | Quay về bảng kết quả đầu trang. | “A.8.19 đo mức khớp đáp án khóa trên ca lab. A.8.8 chấm độc lập theo phiếu hợp lệ, hiện 0/2. Hồ sơ REWORK cần thêm bằng chứng quét và vá OS.” | [Hồ sơ giao chấm](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) và lịch sử xác minh A.8.8. |

Nếu sắp hết giờ, lướt qua zlib1g bằng bảng từng CVE rồi sang T01–T02. Giữ phép đo trước–sau và kết luận REWORK trong luồng chính.

**Dự phòng** — Ứng dụng mẫu mở lần lượt [trace](a8-results/a88-react-retained-draft-1130.json) → [biên nhận](a8-results/a88-react-remediation-receipt-1130.json) → [PDF trang 3](a8-results/a88-react-remediation-verified-1130.pdf#page=3) hoặc [Excel, trang Verification](a8-results/a88-react-remediation-verified-1130.xlsx). Với zlib1g, dùng [bảng trước–sau và căn cứ MiniZip](A88_DOI_CHIEU_DEBIAN_1201.md#đối-chiếu-kỳ-0412-trên-cùng-snapshot-tracker).

**Bấm giờ diễn tập** — Toàn bấm từ câu mở đầu đến hết câu kết, gồm cả đổi tab và mở bằng chứng. Ngày ______ · Thời lượng nói và thao tác ______ phút ______ giây · Đoạn cần lược ______. Mốc **23,448 giây** đã lưu là thời gian thao tác từ bấm đánh giá đến tải JSON của lượt ReAct.

### Agent đúng đến đâu — Đoạn benchmark 40 giây

Mở khi thầy hỏi về M4. Các mốc tính từ lúc bắt đầu trả lời phần này.

| Mốc | Bấm và chỉ trường | Lời thoại |
| --- | --- | --- |
| **0–14 giây** | Mở [trace H08](defense/m4-91211-regression.json#L480). Chỉ `case.facts` với `reporting_channel=false` và `verified_response=false`. Kéo đến [`after`](defense/m4-91211-regression.json#L540), chỉ hai `evidence_ids` và hai trường `rule_status`, `prediction` cùng ghi `NON_COMPLIANT`. | “H08 có hai phép kiểm không đạt và đủ viện dẫn. Rubric kết luận Không tuân thủ, nên cổng giữ kết luận này dù Qwen báo thiếu.” |
| **14–26 giây** | Mở [trace H03](defense/m4-91216-paired.json#L408). Chỉ `training_completion_age_days=-1`, `training_score=-1` và `after_tool.source_ids`. Ở [`after`](defense/m4-91216-paired.json#L458), đối chiếu `proposed_evidence_ids: []`, `rule_status: NON_COMPLIANT` và `prediction: INSUFFICIENT_EVIDENCE`. | “H03 đọc đủ hai dữ kiện, nhưng Qwen bỏ viện dẫn. Cổng giữ Chưa đủ bằng chứng để rà soát.” |
| **26–40 giây** | Mở [bảng kết quả bộ mới](DOI_CHIEU_M4_TRUOC_SAU_91216.md). Chỉ hai hàng **Kết luận M4 khớp đáp án** và **Đề xuất Qwen khớp đáp án**. | “Hồi quy bộ cũ tăng từ 100 lên 120 trên 120 ca. Bộ mới tăng từ 27 lên 35 trên 36 ca. Qwen trả cùng kết luận và viện dẫn ở hai lượt.” |

Nếu thầy hỏi mẫu số, chỉ **9/9 báo thiếu đúng** ở cả hai lượt trên ca thật sự thiếu trường hoặc có nguồn mâu thuẫn. Trong **21 ca áp dụng và đủ bằng chứng**, báo thiếu nhầm giảm từ **3/21 xuống 1/21**. Sáu ca ngoài phạm vi được đếm riêng. Bộ 120 ca dùng kiểm tra hồi quy sau sửa. Bộ 36 ca mới đã khóa snapshot, rubric và đáp án trước khi chạy, dùng cùng Qwen và cấu hình. [Bảng hồi quy 120 ca](archive/experiments/HOI_QUY_CONG_M4_91211.md) · [Bảng 36 ca và ba SHA-256](DOI_CHIEU_M4_TRUOC_SAU_91216.md) · [Trace H08 trước sửa](defense/m4-91211-audit.json#L289)

**Khi thầy hỏi Agent có thể quay lại sau VERIFY không (20–30 giây).** Mở [hai lượt ReAct cùng d907ca3](defense/a88-react-archive.html) trên Edge, chọn **Lượt thử có hướng dẫn dừng sớm** và xem bảng lần gọi công cụ cùng **Trace gốc: quyết định Qwen, nguồn, rubric và VERIFY** của lượt `2f5af8fe-16db-49d0-8ca6-78841f74a35f`. Chỉ dòng **1. Trước VERIFY**, công cụ **Đọc biên nhận kiểm tra**, rồi dòng **2. Sau VERIFY**, công cụ **Đo phiên bản gói Debian** và nguồn `LIVE-A88-7a1634a4247b3b3f7c05`. Mở **Mở sự kiện quay lại và đánh giá lại**, chỉ `event=started`, `reason=verify_insufficient` và `event=reevaluate`; kết quả từng tiêu chí ghi phần còn thiếu sau đánh giá lại.

> Ở ca thử có hướng dẫn dừng sớm, Agent đọc biên nhận rồi chuyển sang VERIFY. Khi VERIFY báo thiếu, Agent gọi thêm công cụ đo phiên bản gói Debian. Nguồn LIVE bổ sung cho biết gói đang cài. Hai tiêu chí vẫn chưa đủ bằng chứng vì còn thiếu lịch sử quét đúng kỳ và hồ sơ đo trước sau khi vá trên cùng máy ảo.

Bản lưu mở trực tiếp sau khi DB thử đã dọn. Cặp hiện dùng là `21fe76c8…` và `2f5af8fe…`, cùng `d907ca3`; hai lượt `80e8b9f4…`/`5ae5ab4e…` ngày 05/12 giữ riêng trong phần lịch sử, không xóa trace cũ. Chỉ ca có hướng dẫn dừng sớm chứng minh vòng quay lại trong hai điều kiện này. Video cũ giữ nguyên hai lượt lúc ghi hình, không sửa hồi tố. [Cấu hình và minh chứng cùng SHA](IMPLEMENTATION_STATUS.md#chốt-cặp-react-cùng-sha-d907ca3--11122026)

**Cách nói về mẫu số.** Tỷ lệ khớp chuyên gia tính trên số tiêu chí có phiếu hợp lệ, hiện **0/2** nên tỷ lệ để trống. Báo thiếu đúng tính trên các ca tham chiếu xác nhận thiếu, **1/1** ở phép kiểm gói A.8.19. Báo thiếu nhầm tính trên các ca tham chiếu xác nhận đủ, **0/2** trong cùng phép kiểm. **3/3** là số tình huống khớp trong phạm vi một gói.

### Đoạn nói 20 giây về hiệu lực danh mục

Mở [T01/T02 đã lưu trong repo](defense/a819-catalog-archive.html) bằng Edge (không cần API). Chỉ cùng `effective_at` và `expires_at` ở hai bên, rồi chỉ `finished_at` và nhãn **VERIFY mới**. [Kết quả bộ ca mới và lệnh tạo lại trang](NGHIEM_THU_GOI_VA_QUYEN_A819_1201.md#nghiệm-thu-trên-năm-ca-mới-về-hiệu-lực-danh-mục--08122026)

> “Hai ca cùng danh mục. Trước hạn một microgiây thì Đạt, đúng lúc hết hạn thì Chưa đủ bằng chứng. Trên cùng năm ca tổng hợp, Qwen gốc khớp 7/10, VERIFY cũ 7/10, VERIFY mới 10/10 tiêu chí.”

Mốc hồi quy bốn ca cũ là **8/8**. Chấm độc lập A.8.8 theo phiếu riêng và đang có **0/2 nhãn hợp lệ**.

### Đoạn nói 30 giây về zlib1g

Dùng lời ở mốc **2:30–3:10**. Trong **Tài liệu tham chiếu · 6**, mở `doi-chieu-zlib1g-1201-1204.json` để chỉ hai CVE chạm mốc sửa và `CVE-2023-45853` còn mở ở cấp nguồn. Khi hỏi thêm, mở `a88-zlib1g-minizip-scope-1204.json` để chỉ phạm vi đúng gói nhị phân `zlib1g:amd64` bản `1:1.2.13.dfsg-1+deb12u1`. [Căn cứ gói nhị phân](A88_DOI_CHIEU_DEBIAN_1201.md#xác-định-phạm-vi-cve-2023-45853-trên-gói-nhị-phân)

### Minh chứng mở thêm khi thầy hỏi

- **A.8.13** · [Mở cặp tệp khớp/sai khác](defense/a813-restore-archive.html), chỉ mã bản sao riêng, hash dữ liệu và hash JSON biên nhận; sau đó xem dấu vết khi thẩm định cũ cần rà lại. [Hồ sơ A.8.13 và SoA lab](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md)
- **A.8.15** · Chỉ cùng mã sự kiện ở log nguồn và biên nhận máy thu, rồi mở dòng SoA. [Hồ sơ giao nhận log và SoA lab](archive/verification/NGHIEM_THU_NHAT_KY_A815_1201.md#từ-sự-kiện-máy-thu-đến-dòng-soa--08122026)
- **A.6.3/A.6.8** · Mở báo cáo đã lưu để chỉ lần đầu 1/3 ý, kiểm tra lại 3/3 ý và thẩm định của người đánh giá thử. [Báo cáo đào tạo tổng hợp](defense/a63-a68-training-report.json) · [Biên bản nghiệm thu](NGHIEM_THU_DAO_TAO_A63_A68.md)

### Lệnh mở demo

Bản đã nghiệm thu từ thư mục gốc `main` đang mở trên cổng 57631. Bản xuất mới từ Edge nằm trong `work/main-a88-1203/final-files`. Hồi quy ghi hồ sơ mới trong DB thử riêng và lưu PDF/Excel tại `work/main-a88-1203/isolated-verified`. [Mở demo trên main](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff) · [Biên bản nghiệm thu](RA_SOAT_GOP_Y_VA_DEMO_1202.md#nghiệm-thu-a88-trực-tiếp-từ-main)

Bấm **Mở báo cáo lượt này** → **Mở phát hiện của lượt này** → **Cập nhật ứng dụng mẫu Linux theo rubric lab**. Trong lịch sử, chỉ lần duyệt, nguồn đo lại cùng đích Linux và kết luận **Cải thiện một phần / REWORK**. Ngày 02/12 đã mở lại đúng hồ sơ trên Edge từ worktree sạch ở `7584861`. Thời gian mở, tải và quay về báo cáo là **2,393 giây**. Ngày 03/12 đã mở lại trên Edge, tải PDF/Excel và quay về đúng lượt. Lần mở lại đo **3,099 giây thao tác UI** và **2,199 giây tải PDF/Excel** theo script kiểm tra. Ô thời lượng nói và thao tác của buổi diễn tập còn trống.

Ngày 08/12 đã mở lại đúng hồ sơ lab ở cổng 57631. Edge đọc trace, tải biên nhận cùng đích Linux, mở phê duyệt và kết luận REWORK, xác nhận zlib1g vẫn Chờ xác minh và mở T01–T02 cạnh nhau. Video dự phòng đọc được ở thời lượng **4 phút 54,36 giây**.

Bộ [PDF](a8-results/a88-react-remediation-verified-1130.pdf#page=3) và [Excel](a8-results/a88-react-remediation-verified-1130.xlsx) trong Git đều mở được trực tiếp và dùng cùng ba mã truy vết.

Khi API demo chưa chạy, mở PowerShell tại thư mục gốc `D:/AI_Agent_ISO27001`. Cần PostgreSQL cục bộ giữ DB thử, cấu hình `.env`, biên nhận và kho bằng chứng gốc của DB thử, cùng tài khoản demo đã có. Nếu chưa cài dependency frontend, chạy `npm.cmd --prefix frontend-react ci`. Giữ cửa sổ chạy lệnh khi mở demo.

```powershell
$demoPort = 57631
$receipt = Get-Content -LiteralPath 'work/a88-react-handoff-1130.json' -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
if ($receipt.database -notmatch '^iso_acceptance_[a-f0-9]{12}$') { throw 'Sai mã DB thử.' }
if (!(Test-Path -LiteralPath "work/$($receipt.database)/evidence-originals" -PathType Container)) { throw 'Thiếu kho bằng chứng DB thử.' }
if (!(Test-Path -LiteralPath 'frontend-react/dist/index.html' -PathType Leaf)) {
  npm.cmd --prefix frontend-react run build
  if ($LASTEXITCODE -ne 0) { throw 'Build frontend thất bại.' }
}
$receipt.retained_a88_draft.port = $demoPort
$copy = "work/a88-react-handoff-resume-$demoPort-$(Get-Date -Format yyyyMMdd-HHmmssfff).json"
$json = $receipt | ConvertTo-Json -Depth 100
[IO.File]::WriteAllText((Join-Path (Get-Location) $copy), $json, [Text.UTF8Encoding]::new($false))
& .\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --resume-a88-draft $copy
```

Nếu chọn cổng khác, đổi số cổng trong URL demo. Để chạy lượt thử mới với Docker lab, PostgreSQL và Ollama, dùng [lệnh nghiệm thu cô lập từ thư mục gốc](RA_SOAT_GOP_Y_VA_DEMO_1202.md#lệnh-tái-hiện-từ-thư-mục-gốc).

## Kiểm thử PostgreSQL bản demo

Ngày 01/12/2026, chạy lại tại HEAD `b32b024cac79f53c87c156969f4439167040dced`. Dùng container `pgvector/pgvector:pg16` tạm, dữ liệu trên tmpfs và cổng loopback động. Cấu hình ba biến `TEST_*_DATABASE_URL` cho các vai trò migration, app và evaluator trong DB `compliance_ai_test`.

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m alembic upgrade head
& .\.venv\Scripts\python.exe -X utf8 -m pytest -v -ra tests/test_postgres.py
```

Alembic hoàn tất. **8 bài đạt trong 9,42 giây**, 0 lỗi, 0 bỏ qua. Container thử đã dọn. Log lưu cục bộ tại `work/postgres-week8-b32b024-1201.log`. Dùng lại kết quả đã lưu trên cùng mốc mã gồm 655 bài pytest mặc định, frontend lint/build và hai ca Edge A.8.13/ba control đều đạt. [Biên bản kiểm thử giao diện](archive/verification/NGHIEM_THU_THAM_DINH_LAI_A813_1201.md)

Mốc kiểm thử trước đó `7061fd2` đạt 8/8 trong 9,47 giây. Log tương ứng ở `work/postgres-week8-demo-final-1201.log`.

Đã chạy bù trên bản `21998584abfcf80d59d77ad6bf7227e94392050d` với cùng cấu hình DB thử. Lệnh `python -X utf8 -m pytest -q --tb=short tests/test_postgres.py` trả **8 đạt trong 11,64 giây**. DB thử đã dọn. Log mới tại `work/postgres-week8-2199858-1201.log`.

## Đã xong · Minh chứng · Còn chờ ai

| Yêu cầu | Đã làm | Minh chứng | Còn chờ ai và đầu vào |
| --- | --- | --- | --- |
| ReAct trong LangGraph chính | Qwen chọn công cụ đọc, nhận quan sát và chọn bước tiếp theo từ cùng nút React ở A.8.8 và A.8.19. | [Luồng LangGraph](NGHIEM_THU_REACT_LANGGRAPH.md) · [Trace A.8.8](a8-results/a88-react-retained-draft-1130.json) | Các phép đọc trực tiếp đã nghiệm thu giới hạn ở phạm vi lab đã khóa. |
| Hành động có duyệt, đo lại và xác minh | Đã nối lượt ReAct đến đầu việc, biên nhận **1.0.0 → 1.1.0**, `REQUEST_REVIEW` và **Cải thiện một phần / REWORK**. | [Hồ sơ chính](#hồ-sơ-giữ-lại-để-chuyên-viên-duyệt) · [Kỳ kiểm kê lab 06/12](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#kỳ-riêng-ngày-06122026) | Chờ hồ sơ quét định kỳ trên đúng phạm vi vận hành. Quản lý lab cung cấp VM, mã bản vá và phiếu duyệt. Khi đủ bằng chứng, người thực hiện gửi lại để người xác minh ghi kết luận mới. |
| Đối chiếu độc lập | Đã kiểm ba nguồn, rubric, manifest, hướng dẫn và phiếu trống của lượt `a8cb2edc`. | [Gói và quy trình nhận phiếu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md) | Toàn gửi riêng cho người có chuyên môn chưa xem kết quả lượt này. Chưa thấy phiếu thật, **0/2 nhãn hợp lệ**. Số khớp, tỷ lệ, số báo thiếu đúng/nhầm và thời gian người chấm để trống. Hai phiếu fixture dùng để thử tiếp nhận. |
| Đối chiếu kỹ thuật và giải thích sai lệch | A.8.19 khớp **3/3** tình huống ở phép kiểm một gói Debian. A.8.16 có hai lượt cùng ca bị chặn vì Qwen kết luận trái rubric. | [Phép kiểm gói](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [Truy vết A.8.16](archive/verification/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md) | Giảng viên hoặc nhóm xác nhận thiết bị, phép kiểm, tên và phiên bản model nếu cần đối chứng. Quản lý lab xác nhận đích và quyền. |
| Demo trực quan trong 5 phút | Đã bấm lại luồng trên Edge và mở bộ dự phòng gồm trace, biên nhận, PDF và Excel. | [Kịch bản và cách bấm giờ](#kịch-bản-5-phút) | Toàn diễn tập trọn lượt và điền thời lượng nói và thao tác thực tế. |
| Thẩm định nguồn vận hành | Đã lập yêu cầu nguồn và kiểm thử thẩm định A.8.13, A.8.15, A.8.19. | [Hồ sơ ba control](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) | **IT vận hành** cung cấp log sao lưu theo kỳ, biên bản khôi phục đúng hệ thống và căn cứ RPO/RTO cho A.8.13. **IT/SOC** cung cấp cấu hình, bản ghi từ máy thu thật và chính sách lưu giữ cho A.8.15. **IT quản trị phần mềm** cung cấp danh mục còn hiệu lực, cấu hình quyền, kiểm kê cùng tài sản và log cài đặt hoặc phiếu thay đổi cho A.8.19. |
| SoA 56 control | Đã rà lại đợt chính bằng kết nối PostgreSQL chỉ đọc ngày 01/12. SoA vẫn là dự thảo. | [SoA đợt chính](a8-results/soa56-defense-draft-2911.json) · [Ma trận nguồn và bộ phận phụ trách](archive/development/PHIEU_THU_NGUON_38_2911.md) | **37/56** thiếu nguồn ngoài preset, **56** dòng chờ quyết định áp dụng, **0** thẩm định hiện hành. Kho tiếp nhận có 56 manifest trống. **Nhân sự/ATTT** cung cấp hợp đồng hoặc phụ lục thay thế A.6.2 có điều khoản ATTT, ngày hiệu lực, phạm vi và căn cứ ký. **Người đánh giá** thẩm định trên bộ nguồn hiện hành. **Người phụ trách ISMS** xác nhận rubric và ghi quyết định áp dụng. |

**Kiểm kê lab ngày 06/12** — Đã xác minh bản thu đúng kỳ theo tài sản, thời điểm và SHA-256. Phạm vi là kiểm kê gói Debian với cảnh báo mô phỏng. [Bảng theo dõi, phép đối chiếu và vị trí JSON/log](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#kỳ-riêng-ngày-06122026)

**Câu hỏi để Toàn gửi thầy**

> Thầy muốn nhóm trình diễn trên thiết bị và hệ điều hành nào, dùng phép kiểm cụ thể nào và chốt phạm vi ở cấp tiêu chí hay control ạ? Về đối chứng, nhóm đã có phép kiểm gói Debian cùng tài sản. Thầy muốn thêm Lynis/OpenSCAP hay một model cụ thể ạ? Nếu dùng model, nhờ thầy xác nhận tên và phiên bản giúp nhóm.

Lynis/OpenSCAP còn chờ xác nhận phép kiểm tương đương trên cùng tài sản, phạm vi và hiện trạng. Bản nhận dạng lại ghi âm 28/11 có nhắc 3B/7B và cách kiểm chứng quyết định, nhưng chưa xác định được tên/tag mô hình đối chứng. Lượt đối chứng còn chờ xác nhận tên, phiên bản và quyền dùng bộ nguồn đã khóa. Thoại 045 được rà theo bản chép đã lưu, đoạn thiết bị 08:43–09:35 còn nhiễu.

### Ba việc cần chốt tiếp

1. **Đối chiếu chuyên gia.** Toàn gửi riêng gói hai tiêu chí của lượt `a8cb2edc` cho người chưa xem kết quả. CLI đã xuất được số khớp, số báo thiếu đúng/nhầm và thời gian tách riêng sau khi nhận phiếu hợp lệ. Hiện **0/2** nhãn thật. [Gói và lệnh nhận phiếu](verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
2. **Chốt demo một lượt.** Mở báo cáo ReAct trước, sang phát hiện và biên nhận của cùng lượt, rồi dùng A.8.19 và A.8.16 để trình bày đối chiếu và lỗi bị chặn. Toàn diễn tập có lời nói và ghi giờ thực tế vào cuối kịch bản.
3. **Thu hồ sơ vận hành.** Nhân sự cung cấp nguồn thay A.6.2. Các chủ nguồn cung cấp bằng chứng A.8.13, A.8.15, A.8.19 trước để thẩm định và ghi quyết định áp dụng. A.8.8 theo dõi riêng chuỗi kiểm kê, nháp cập nhật gói Debian và ca vá OS trên VM. Hai phần đối chiếu Debian đã có ở đợt lab, ca nâng một gói `zlib1g` đã có biên nhận và lần đo lại ngày 01/12, hồ sơ **Chờ xác minh** tại lần kiểm gần nhất. Đầu việc cũ vẫn **REWORK**. [Bàn giao nhóm nhỏ](archive/reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) · [Kết quả Debian và nháp](A88_DOI_CHIEU_DEBIAN_1201.md)

### Kiểm tra lại sau khởi động ngày 01/12

- **Hồ sơ đã giữ lại.** Edge tải JSON của lượt `17260523`, mở đúng phát hiện, tải biên nhận **1.0.0 → 1.1.0** và xem lịch sử **Cải thiện một phần / REWORK**. Điều hướng về đúng báo cáo. Lệnh kiểm dùng dữ liệu đã lưu trong DB demo.
- **Kiểm lại liên kết trên mốc `2199858`.** Edge mở đúng mã lượt, tải JSON và biên nhận, xác nhận `REQUEST_REVIEW` và người xác minh khác người thực hiện. Từ phát hiện quay lại đúng báo cáo. Kết quả lưu nội bộ tại `work/a88-closeout-edge-1201.json`. Thời lượng cả lời nói và thao tác chờ Toàn bấm giờ.
- **Lượt mới.** Lần đầu Qwen chọn đúng hai công cụ đọc nhưng chúng trả lỗi vì container cũ dừng khi thiếu tệp `backup_restore.py`. Container dùng cấu hình mount cũ, còn [Compose hiện tại](../docker-compose.a8.yml) đã khai báo `backup_restore.py` và `logging_trial.py`. Đã bổ sung hai tệp hỗ trợ vào đúng container lab và xác nhận cùng ID/image, trạng thái healthy, hash probe và phiên bản công cụ khớp baseline.
- **Chạy lại thật.** Lượt `9599b6dc-aaac-4cfe-9917-c29978db48cf` qua Edge, FastAPI, PostgreSQL thử và Qwen2.5:7b đạt **1/1**. LangGraph đọc hồ sơ rồi chọn thêm hai phép đọc trực tiếp. Báo cáo viện dẫn hai nguồn LIVE và rubric trả **Chưa đủ bằng chứng** cho cả hai tiêu chí. Thời gian thu công cụ **0,328 giây**, đồ thị **3,469 giây**, mở và tải báo cáo **0,373 giây**, toàn đoạn thao tác được đo **5,816 giây**. Lượt này lưu riêng với gói chấm mù và kịch bản có lời nói.
- **Bản lưu cục bộ.** `work/a88-feedback-edge-1201.json` ghi phép kiểm hồ sơ đã lưu. `work/a88-feedback-live-1201.json` và `work/a88-feedback-live-retry-1201.json` ghi hai lần chạy thử. DB mới đã dọn, số lượng bản ghi đợt chính khớp trước–sau. API đợt chính xác nhận **37/56** thiếu nguồn ngoài preset, **56** chờ quyết định áp dụng và **0** thẩm định hiện hành.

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
- [Kỳ kiểm kê lab ngày 06/12](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md#kỳ-riêng-ngày-06122026) đã có kết quả. Quản lý lab cung cấp VM, mã bản vá và phiếu duyệt trước khi thử vá OS. Khi đủ bằng chứng, Toàn gửi lại và Tú thẩm định. [Hồ sơ REWORK](archive/development/A88_THU_LAP_VA_CHUAN_BI_VA_VM.md)
- Phạm vi 56 control dùng ma trận hiện hành. 37 control cần nguồn ngoài preset và A.6.2 cần hồ sơ điều khoản lao động có nội dung đọc được từ chủ hồ sơ nhân sự. Các chủ nguồn theo từng control được liệt kê trong gói yêu cầu. Người phụ trách ghi quyết định áp dụng và thẩm định trước khi duyệt SoA. [Nguồn cần bổ sung](archive/development/YEU_CAU_NGUON_56_HIEN_HANH.md) · [SoA dự thảo](a8-results/soa56-defense-draft-2911.json)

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

**Tiếp tục trên máy lab.** [Mở lại API thử từ thư mục gốc](#lệnh-mở-demo). URL bên dưới mở thẳng phát hiện trên cổng 57631.
```text
http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=fc582718-ac39-4cff-ad04-d0d3242bfc89&job=17260523-43c4-4b3b-b8da-63e8c7b780ff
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
