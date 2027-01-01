# HIVEFIVE · ISO27001-AI-Agent

## Tài liệu dành cho người tham gia đánh giá

Repo có tài liệu phát triển, fixture kiểm thử và kết quả nghiên cứu. Người đang chấm độc lập chỉ dùng bộ được cấp riêng; không xem báo cáo hoặc trace trước khi nộp và khóa phiếu. Nếu đã xem, khai đúng phạm vi tiếp xúc. Không gửi thông tin cá nhân hoặc phiếu thật lên repo.

**Liên hệ nhóm để nhận bộ được chỉ định.** Xem [hướng dẫn về tiếp xúc tài liệu và giới hạn lịch sử Git](docs/BLIND_REVIEW_ACCESS.md). Nhánh riêng trong cùng repository không cách ly đáp án.


## Tiến độ bổ sung phục vụ giảng viên

[Nhánh tiến độ Nhóm 11](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/docs/nhom11-progress-2027-01-01/docs/lecturer-progress/README.md) tổng hợp các công việc sau khi chốt V3, trạng thái xử lý góp ý, kết quả đã kiểm chứng và những điều kiện còn thiếu. Bộ nộp V3 và mã nguồn nghiệp vụ không bị thay thế bởi nhánh tài liệu này.


**[Báo cáo, slide thuyết trình và video demo mới của Nhóm 11 trên Google Drive](https://drive.google.com/drive/folders/1TIm1vaQTr4ndJBXUrAsRAulLkrAnGLvM)**

Đề tài **Xây dựng hệ thống AI Agent đánh giá tuân thủ an toàn thông tin theo tiêu chuẩn ISO/IEC 27001:2022** là nguyên mẫu nghiên cứu trong phòng thí nghiệm. Người đánh giá chọn đối tượng, nộp hồ sơ, xem bằng chứng cho từng kết luận và theo dõi việc khắc phục đến khi xác minh lại. Hệ thống xuất PDF, Excel và bản tuyên bố áp dụng (SoA) dự thảo.

[Mục lục tài liệu](docs/INDEX.md) · [Mở demo ngoại tuyến](docs/defense/start.html) · [Video 4 phút 54 giây](https://youtu.be/jIyFGoDJbEg) · [Kết quả sau phản biện](docs/PHAN_BIEN_11.md)

## Chạy ứng dụng

Cần Python 3.11, Node.js 24, Docker Desktop và Ollama với qwen2.5:7b. Tại thư mục gốc, tạo .env từ .env.example nếu chưa có. Đặt mật khẩu riêng và kiểm tra DATABASE_URL khớp với PostgreSQL. Với bản cài mới, chạy trong PowerShell:

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
npm.cmd --prefix frontend-react ci
ollama pull qwen2.5:7b
docker compose -f docker-compose.enterprise-lab.yml up -d --wait postgres
powershell -NoProfile -File scripts/Start-Local.ps1
~~~

Với máy đã cài, mở Docker và Ollama rồi chạy dòng cuối. Mở [ứng dụng](http://127.0.0.1:8000/) và đăng nhập bằng tài khoản INITIAL_ADMIN trong .env. Chọn **Tổng quan 56 control → A.6.3**, nộp hồ sơ đào tạo mô phỏng, chạy đánh giá và mở báo cáo để xem nguồn còn thiếu. [Hướng dẫn chạy lại](CHAY_LOCAL.md) · [API](http://127.0.0.1:8000/docs)

## Đọc kết quả

[Demo khôi phục dữ liệu A.8.13](docs/defense/recovery11.html) · [Cách nhận ca thử độc lập](docs/CHAM_NGOAI_NHOM_11.md)

Ở 12 lượt ReAct thử khôi phục, đồ thị đọc lại sau VERIFY 9 lần. Sáu lần tìm được tệp mới, ba lần còn thiếu. Quy tắc đọc lại cũng khớp cả 12 lượt và nhanh hơn.

[Thử nghiệm mới với 84 lượt](docs/defense/review11.html) gồm 72 lượt so sánh và 12 lượt kiểm tra riêng. Với điều kiện thứ tự được cấu hình, ReAct và quy tắc cùng khớp 18/18 lượt. Quy tắc nhanh hơn. Cấu hình này cần chính sách do máy chủ cung cấp.

React gửi yêu cầu qua FastAPI, PostgreSQL lưu kết quả. Qwen chọn nguồn trong danh sách được phép. LangGraph lưu các bước đọc, kiểm tra viện dẫn và cho phép thu bổ sung khi còn ngân sách. Bộ luật xác định nhãn đối với hồ sơ có cấu trúc. Người phụ trách duyệt khắc phục, người xác minh kiểm tra bằng chứng mới.

| Chỉ số | Ý nghĩa |
| --- | --- |
| ABC mô phỏng | 56/56 nhãn khớp thiết kế (41 đạt, 8 một phần, 7 thiếu bằng chứng). Có kết quả cho 112/113 tiêu chí nghiên cứu. |
| [Độ phủ báo cáo mẫu](docs/REACT_MULTITOOL_1223.md) | 113/113 tiêu chí khi cộng thêm các lượt khác. Đây không phải tỷ lệ tuân thủ ISO hay độ chính xác trên doanh nghiệp thật. |
| 11/15 mục nghiệm thu nội bộ đạt | AC03, AC06, AC11, AC13 còn điều kiện cần hoàn thành. |
| AC06 và A.8.8 | Khoa đối chiếu nội bộ 27/27 và 2/2. Số nhãn độc lập được xác nhận lần lượt là 0/27 và 0/2. |
| 20 ca giữ riêng tuần 11 | Cả ba cấu hình khớp 20/20 đáp án thiết kế. Đọc cố định nhanh hơn khoảng 140 lần. |

[Ma trận 56 control](docs/MA_TRAN_56_CONTROL.md) · [Nghiệm thu](docs/ACCEPTANCE.md) · [Thực nghiệm](docs/defense/experiment-results.html) · [Trace A.8.8](docs/defense/a88-react-archive.html) · [Lịch sử và lệnh kiểm thử](CHANGELOG.md)

Phạm vi nghiên cứu gồm các tiêu chí chọn lọc về con người, vật lý và công nghệ. Kết quả chỉ hỗ trợ người thẩm định trong phạm vi bằng chứng đã thu. Việc cấp chứng nhận ISO nằm ngoài phạm vi dự án.

Các phép thử chưa chứng minh Agent chính xác hơn quy tắc. [Trần Văn Toàn](docs/ARCHITECTURE.md) phụ trách kiến trúc, Agent và tổng hợp. Lê Đoàn Văn Tú phụ trách quy trình khắc phục và xác minh. [Lê Đăng Khoa](docs/KHOA_TUAN9_TUAN10_TICH_HOP.md) bổ sung nguồn kỹ thuật, chấm mù và đối chứng.
