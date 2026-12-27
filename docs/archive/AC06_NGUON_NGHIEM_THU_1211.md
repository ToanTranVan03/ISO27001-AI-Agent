# AC06 · nguồn điều kiện và kiểm tiếp nhận ngày 11/12/2026

Tác giả: Codex. Nền kiểm `e34e0063bac025cffaec7da66880d01792eb9300`. [Biên bản công khai đã lọc](../defense/ac06-intake-audit-1211.json) · [C06, câu gốc và lý do HUMAN_REVIEW](../defense/ac06-c06-archive.html). **IN_PROGRESS → IN_PROGRESS**, nhãn chuyên gia **0/27**.

## Điều kiện nào do nguồn nào quy định?

| Nguồn | Điều kiện và cách áp dụng |
| --- | --- |
| Đặc tả v1.0, mục 16 AC06 | “Genuine adaptive human interview, assignment and independent retest”; cần graph trace, actor evidence, gọi provider thật khi có, không tạo cải thiện giả. [Nguyên văn](CODEX_BUILD_SPEC.md#16-final-acceptance-checklist-and-traceability). Phần chức năng đã có hồ sơ React, actor thử và hai phản hồi Qwen. |
| Đặc tả v1.0, mục 9.2 | “Measure quality using independent labels; use 2 reviewers if available”. [Nguyên văn](CODEX_BUILD_SPEC.md#92-adaptive-interview-core-ai-contribution). Hai người chấm là điều kiện khi có; yêu cầu nhãn độc lập để đo chất lượng không tự mất khi chưa có phiếu. |
| Đặc tả Phase 10 | “Human evaluation of real answers is optional and separately labeled.” Đây là lựa chọn nghiên cứu câu trả lời/người tham gia **thật**, không phải cho phép gọi phiếu Codex là chuyên gia hoặc bỏ kiểm chứng ngữ nghĩa. |
| Checklist và thiết kế nhóm | [AC06 trong ACCEPTANCE](../ACCEPTANCE.md) dùng gói v2 **9 câu × 3 ý = 27** nhãn để kiểm chứng độc lập. Cỡ bộ và CSV này là cách triển khai của nhóm; không có căn cứ nói thầy trực tiếp yêu cầu đúng 27 dòng. |
| Góp ý thầy | Bản chép 28/11 khoảng 02:11–02:29 nêu người có chuyên môn **hoặc model cao cấp hơn hẳn** để đối chiếu; khoảng 02:54–03:06 nhấn mạnh bên ngoài kiểm định. Bản chép còn lỗi nhận dạng, tên/model phiên bản chưa xác nhận. Ý này không cho phép coi hai lượt cùng Qwen là hai chuyên gia độc lập. [Nguồn và giới hạn bản chép](RA_SOAT_GOP_Y_VA_DEMO_1202.md#nguồn-và-cách-hiểu). |

Không tìm thấy tài liệu đề bài môn học riêng đã ký duyệt trong các nguồn dự án đã rà. Đặc tả v1.0 được dẫn đúng là đặc tả kỹ thuật trong repo; không đổi nhãn nguồn thành yêu cầu chính thức của môn học. Tin nhắn Nhóm 11 hiện dùng bản tổng hợp lưu trong hồ sơ, không tuyên bố đã mở lại tệp chat gốc.

## Kết quả Codex thực sự kiểm được

- ZIP AC06 v2 giữ nguyên, SHA-256 **b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707**; đủ 9 câu, 27 cặp mã theo manifest.
- Thư mục tiếp nhận AC06 thật chưa có CSV. Rà các thư mục dự án/work đọc được chỉ thấy mẫu trống, dữ liệu thử và phiếu AI; không thấy phiếu độc lập mới đủ điều kiện. Không dùng `--confirm-reviewer`, không nhập nhãn và không sửa phiếu gốc.
- Tái sử dụng phiếu kỹ thuật Codex v2: **27/27 cặp mã riêng biệt**, trích dẫn mở lại được, hash khớp bản khóa. Codex đã biết kết quả cũ; vẫn là tham khảo kỹ thuật. [Số đo, mẫu số và khóa phiếu](CHAM_DOC_LAP_AC06.md).
- C06 có cụm phủ định thật trong câu gốc nhưng Qwen gắn với hành vi an toàn; kiểm nghĩa giữ `CONTRADICTED`, hồ sơ `HUMAN_REVIEW`. Ý không viện dẫn giữ `NOT_CITED`, không tự chuyển thành `absent`. Tám ý chưa viện dẫn của bộ cũ không được dùng vào mẫu số đồng ý với Qwen.
- Không tính mức đồng ý chuyên gia khi mẫu số là 0. Các mốc 6/6 câu hồi quy, 3/3 câu mới, 3/3 cặp cùng nghĩa là đáp án thiết kế, không phải nhãn chuyên gia. Bộ nhận phiếu và đường mở căn cứ đã được nghiệm thu riêng; không tạo lại bộ chấm để thay người chấm thật.
- Đã đọc danh sách Ollama hiện có, chỉ thấy `qwen2.5:3b` (3.1B) và `qwen2.5:7b` (7.6B), không có model đối chứng lớn hơn hẳn đã cấu hình. Không tải model mới, không coi model 7B đang chấm lại chính nó là phương án đối chứng ngoài.

Kết luận theo nguồn: **luồng kỹ thuật AC06 đã có minh chứng**, nhưng **kiểm chứng chất lượng ngữ nghĩa độc lập còn thiếu nhãn hợp lệ** theo mục 9.2 và checklist nhóm. Không có cách nghiệm thu bằng hai lượt cùng model hoặc tự nhận danh tính người có chuyên môn được nguồn gốc cho phép. Chỉ xét đổi trạng thái khi có nhãn độc lập hợp lệ và phân tích bất đồng theo đúng câu gốc; lịch sử 11/15 PASS giữ nguyên.
