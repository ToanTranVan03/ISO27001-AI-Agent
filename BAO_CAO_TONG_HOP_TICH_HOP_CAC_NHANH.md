# Đối chiếu các nhánh ISO27001-AI-Agent

Ngày 29/12/2026 · Nền trước tích hợp `af96afe`. Đối chiếu bằng `git ls-remote --heads origin`, `git merge-base`, `git cherry -v`, diff ba chấm và so sánh nội dung tại hai đầu. GitHub có 6 nhánh, máy có 12 nhánh, trùng 3 tên. Tổng cộng 15 tên đang tồn tại. Máy còn một tham chiếu từ lần fetch cũ, được kiểm riêng. Không tính bí danh origin/HEAD.

## Nguồn và quyết định

| Nhánh | Đầu nhánh | Tổ tiên chung nếu khác | Phạm vi và quyết định |
|---|---|---|---|
| main | af96afe | — | Máy và GitHub. Mốc bảo toàn trước khi bổ sung |
| qa/pre-defense-final | 511f9c4 | — | Máy và GitHub. QA đã có trong lịch sử main |
| fix/final-business-validation | 9aaf6be | — | Máy và GitHub. Luật nghiệp vụ và hồi quy đã có |
| KhoaTuan9 | 42aad77 | 9f12b9f | GitHub. Đã có reader, ReAct, SARIF, Git, CI/CD và khôi phục lô. backend/batch_work.py ghi INTERRUPTED và sự kiện khi khởi động lại |
| KhoaTuan10 | 3b40564 | b28d01be | GitHub. Đã có CLI chấm mù và cấu hình mô hình. Giữ Hyper-V, chưa lấy đường ghi VMware/WinRM hoặc đồng hồ diễn tập |
| KhoaTuan11 | 54f5902 | 8a46044 | GitHub. Đã có đối chiếu tại 8a46044 và kiểm chứng ngoại tuyến tại af96afe. Giữ nguyên đường dẫn kho cũ và quy trình nhận phiếu |
| Khoa-update | a9f0dc7 | fbd6e82 | Chỉ local. Collector Docker gắn tên container cố định, đọc tài khoản và cấu hình SSH. Không ghép vào đường thu nguồn có giới hạn tài sản |
| Toan-EnterpriseLab-3D | 6a9e51f | 5fdcc97 | Chỉ local. Auto-audit có bảng, API, màn hình riêng. Giữ luồng lô, danh mục và React hiện hành. Chưa xác minh tương thích schema 3D |
| ToanTuan7 | 6911d38 | — | Chỉ local, đã là tổ tiên |
| Toant3 | 42576a0 | — | Chỉ local, đã là tổ tiên |
| Tuan6 | 3d80510 | — | Chỉ local, đã là tổ tiên |
| Tuan8-thu-nguon-1201 | 4e7fb74 | — | Chỉ local, đã là tổ tiên |
| publish-main-20261110 | 0e7a327 | — | Chỉ local, đã là tổ tiên |
| tu/tuan3 | 2fbb4c2 | — | Chỉ local, đã là tổ tiên |
| tu/Tuan7 | 720943e | 8b57643 | Chỉ local. 5 commit riêng. Các migration trùng main, lõi mô phỏng, jobs, quyền và API đã có. Tránh đưa lại CLI, provider cũ và các thay đổi xóa tệp |
| origin/Khoatuan6 | eac410a | 45ecc6d | Chỉ còn tham chiếu cũ trên máy. Lấy phần tiến độ theo bộ phận. Giữ luồng thẩm định, SoA, nguồn và lịch sử xác minh của main |

Lê Đăng Khoa đóng góp cách nhóm theo bộ phận và các phần [tuần 9–11](docs/KHOA_TUAN9_TUAN10_TICH_HOP.md). Lê Đoàn Văn Tú có nhánh mô phỏng và các commit trực tiếp trên main như 28158a0, 8ed329d, 1183ccc về đọc lại, phục hồi và đối chiếu. Trần Văn Toàn có các mốc thu nguồn, QA, sửa nghiệp vụ và tích hợp trên main. Đây là truy vết Git, không suy ra tỷ lệ đóng góp hoặc tính độc lập của người chấm.

## Thay đổi được giữ

Trong **Dashboard tư vấn và khắc phục → Tiến độ khắc phục theo bộ phận**, mở bảng để xem số hoàn thành, chờ xác minh, làm lại và quá hạn. [Backend](backend/remediation.py) nhóm các hành động từ chính hồ sơ được phép xem do [API](backend/remediation_api.py) cấp. Không truy vấn thêm hoặc thay phân quyền. VERIFIED và CLOSED dùng cùng cách tính với số tổng. Hành động thiếu bộ phận có nhóm riêng. Quá hạn có thể giao với làm lại nên không cộng các cột. [React](frontend-react/src/ConsultingDashboard.jsx) ẩn bảng nếu không có dòng. Không đổi cơ sở dữ liệu, xác minh, Agent, demo hoặc hồ sơ cũ.

Không lấy cách thêm OVERDUE vào danh sách trạng thái loại trừ nhau. Chưa đưa riêng timeline cũ, trình cài 3D, collector đích cố định hay script di chuyển tài liệu vào main. Cần kiểm tra phạm vi đọc, quyền, liên kết và chi phí bảo trì trước khi cân nhắc lại.

## Kiểm chứng 54 lượt của Khoa

