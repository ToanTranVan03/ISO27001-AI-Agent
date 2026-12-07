# Nghiệm thu bản mô phỏng

Rà lại ngày 08/12/2026 trên `main`, nền `9c68acc` và diff cục bộ tuần 9. Các kết quả tuần 7 được giữ cho những phần dùng lại. `IN_PROGRESS` chỉ mục đã kiểm được một phần, `BLOCKED` chỉ mục đang thiếu đầu vào bên ngoài.

| ID | Trạng thái | Bằng chứng và phạm vi |
| --- | --- | --- |
| AC01 | PASS | Tuần 9 cài từ bản sao sạch, build React và qua FastAPI/PostgreSQL cô lập từ đăng nhập đến tải báo cáo. Tuần 7 đã kiểm migration, HTTP /ready và Streamlit health. |
| AC02 | PASS | ABC 50 nhân viên. Hai lượt sinh 25 doanh nghiệp cho cùng manifest và 1.650 ca ở tuần 7. Tuần 9 sinh lại dữ liệu tổng hợp bằng seed riêng trên DB trắng. |
| AC03 | BLOCKED | 26 mã và 20 họ kịch bản đã qua xác thực. Còn đối chiếu nguồn ISO được cấp phép và chuyên gia. |
| AC04 | PASS | 8/8 test PostgreSQL. Có ca kiểm API, quyền nhân viên, cách ly vector, kho nhãn và cấm sửa audit. |
| AC05 | PASS | Demo sạch kiểm báo cáo A.6.1 có mã lượt, nguồn viện dẫn, trace và tải lại đúng bản gốc. Rubric nghiên cứu ghi rõ khi thiếu dữ liệu. |
| AC06 | IN_PROGRESS | Có phỏng vấn, hỏi bổ sung, giao bài và retest. Ollama ngữ nghĩa đã chạy trên hai câu tổng hợp và còn bỏ sót ý. Chờ bộ nhãn chuyên gia để nghiệm thu chất lượng và dữ liệu người tự nguyện nếu dùng. |
| AC07 | PASS | Test PostgreSQL NV015 kiểm H09/M01 và biên nhận D02. React tuần 9 dùng ca tương đương A.6.5 `EMP-001` – `DEVICE-001`. Chuyên viên giao, nhân viên phản hồi, kho ghi nhận, chuyên viên khác kho thẩm định và tải PDF/Excel. Dữ liệu mô phỏng. |
| AC08 | PASS | Endpoint mô phỏng có sai lệch bản vá và khóa màn hình. Đã chạy phê duyệt, cập nhật và xác minh cả hai trên PostgreSQL test. |
| AC09 | PASS (mô phỏng) | Chạy thử, duyệt và thực thi dùng chung điều kiện về đích, chính sách và thời hạn. Đã kiểm thử hết hạn trước/sau khi duyệt, chặn tự duyệt, tài khoản bảo vệ, revision cũ, gửi lặp và khôi phục endpoint bằng snapshot. Phần VM thuộc AC11. |
| AC10 | PASS | Giao dịch xác minh độc lập đọc lại revision. React chặn biên nhận sai mã, lưu người quan sát và người thẩm định riêng, giữ lịch sử. |
| AC11 | BLOCKED | Có script đọc và đổi timeout cho đúng người dùng thử nghiệm. Đã kiểm tra cú pháp. Cần VM Windows cô lập, snapshot, danh sách cho phép và phê duyệt để thu bằng chứng đổi và phục hồi thật. |
| AC12 | PASS (mô phỏng) | AppTest và React/FastAPI qua PostgreSQL thật. Đã kiểm báo cáo, xác minh và khôi phục lượt gián đoạn trên Edge. |
| AC13 | IN_PROGRESS | Sáu ca tổng hợp dùng cùng snapshot và rubric. M1–M4 khớp đúng trạng thái **6/6, 4/6, 4/6 và 5/6**. Phép đo này chỉ có quan sát. Đo hành động và xác minh sau hành động theo từng phương pháp còn mở, cùng RAG từ nguồn ISO được cấp phép và benchmark quy mô đề cương. Đối chiếu A.8.8 theo phiếu chuyên gia hợp lệ của đúng lượt. [Ca lệch và trace](EXPERIMENT.md#ca-lệch-trong-bộ-sáu-ca) |
| AC14 | PASS | Điểm, độ bao phủ, khoảng từ cận dưới đến cận trên và trạng thái hành động lưu riêng. Kiểm thử đối chiếu trước/sau cùng phạm vi và phiên bản. |
| AC15 | IN_PROGRESS | Cài sạch, lệnh demo tái lập và bộ kiểm thử cô lập đã kiểm cục bộ. Ubuntu và Windows đều đạt trên GitHub ở HEAD `9c68acc`. Job tích hợp trong diff tuần 9 còn chờ lượt CI đầu tiên. [Lượt GitHub trên HEAD](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/47655521791) |

Từ bản đã cài phụ thuộc, dùng `python scripts/check_disposable.py postgres --output work/test-postgres` cho PostgreSQL cô lập. [Trạng thái chi tiết](IMPLEMENTATION_STATUS.md) · [Chạy demo trên bản clone mới](../README.md#demo-tổng-hợp-có-thể-chạy-lại)

Trên nền `9c68acc`, lượt suite cục bộ tuần 9 đạt **701 bài Python** với tám bài bỏ qua vì thiếu DSN ở lượt mặc định. Lượt riêng đạt **8/8 PostgreSQL**, còn frontend đạt **16/16 JavaScript**, lint và build. Sau lượt suite, phần gọi model trong benchmark và ca Edge kiểm lịch sử chạy lại được chốt tiếp. Bản bàn giao đối chiếu mã cuối bằng `work/week9-20261208/source-manifest.json` và kiểm lại nhóm chịu tác động. Manifest và log lưu trên máy nghiệm thu.
