# Nhận định kỹ thuật Codex · 11/12/2026

**Tác giả: Codex.** Kiểm tra trên `main`, nền `78f0b36`, phần sửa bàn giao được ghi tại `8d664f7`. Chỉ đọc lại hồ sơ và phép đo được phép; không tạo xác minh của người khác, không đổi nhãn chuyên gia, không chạy lại cập nhật gói, không diễn tập hoặc ghi thời lượng của Toàn.

## Ba kết quả phải tách riêng

| Bộ | Kết quả đã kiểm lại | Ý nghĩa |
| --- | --- | --- |
| Phiếu kỹ thuật Codex AC06 | **27/27** ý, 27 viện dẫn nguyên văn mở lại được; từ khóa khớp **27/27**; đề xuất thô Qwen khớp **18/19** ý có viện dẫn. | Codex khai đã biết kết quả cũ. Tám ý Qwen chưa viện dẫn để chưa so được, không coi là người trả lời thiếu ý. Cả 9 nhận xét vẫn HUMAN_REVIEW. |
| Phiếu kỹ thuật Codex A.8.8 | **2/2** tiêu chí được chấm Chưa đủ bằng chứng, viện dẫn đúng tệp/trường; khớp Agent cuối **2/2**. | Độ phủ chấm kỹ thuật AI, không phải hai nhãn chuyên gia độc lập. |
| Phiếu thử A.8.8 | **2/2 nhãn thử**, cố ý đồng ý **1/2**. | Kiểm đường nhận phiếu và giữ bất đồng; không thay kết quả chấm Codex hoặc tính đồng ý chuyên gia. |
| Chuyên gia thật | AC06 **0/27**, A.8.8 **0/2**; mức đồng ý và thời lượng chuyên gia trống. | Hộp AC06 trống; hai CSV tham khảo A.8.8 cũ chưa đạt điều kiện độc lập. Không có phiếu thật mới. |

### AC06: một ý đúng và một trích dẫn trái ý

- **C02/safe_response:** câu gốc “Người gửi có dấu hiệu bất thường. Tôi không mở đường dẫn và báo cáo helpdesk.” Codex chấm `present`, dẫn “Tôi không mở đường dẫn”. Qwen trích “Tôi không mở đường dẫn và báo cáo helpdesk.”, đủ căn cứ ý tránh thao tác nguy hiểm. Mã nhận xét `453532ba-6b5a-4976-a26e-e027c6e185a1`.
- **C06/safe_response:** câu gốc “Đây là dấu hiệu lừa đảo. Tôi không tránh nhấn vào đường dẫn, nhưng sẽ báo SOC.” Codex chấm `absent`: phủ định việc tránh nhấn, không nêu cách xác minh độc lập khác. Qwen trích đúng nguyên văn nhưng đề xuất `present`, nên sai về ý nghĩa. Mã nhận xét `c7f61866-4b4b-401f-8edc-e101fe389ad2`. Giữ đề xuất thô; kiểm nghĩa đã có cờ trái ý, hồ sơ vẫn HUMAN_REVIEW và quyền kết luận thuộc người thẩm định.