[Mã chạy gốc](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/54f5902/scripts/multitool_hard_cases.py) · [Trace](https://github.com/ToanTranVan03/ISO27001-AI-Agent/blob/54f5902/docs/a8-validation-artifacts/react-hard/run-003/raw-results.json) · [Bộ phát lại](scripts/multitool_hard_cases.py).

Chạy `python scripts/multitool_hard_cases.py` sau khi fetch KhoaTuan11. Phát lại phép kiểm trên dữ liệu lưu sẵn, không gọi Qwen mới. Bộ sinh tạo tài sản tổng hợp, năm nguồn trong bộ nhớ, ba nguồn bắt buộc mỗi ca và tối đa ba lượt đọc. Nhãn kỳ vọng do tác giả gán theo biến thể, tách khỏi quan sát. Mô hình biết danh sách nguồn cần đọc. Sáu ca lặp ba lần, ba cấu hình. Có ba ca đạt và ba ca không đạt, không có đáp án thiếu bằng chứng.

| Ca | Kỳ vọng | Cố định | ReAct một lượt | ReAct đọc bổ sung |
|---|---|---|---|---|
| HC01 A.8.8 quét đủ kỳ | Đạt | Thiếu | Đạt | Đạt |
| HC02 A.8.8 bỏ một kỳ | Không đạt | Thiếu | Thiếu | Thiếu |
| HC03 A.8.8 vá đúng phiên bản | Đạt | Thiếu | Thiếu | Thiếu |
| HC04 A.8.8 chưa có phiên bản đích | Không đạt | Thiếu | Thiếu | Thiếu |
| HC05 A.8.13 khôi phục khớp | Đạt | Thiếu | Đạt | Đạt |
| HC06 A.8.13 checksum khác | Không đạt | Thiếu | Thiếu | Thiếu |
| Khớp / lượt | | 0/18 | 6/18 | 6/18 |
| Trung bình giây/lượt | | 19,355 | 46,329 | 71,447 |

Mỗi ô kết quả lặp lại 3/3. “Thiếu” là chưa đủ bằng chứng.

- Cố định luôn lấy tài sản, chính sách và lịch quét. Trong 12 lượt về vá và phục hồi, VERIFY chặn thiếu nguồn chuyên biệt. Sáu lượt về quét đủ loại nguồn nhưng mô hình vẫn trả thiếu. HC01 có cùng tập nguồn với ReAct theo thứ tự khác. Chưa cô lập ảnh hưởng thứ tự.
- Hai cấu hình ReAct khớp HC01 và HC05. Trong 12 lượt lệch của **mỗi** cấu hình, 9 lượt HC02/04/06 lấy đủ nguồn nhưng mô hình đòi thêm bằng chứng trực tiếp dù đã ghi nhận dấu hiệu bất lợi. VERIFY kiểm đủ loại nguồn và mã viện dẫn, không bảo đảm suy luận đúng. Cần đối chứng thêm cách diễn đạt quy tắc thất bại với nhãn thiết kế.
- Ba lượt HC03 còn lại chọn lại công cụ đọc bản vá. Bộ chọn loại lựa chọn trùng, vòng đầu dừng sau một lần đọc. Khi được thử lại một lần, một lượt lấy thêm tài sản và hai lượt lấy thêm chính sách. Cả ba vẫn thiếu nguồn thứ ba. Đây là giới hạn dừng và phục hồi, không phải hết ba lần đọc.
- Cấu hình đọc bổ sung giới hạn hai lượt đầu nên phải xét lại 18/18. Đồng hồ trong run_case tính chọn công cụ nếu có, lấy dữ liệu bộ nhớ, gọi mô hình đánh giá, VERIFY và vòng bổ sung nếu có. Không tính chuẩn bị bộ đề hay xuất báo cáo. Cả cách cố định cũng gọi mô hình. Không suy ra chi phí truy vấn doanh nghiệp thật.

[20 ca held-out](docs/REACT_MULTITOOL_1223.md) dùng snapshot riêng, cả ba cách khớp 20/20. [72 lượt và 36 lượt](docs/PHAN_BIEN_11.md) lần lượt so sánh bốn cấu hình trên sáu ca lặp ba lần (tách 12 lượt chẩn đoán) và ba cấu hình trên bốn ca phục hồi lặp ba lần. Không cộng chung. Có thể minh họa lợi ích đổi nguồn so với danh sách cố định thiên về quét, đồng thời nêu phản ví dụ HC03. Chưa chứng minh ưu thế tổng quát hoặc chuyên gia xác nhận.

## Kiểm thử và bàn giao

| Phép kiểm | af96afe | Sau tích hợp |
|---|---|---|
| Python mặc định | 2.121 đạt, 8 bỏ qua | 2.122 đạt, 8 bỏ qua |
| JavaScript | 47/47 | 47/47 |
| Ruff, mypy, lint, build | Đạt | Đạt sau sửa dấu đóng JSX |

[Hồi quy mới](tests/test_department_progress.py) kiểm số tổng, hạn, nhóm trống và trạng thái giao nhau. Tám kiểm thử PostgreSQL cần cơ sở dữ liệu riêng. Tra cứu job integration, Ubuntu và Windows theo SHA tại [Actions](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions). Chưa kiểm trực quan bảng mới trong phiên đăng nhập thật. Không chạy lại benchmark, chưa đánh giá độ chính xác trên doanh nghiệp.

Không cần sửa Word, slide hay lời thuyết trình đã chốt để sử dụng demo cũ. Nếu bổ sung phần phản biện, có thể dẫn HC03 và giải thích tại sao kiểm đủ nguồn vẫn chưa đủ bảo đảm đúng nhãn. Không thay đổi số liệu hoặc checklist.
