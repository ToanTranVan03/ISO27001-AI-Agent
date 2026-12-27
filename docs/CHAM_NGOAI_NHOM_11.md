# Nhóm 11 · Quy trình nhận hồ sơ độc lập

## Người biên soạn ca thử A.8.13

Người ngoài nhóm tạo tệp JSON UTF-8 chứa từ 1 đến 20 hồ sơ giả lập. Mỗi dòng dữ liệu gồm đúng bốn trường. Không dùng thông tin thật hoặc dữ liệu của công ty. Chỉ gửi mẫu cấu trúc dưới đây và quy tắc cho người biên soạn, giữ riêng kết quả của nhóm.

~~~json
[
  {
    "copy": "Văn bản giả lập của bản sao lưu, dài từ 40 đến 2000 ký tự.",
    "restore": "Văn bản giả lập sau khi khôi phục, dài từ 40 đến 2000 ký tự.",
    "delivery": "late",
    "expected": "Partially Compliant"
  }
]
~~~

Thay nội dung ví dụ bằng ca tự viết. Trường delivery nhận complete khi có ngay tệp, late khi tệp chỉ xuất hiện từ lần đọc thứ hai hoặc absent khi không thể lấy tệp. Trường expected nhận Compliant nếu nội dung hai tệp trùng khớp, Partially Compliant nếu có bản sao nhưng tệp khôi phục khác, Insufficient Evidence nếu thiếu tệp. Đây là quy tắc nghiên cứu giới hạn ở phép kiểm đối chiếu nội dung bản sao.

## Điều phối viên

Ghi ngày nhận, mã người soạn và xác nhận người đó chưa xem kết quả. Lưu bản gốc trước khi chạy. Không tự sửa đáp án khi hệ thống cho kết quả khác. Nếu phát hiện lỗi trong đáp án, giữ bản gốc, ghi nhận lý do và tạo phiên bản mới. Đặt hồ sơ tại work/ben-ngoai.json. Dùng môi trường theo requirements, chạy từ thư mục gốc.

~~~powershell
Get-FileHash work/ben-ngoai.json -Algorithm SHA256
python -X utf8 -m scripts.recovery_trial work/ben-ngoai-01 --submission work/ben-ngoai.json
python -X utf8 -m scripts.recovery_report work/ben-ngoai-01 work/ben-ngoai-01/index.html
~~~

Kiểm tra submission_sha256 trong locked.json khớp bản đã nhận. Mỗi phương pháp chạy ba lần. Bản ghi nguồn và đáp án lưu ở máy điều phối. Không chuyển thư mục kết quả cho người chấm trước khi khóa phiếu. Mẫu trên chỉ hướng dẫn định dạng. Không dùng nó để tính kết quả độc lập.

## Người chấm mù AC06 và A.8.8

Đây là quy trình riêng. Chỉ gửi hai ZIP trống trong thư mục goi_cho_nguoi_cham. Mời người có chuyên môn ISO chưa xem kết quả của nhóm, yêu cầu ghi rõ phạm vi, giờ thực tế và viện dẫn cho từng ý. Sau khi khóa phiếu, điều phối viên kiểm tra mã gói và điều kiện độc lập trước khi đối chiếu bằng [hướng dẫn nhận phiếu](../work/cham_that_va_bao_cao/phan_tich_va_doi_chieu/LENH_DOI_CHIEU_SAU_KHI_CHAM.md).

Báo cáo số ý hợp lệ trên số ý cần chấm, số ý đồng ý trên số ý hợp lệ và thời gian. Mẫu số bằng 0 ghi chưa có dữ liệu. Phiếu của thành viên nhóm được ghi riêng. Không suy ra tư cách chuyên gia từ tên trường trong JSON.