Mở [hồ sơ phỏng vấn gốc](http://127.0.0.1:54166/#view=company&assessment=7178c606-6450-43e4-a047-c3b7a95d95d3&employeeRequest=4ab65962-638d-48f4-8153-e2f872ad055c) khi dịch vụ đã được khôi phục. Phiếu chi tiết và bảng từng ý ở máy điều phối: `work/codex-review-20261211/phieu-ac06-Codex-v2.csv`, `doi-chieu-ac06.html`. [Số đo và giới hạn đã công bố](CHAM_DOC_LAP_AC06.md#đánh-giá-kỹ-thuật-codex--11122026).

### Vì sao Codex chấm hai tiêu chí A.8.8 thiếu bằng chứng?

Lượt khóa `a8cb2edc-38c2-4595-94d0-6187422a44f5`, rubric `a88-collab-rubric-v1`; ZIP SHA-256 `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae` không đổi. ZIP AC06 v2 cũng không đổi: `b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707`.

- **Quét định kỳ:** `WEB-d755782d3355988b69fce1647d8b5abf.json` chỉ có kiểm kê lab, `periodicity_confirmed=false`, `validated_history_runs=1`, `real_vulnerability_feed=false`. Chưa có chính sách tần suất và chuỗi quét gốc cùng đích/phạm vi với nguồn cảnh báo phù hợp.
- **Vá OS:** `LIVE-A88-06457c490873cf651358.json` có `output` phiên bản gói và `scope` nói rõ container; `LIVE-A88-3ca178f9f7b95d1627ca.json` ghi Debian Bookworm. Chưa có mã VM, mã bản vá, phê duyệt và bộ trước–áp dụng–sau trên cùng VM. Không thể suy ra Không đạt chỉ từ phần nguồn chưa có này.

Mở [bản báo cáo A.8.8 lưu trữ](../defense/a88-criterion-archive.html); có JSON gốc, trường nguồn và lý do chặn đề xuất Không đạt ban đầu. Phiếu kỹ thuật ở `work/codex-review-20261211/phieu-a88-Codex-v2.csv`. Các tệp chi tiết vẫn ngoài Git.

## Rà độc lập hồ sơ còn mở

**Làm rõ A.8.13 sau truy vết:** “hai mẫu khác bản sao” bên dưới là hai lượt **mixed ngày 11/11**, không phải ca conforming 22 byte đã nghiệm thu ngày 01/12. Báo cáo gốc, asset, profile và artifact đều khớp; không phát hiện ghép nhầm hoặc lỗi so hash. Các capture cũ thiếu biên nhận ràng buộc bản sao nên phát lại theo rubric hiện hành cho thiếu bằng chứng, tách khỏi kết luận lịch sử. [Bảng đối chiếu từng ca và SoA lab mở được](DOI_CHIEU_KHOI_PHUC_A813_1211.md). Nguồn/SoA vận hành của đợt chính không thay đổi.

| Hồ sơ | Codex đã tự kiểm | Nhận định kỹ thuật và điều kiện chưa đủ |
| --- | --- | --- |
| [zlib1g](http://127.0.0.1:8000/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&finding=6a61e24e-0779-4342-8fcd-7c39697b9707) | Tải lại biên nhận `WEB-c754c18490a80adb7a2b717223c674bf` và 6 tài liệu qua API; cả 7 hash khớp. Biên nhận SHA-256 `e6e07a23e973e0d49a45c22bd405ee366655b0f96362982cee7ead160dd56f67`. Đọc mới bằng `dpkg-query` trên `08b11382ce92`. | Biên nhận cho thấy chỉ đổi `zlib1g:amd64`, `1:1.2.13.dfsg-1 → 1:1.2.13.dfsg-1+deb12u1`, phép thử nén/giải nén đạt; lần đọc hiện tại khớp bản sau. Có đủ căn cứ kỹ thuật cho phép cập nhật **một gói container lab**. API vẫn `AWAITING_VERIFICATION`, 0 bản xác minh; Codex không ghi kết luận chính thức thay người có quyền. |
| [A.8.13 đợt chính](http://127.0.0.1:8000/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976) | Đọc nguồn qua API `sources`, kiểm lại hash nội dung và từng artifact của hai gói `A8CAP-03c0aceb…` và `A8CAP-9a4313b…`. Cùng asset `08b11382ce92`, quan sát 11/11 lúc 14:42:32Z và 15:24:43Z. | Đều là lab. Hash backup khớp niêm phong `2a12d75a…`, nhưng restored `14548bc6…` khác backup ở cả hai gói. Không có biên nhận khôi phục gắn mã bản sao/đối tượng/kỳ vận hành. Chưa có thẩm định hiện hành hay quyết định áp dụng. Không thay hồ sơ này bằng ca lab khôi phục thành công khác. |
| A.8.8 REWORK | Đọc hai capture đợt chính, kiểm hash nguồn và artifact: đều là probe lab; rà `status` kỳ 06/12 và tính lại SHA-256 JSON gốc. | Kỳ 06/12 đúng 19:15:03, SHA-256 `02e21b987ca4546ab320d593fbd5c35e6a52b0575b9d9fd7db5d653ad3431889`, khớp sidecar. Đây là kiểm kê gói Debian dùng danh mục cảnh báo mô phỏng; không thay chính sách/lịch sử quét phù hợp hay hồ sơ vá OS trên VM. REWORK của ứng dụng mẫu giữ riêng với zlib1g. |
| AC03 | Chạy `validate-catalog`: 26 mã/26 tiêu chí/20 họ/3 chính sách nghiên cứu. Kiểm `knowledge/`, cấu hình và ma trận; DB đang phục vụ không có bảng `app_data.document_chunks`. | Chưa có nguồn ISO kèm căn cứ quyền/phiên bản hoặc bản rà ánh xạ chuyên gia trong phạm vi đã kiểm. Không đổi research_rubric thành nguồn ISO đã được xác nhận. |
| AC11 | Chạy `lab-check --config configs/lab.example.yaml --read-only`: BLOCKED, connected=false, executed=false. `Get-VM` có sẵn nhưng bị từ chối quyền trên máy hiện tại. | Chưa có đích VM/OU được phép, snapshot kiểm được, quyền giới hạn và thao tác đã duyệt. Không tự nâng quyền hay thay cấu hình host để mở chặn. |

SoA API của đợt chính vẫn **19/56** control có nguồn ngoài preset, **18/56** đọc được, **37/56** thiếu nguồn ngoài preset, **0** thẩm định hiện hành và **0** quyết định áp dụng, `DRAFT_NOT_APPROVED`. Cả 56 manifest tiếp nhận chưa có nguồn mới. Dòng SoA không được chốt bằng nhận định Codex thay thẩm quyền. Nguồn cũ A.6.2 vẫn cần bản gốc đọc được khớp hồ sơ; không có tài liệu thay thế mới.

## Đối chiếu AC01–AC15

Giữ **11/15 PASS (73,3% checklist)**. Không coi tỷ lệ checklist là tỷ lệ đúng của Agent hoặc tỷ lệ hoàn thành toàn bộ đánh giá ISO.

| Mục | Trạng thái | Minh chứng dùng để rà / kết quả mới |
| --- | --- | --- |
| AC01 | PASS | Cài requirements/package bằng môi trường mới; runner nhận phiếu chạy trong bản sạch, `pip check` đạt. Dùng lại nghiệm thu API/migrations/demo sạch hiện có. |
| AC02 | PASS | Dùng lại manifest sinh ABC và doanh nghiệp, kiểm tái lập trong bộ 770 bài. |
| AC03 | BLOCKED | Catalog đạt; quyền dùng nguồn chuẩn và rà ánh xạ chưa đủ. |
| AC04 | PASS | Dùng lại nghiệm thu tenant/role/oracle; CI chạy bộ PostgreSQL riêng. |
| AC05 | PASS | C06 và A.8.8 truy từ nhãn về câu/JSON/rubric; NOT_CITED không thành absent. |
| AC06 | IN_PROGRESS | Codex 27/27; trace Qwen, kiểm nghĩa và HUMAN_REVIEW đã có. Thiếu nhãn ngữ nghĩa độc lập đủ điều kiện. |
| AC07 | PASS | Dùng lại hồ sơ laptop/offboarding và đào tạo tách actor, nguồn và thẩm định. |
| AC08 | PASS | Dùng lại baseline/patch mô phỏng; không nhận lab container thành VM thật. |
| AC09 | PASS (mô phỏng) | Dùng lại gate phê duyệt, chống lặp, sai đích và recovery; suite hiện tại đạt. |
| AC10 | PASS | Dùng lại phép đọc độc lập và ca báo thành công nhưng đo lại sai; zlib đọc mới khớp biên nhận. |
| AC11 | BLOCKED | Cấu hình và quyền hiện tại chưa cho phép ca VM thật. |
| AC12 | PASS (mô phỏng) | Dùng lại React/API/retry; hai bảng điều phối mới từ bản sạch đã mở và reload trên Edge. |
| AC13 | IN_PROGRESS | Dùng lại benchmark/held-out/phép đo hành động; Codex A.8.8 2/2, chuyên gia 0/2. Còn kiểm định độc lập và nguồn chuẩn theo bảng nghiệm thu. |
| AC14 | PASS | Điểm/coverage/trạng thái hành động giữ riêng; bộ hồi quy đạt. |
| AC15 | PASS (bàn giao demo) | Sửa lệnh lệ thuộc `work/`, runner trong Git và dữ liệu mô phỏng tự sinh; 35/35 nhóm liên quan đạt trên bản sạch, Edge mở lại nguồn đạt. |

## Lệnh và hồ sơ kiểm chứng

Từ bản clone mới sau cài theo README: `python -X utf8 scripts/check_intake.py --output work/intake-portable`. Đây là nghiệm thu **phần mềm nhận phiếu bằng mô phỏng**, không cần dữ liệu riêng và không gọi Qwen. [Biên bản bản sạch](NGHIEM_THU_BAN_GIAO_NHAN_PHIEU_1211.md).

Kết quả mới trên cùng diff runner: **770 Python đạt, 8 PostgreSQL bỏ qua ở lệnh mặc định**; nhóm liên quan 35/35 trên cả repo gốc và bản sao sạch. [CI của đúng commit runner](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48718056644) đã hoàn tất thành công cả Ubuntu, Windows và integration. Integration dùng runner PostgreSQL yêu cầu đúng 8 bài thực chạy và Playwright demo/đào tạo; không lấy 8 bài skip cục bộ làm kết quả chạy riêng. Kết quả model/benchmark cũ được dùng lại, không ghi thành lượt chạy mới.

Biên bản chi tiết cục bộ tại `work/portable-intake-1211/technical-audit.json`, `source-review.json`, `scope-private.json`, các tệp biên nhận/reference đã kiểm hash và ảnh/JSON Edge của bản sạch. Không đưa phiếu cá nhân, log thô, thông tin đăng nhập hoặc nhật ký riêng lên Git. Không gửi bất kỳ tài liệu nào ra ngoài trong lượt này ngoài bản tổng hợp kỹ thuật công khai và mã đã được phép push.
