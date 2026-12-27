# HIVEFIVE · ISO27001-AI-Agent

**Nguyên mẫu nghiên cứu** hỗ trợ người đánh giá thu thập, truy nguồn và xem xét bằng chứng an toàn thông tin. Hệ thống không cấp chứng nhận ISO và không thay quyết định của người có thẩm quyền.

## Bài toán và phạm vi

Danh mục quản lý gồm 56 control (A.6: 8, A.7: 14, A.8: 34); rubric nghiên cứu có 113 tiêu chí. Số **56/56** và **113/113** nghĩa là có báo cáo mẫu trên dữ liệu mô phỏng, cộng dồn nhiều lượt; không phải tỷ lệ đạt ISO. Checklist hiện **11/15 PASS**. Nhãn chuyên gia độc lập vẫn **AC06 0/27**, **A.8.8 0/2**. Phiếu chấm mù nội bộ nhóm của Khoa có **27/27** và **2/2** nhãn; chưa thay thế đánh giá độc lập bên ngoài.

## Kiến trúc

React/Vite → FastAPI → LangGraph. Agent chọn công cụ đọc trong danh sách backend cho phép; bộ kiểm chứng `VERIFY` xác thực nguồn và chặn kết luận thiếu căn cứ. Dữ liệu hồ sơ nằm trong PostgreSQL; Ollama/Qwen chạy cục bộ. Bộ mô phỏng và lab tách riêng, mặc định không cho phép ghi lab. [Ma trận control](docs/MA_TRAN_56_CONTROL.md) · [quy tắc hồ sơ](docs/CONTROL_RECORD_RULES_56.md).

## Chạy nhanh

Từ thư mục gốc, với Python 3.11+, Node.js và các phụ thuộc trong README:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix frontend-react ci
npm.cmd --prefix frontend-react run build
```

- **Web:** cấu hình `.env` theo [CHAY_LOCAL.md](CHAY_LOCAL.md), sau đó chạy `powershell -NoProfile -File scripts/Start-Local.ps1` và mở `http://127.0.0.1:8000`.
- **Docker lab cô lập:** khi Docker daemon sẵn sàng, chạy `docker compose -f docker-compose.a8.yml up -d --build a8-lab`. Container A.8 không có mạng; chỉ dùng cho phép thử được duyệt.
- **ReAct:** cài và bật Ollama cục bộ, kiểm tra model bằng `ollama list`, rồi chạy `.\.venv\Scripts\python.exe -m scripts.multitool_trial --output work/react-trial --seed 918472 --repeats 1`. Chọn thư mục đầu ra mới cho mỗi lượt. [Thiết kế, kết quả và giới hạn](docs/REACT_MULTITOOL_1223.md).
- **Lynis:** đã quét thật `iso-a8-lab` bằng Lynis 3.1.7 (hardening index 62, 229 phép kiểm), có report/log và SHA-256 trong `docs/a8-validation-artifacts/lynis/`. Lệnh tái lập và bảng 8 phép kiểm đối chiếu Agent: [DOI_CHIEU_LYNIS_LAB_A8.md](docs/DOI_CHIEU_LYNIS_LAB_A8.md).

## Kết quả và giới hạn

Kết quả cũ là kiểm thử trên dữ liệu tổng hợp hoặc lab cô lập: 214/216 lượt khớp nhãn thiết kế trên 108 ca lịch sử; bộ held-out cũ khớp 20/20 ở từng cấu hình nhưng mới chạy một lần mỗi ca. Chúng không phải nhãn chuyên gia và chưa chứng minh ReAct tốt hơn đọc cố định. Bằng chứng, mẫu số và các điều kiện còn thiếu ở [báo cáo thực nghiệm](docs/defense/experiment-results.html) · [Markdown](docs/EXPERIMENT.md) · [trạng thái nghiệm thu](docs/ACCEPTANCE.md). SoA của đợt chính còn là dự thảo.

## Phân công và đóng góp

| Thành viên | Đóng góp có thể truy theo mã nguồn/tài liệu | Trình bày khi bảo vệ |
| --- | --- | --- |
| Trần Văn Toàn | Phát triển và tích hợp luồng chính, backend, React, ReAct/VERIFY, kiểm thử và báo cáo kết quả tuần 11. | Mở trace để giải thích Agent chọn tool, nguồn được đọc và giới hạn của kết luận. |
| Lê Đoàn Văn Tú | Giai đoạn đầu: mô hình agent, RAG, mô phỏng và giao diện/demonstration. | Trình bày nền tảng nghiên cứu và đường đi từ nguồn tới giao diện. |
| Lê Đăng Khoa | Taxonomy bằng chứng, collector chỉ đọc, parser/UI; đóng góp CLI chấm mù và phiếu nội bộ AC06/A.8.8. | Minh họa kiểm tra gói/viện dẫn và phân biệt phiếu nội bộ với nhãn chuyên gia ngoài nhóm. |

Số commit không đo trực tiếp khối lượng đóng góp: lịch sử có nhiều danh tính Git, nhánh tích hợp và merge commit gom thay đổi nguồn. Khi giải trình, đối chiếu commit gốc, tệp, tài liệu và artifact theo [biên bản tích hợp Khoa](docs/KHOA_TUAN9_TUAN10_TICH_HOP.md), thay vì so riêng số commit. [Video và kịch bản bảo vệ](docs/CHOT_BAO_VE_A88_A819_A816.md).

Nhật ký cập nhật theo ngày: [CHANGELOG.md](CHANGELOG.md). Hướng dẫn kiểm thử: `python -m pytest -q`, `npm.cmd --prefix frontend-react run lint`, `npm.cmd --prefix frontend-react run test:unit`, `npm.cmd --prefix frontend-react run build`.
