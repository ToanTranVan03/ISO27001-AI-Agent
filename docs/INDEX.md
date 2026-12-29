# Nhóm 11 · Đọc hồ sơ theo câu hỏi

Tài liệu theo giai đoạn được lưu tại [kho lịch sử](archive/). Giữ đường dẫn trực tiếp cho tài liệu được phần mềm, bộ kiểm thử và báo cáo sử dụng. Tra [đóng góp của Khoa](KHOA_TUAN9_TUAN10_TICH_HOP.md) theo mốc tích hợp.

| Cần kiểm tra | Tài liệu chính |
|---|---|
| 1. Sản phẩm làm gì và chạy thế nào? | [Tổng quan](../README.md) và [cài đặt](../CHAY_LOCAL.md) |
| 2. Thành phần nào quyết định? | [Kiến trúc](ARCHITECTURE.md) |
| 3. Phạm vi 56 mã | [Ma trận](MA_TRAN_56_CONTROL.md) |
| 4. Điều kiện nghiệm thu nội bộ | [AC01–AC15](ACCEPTANCE.md) |
| 5. Cách đo và lỗi đã gặp | [Thực nghiệm](EXPERIMENT.md) |
| 6. Chọn nhiều nguồn và mẫu số ABC | [Thử nghiệm ngày 23/12](REACT_MULTITOOL_1223.md) |
| 7. Thứ tự đọc, đối chứng và đóng góp | [Phản biện](PHAN_BIEN_11.md) và [các nhánh](../BAO_CAO_TONG_HOP_TICH_HOP_CAC_NHANH.md) |
| 8. Cách nhận hồ sơ bên ngoài | [Giao thức](CHAM_NGOAI_NHOM_11.md) |
| 9. Demo khi mất mạng | [Mở trên máy sau khi tải mã nguồn](defense/start.html) |
| 10. Tiến độ và kiểm thử | [Nhật ký](../ke_hoach_nhat_ky_tuan/TUAN_11.md) và [trạng thái](IMPLEMENTATION_STATUS.md) |

[Lịch sử](../CHANGELOG.md), nhật ký build cũ và thư mục bằng chứng giữ nguyên đường dẫn để truy lại phiên bản. AGENTS.md và CODEX_BUILD_SPEC.md dành cho phát triển. Chọn compose.yaml cho nền thử PostgreSQL, docker-compose.enterprise-lab.yml cho ứng dụng doanh nghiệp, docker-compose.a8.yml cho lab A.8.

[Hồ sơ nguồn](evidence/) · [Biên bản kiểm tra](verification/) · [Điều kiện phòng lab](technical/)

## Phép kiểm bổ sung ngày 29/12 trên 1349567

Năm ca tổng hợp do Codex soạn, ba lần mỗi cách. Mỗi bản sao là chuỗi UTF-8 “Sổ bàn giao mô phỏng của trạm lưu trữ B. Số phiếu 0017. Phiên bản 06.” nối trực tiếp số i từ 0 đến 4. Trường restore giống copy, riêng i = 1 và 4 thay 0017 bằng 0018. Theo thứ tự, delivery là complete, complete, absent, late, late. Nhãn khóa trước lần lượt là Compliant, Partially Compliant, Insufficient Evidence, Compliant, Partially Compliant. Dùng [định dạng và lệnh chạy](CHAM_NGOAI_NHOM_11.md) với thư mục mới. Không dùng mã R của lượt này để tra hồ sơ cũ.

| Cách đọc | Khớp | Báo thiếu nhầm | Số lần đọc | Gọi Qwen | Trung bình / trung vị (giây) |
|---|---:|---:|---:|---:|---:|
| Một lần | 9/15 | 6 | 15 | 0 | 0,01442 / 0,00175 |
| Thử lại theo luật | 15/15 | 0 | 24 | 0 | 0,00205 / 0,00211 |
| ReAct và VERIFY | 15/15 | 0 | 24 | 25 | 2,19134 / 2,28853 |

Chỉ có một công cụ hợp lệ. ReAct đọc lại 9/15 sau VERIFY, 6 lượt có tệp mới và đánh giá lại, 3 lượt vẫn thiếu. Một đề xuất dừng được yêu cầu xét lại. Không có lần thực thi sai công cụ. Tệp vắng mặt trong cả ba lần thử của mỗi phương pháp. Đồng hồ bao gồm khởi tạo trong lượt, thứ tự chạy có thể ảnh hưởng thời gian. Kết quả cho thấy tác dụng của đọc lại, chưa chứng minh lợi thế của mô hình. [Bản lưu cũ](defense/recovery11.html) có bốn ca, mẫu số riêng 12 lượt mỗi cách.

Đối chứng bằng python -m scripts.review_lynis với ảnh tạo từ docker/review-lynis.Dockerfile trên lab riêng. Lynis 3.0.8 và bộ đọc A.8.8 khớp 4/4 trường Debian 12, gồm tên hệ điều hành, phiên bản, base-files và dpkg. Container không có mạng nên không cập nhật được chỉ mục gói. Chỉ so kiểm kê trong cùng container, không kết luận về tình trạng vá hoặc toàn bộ A.8.8. [Đối chiếu lịch sử](review-linux.json).
