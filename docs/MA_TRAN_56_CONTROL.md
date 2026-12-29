> **Cập nhật connector 56:** đã có thu thư mục tài liệu/cấu hình/log cho toàn phạm vi, thẩm định và phê duyệt SoA có phiên bản. Các ô "chưa có collector chuyên biệt" bên dưới nói về probe theo nghiệp vụ, không phủ nhận connector hồ sơ chung. Xem [hướng dẫn hồ sơ 56](archive/development/THU_HO_SO_VA_THAM_DINH_56.md).

# Ma trận triển khai toàn bộ 56 control

**Bổ sung 23/12/2026:** [A.6.3 nhận thức và ReAct nhiều nguồn](REACT_MULTITOOL_1223.md).
Giữ bộ ABC cũ 112/113. Ma trận tích lũy có 113/113 dòng tiêu chí có kết quả mẫu
sau bổ sung A.6.3 và kiểm lại viện dẫn A.8.28; không phải một đợt chạy mới đủ
56 control hoặc 113/113 Đạt ISO. Checklist vẫn 11/15 PASS.

**Mốc 12/12/2026:** [Bảng trước–sau và phép đối chiếu riêng đủ 56 mã](CONTROL_56_DELIVERY_1212.md).
56 mã đã có profile hồ sơ chạy trong graph/React và kiểm thử riêng; 18 probe lab
đại diện được giữ riêng. Bảng dưới là mô tả nền trước lần bổ sung này, không dùng
để suy ra hiện tại còn25 mã chưa có luật. Chưa kết luận hoàn tất toàn nội dung ISO.

## Phạm vi thống nhất

Đồ án phải triển khai phạm vi 56 control: 8 A.6 (con người), 14 A.7 (phần cứng/vật lý), 34 A.8 (phần mềm/kỹ thuật). 18 A.8 là nhóm ưu tiên thực nghiệm sâu theo góp ý sau tuần 4, không phải thu hẹp đề tài.

Có tên trong danh mục hoặc có đường nhận tài liệu không đồng nghĩa đã tự động hóa hay hoàn thành control. Các ngưỡng/tiêu chí hiện có cần người phụ trách rà soát.

## Tiến độ năng lực hiện tại

| Control | Tên | Nhóm ưu tiên | Năng lực hiện có | Việc phải hoàn thiện |
|---|---|---|---|---|
| A.6.1 | Screening | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.2 | Terms and conditions of employment | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.3 | Information security awareness, education and training | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.4 | Disciplinary process | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.5 | Responsibilities after termination or change of employment | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.6 | Confidentiality or non-disclosure agreements | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.7 | Remote working | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.6.8 | Information security event reporting | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.7.1 | Physical security perimeters | Phạm vi 56 | Collector/rule lab đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.7.2 | Physical entry | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.3 | Securing offices, rooms and facilities | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.4 | Physical security monitoring | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.5 | Protecting against physical and environmental threats | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.6 | Working in secure areas | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.7 | Clear desk and clear screen | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.8 | Equipment siting and protection | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.9 | Security of assets off-premises | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.10 | Storage media | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.11 | Supporting utilities | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.12 | Cabling security | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.13 | Equipment maintenance | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.7.14 | Secure disposal or re-use of equipment | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.1 | User endpoint devices | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.2 | Privileged access rights | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.3 | Information access restriction | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.4 | Access to source code | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.5 | Secure authentication | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.6 | Capacity management | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.7 | Protection against malware | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.8 | Management of technical vulnerabilities | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.9 | Configuration management | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.10 | Information deletion | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.11 | Data masking | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.12 | Data leakage prevention | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.13 | Information backup | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.14 | Redundancy of information processing facilities | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.15 | Logging | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.16 | Monitoring activities | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.17 | Clock synchronization | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.18 | Use of privileged utility programs | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.19 | Installation of software on operational systems | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.20 | Networks security | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.21 | Security of network services | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.22 | Segregation of networks | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.23 | Web filtering | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.24 | Use of cryptography | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.25 | Secure development life cycle | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.26 | Application security requirements | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.27 | Secure system architecture and engineering principles | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.28 | Secure coding | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.29 | Security testing in development and acceptance | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.30 | Outsourced development | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.31 | Separation of development, test and production environments | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.32 | Change management | 18 A.8 ưu tiên | Raw lab A.8 đại diện + luồng tài liệu | Rà rubric, bổ sung bằng chứng còn thiếu, người đánh giá chấm độc lập; chưa coi đạt toàn control |
| A.8.33 | Test information | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |
| A.8.34 | Protection of information systems during audit testing | Phạm vi 56 | Nộp tài liệu PDF/DOCX, Agent đánh giá và lịch sử; chưa có collector chuyên biệt | Xác định nguồn thực, bổ sung collector/tác vụ thu bằng chứng phù hợp; kiểm chứng với người đánh giá |

## Màn hình và kết quả

- Phạm vi 56 control là màn hình mặc định: lọc ba nhóm, xem tiêu chí, bằng chứng và lịch sử, nộp tài liệu, chạy đánh giá của đợt.
- Kết quả ca thử A.8 hiển thị riêng, không ghi đè kết luận đánh giá doanh nghiệp. Người đang chấm mù không thấy kết quả ca thử qua bảng tổng quan.
- SoA đủ 56 dòng: tính áp dụng mặc định chưa xác định, quyết định có người ghi nhận/căn cứ/kế hoạch; toàn bộ vẫn là dự thảo chờ thẩm định. SoA 18 A.8 là báo cáo con, không thay SoA 56.
- Chưa đánh giá không tự thành đạt; chưa có collector không tự thành không áp dụng.
- Bảng hỗ trợ hiện tại: 27 control có một phần kiểm tra lab (18 ưu tiên cộng nhóm collector cũ, trừ phần giao nhau); 29 control có luồng tài liệu nhưng chưa có collector riêng. Đây là phân loại năng lực, không phải 27 control đã hoàn tất hoặc đã tuân thủ.

## Thứ tự thực hiện tiếp

1. Người phụ trách xác nhận tiêu chí và nguồn bằng chứng cho đủ 56.
2. Đánh giá sâu 18 A.8, thu nhãn người thật theo giao thức chấm mù.
3. Mở rộng các nguồn còn thiếu của A.6/A.7/A.8 theo ma trận, không quay lại phát triển văn phòng 3D.
4. Đánh giá từng control từ bằng chứng thật trong lab/hồ sơ; xử lý phần thiếu và ghi lịch sử.
5. Rà soát tính áp dụng và hoàn thiện SoA toàn phạm vi 56 với người có thẩm quyền.
