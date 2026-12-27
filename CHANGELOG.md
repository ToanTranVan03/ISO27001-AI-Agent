# Nhật ký thay đổi

## 27/12/2026 · Rà soát phản biện

- Ghi biên bản đối chứng Lynis là **BLOCKED**: Docker daemon từ chối truy cập, image lab chưa có Lynis, chưa có `lynis-report.dat`/`lynis.log`; không thay bằng kết quả host. [Biên bản](docs/DOI_CHIEU_LYNIS_LAB_A8.md)
- Chạy 6 ca ReAct khó × 3 lần cho ba cấu hình Qwen: khớp 0/18 với đọc cố định, 6/18 với ReAct một lượt và 6/18 với ReAct thu lại; thời gian trung bình 19,355 s / 46,329 s / 71,447 s. Vòng `VERIFY → reconsider` xuất hiện 18/18 lượt thu lại nhưng không tăng độ chính xác so với một lượt. [Trace và giới hạn](docs/REACT_MULTITOOL_1223.md#pha-22--bộ-ca-khó-react-lặp-ba-lần--27122026)
- Chuẩn bị bộ chấm mù A.8 mở rộng sáu tiêu chí tổng hợp cùng công cụ tính Agreement, Cohen’s Kappa và Macro-F1. Phiếu ngoài nhóm chưa có người chấm.
- Gộp `KhoaTuan11` vào nhánh rà soát `fix/phan-bien-2612`; đây không phải merge vào `main`.

## 23/12/2026 · ReAct nhiều nguồn và A.6.3

- Bổ sung ba nhóm reader, trace lựa chọn nguồn, phản hồi thiếu bằng chứng từ `VERIFY` và luồng A.6.3. Bộ held-out cũ đạt 20/20 nhãn thiết kế ở mỗi cấu hình, một lượt mỗi ca; không cho thấy ReAct vượt baseline.
- Số 113/113 là kết quả mẫu mô phỏng tích lũy nhiều lượt. Checklist vẫn 11/15 PASS; AC06 0/27 và A.8.8 0/2 nhãn chuyên gia. [Báo cáo](docs/REACT_MULTITOOL_1223.md)

## 20/12/2026 · Nghiệm thu ABC

- Kiểm tra luồng ABC trên 150 nhân viên mô phỏng, các đường đánh giá 56 control và giới hạn của phép nghiệm thu. [Báo cáo nghiệp vụ](docs/archive/ABC_NGHIEM_THU_NGHIEP_VU_1220.md) · [bàn giao](docs/archive/ABC_BAN_GIAO_CUOI_1220.md)

## 14/12/2026 · AC11 trước VM

- Nối preflight PowerShell Direct cho Hyper-V và kiểm giao thức/ca lỗi bằng adapter thử. Chưa chạy trên Windows guest; AC11 vẫn BLOCKED. [Biên bản](docs/archive/AC11_KIEM_THU_TRUOC_VM_1213.md)

## 13/12/2026 · Zlib1g và kiểm định nghiệp vụ

- Đóng hành động kế nhiệm `zlib1g` cho một gói Debian lab; không đóng toàn A.8.8 và không đổi checklist. [Biên nhận](docs/archive/ZLIB1G_CLOSED_1213.md)
- Fast-forward bản sửa nghiệp vụ vào `main`; checklist tại thời điểm ghi nhận là 11/15 PASS. [Kiểm định](docs/archive/FINAL_BUSINESS_VALIDATION_1213.md)

## 12/12/2026 · Ma trận hồ sơ

- Bổ sung bộ luật hồ sơ có cấu trúc cho 56 mã và báo cáo mẫu theo tiêu chí; tài liệu nêu rõ đây không phải 56 phép đo thiết bị hoặc xác nhận toàn bộ nội dung ISO. [Ma trận và phạm vi](docs/CONTROL_56_DELIVERY_1212.md) · [quy tắc](docs/CONTROL_RECORD_RULES_56.md)
