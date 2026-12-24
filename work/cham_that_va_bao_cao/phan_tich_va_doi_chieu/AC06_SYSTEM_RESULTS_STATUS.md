# Trạng thái snapshot hệ thống AC06

Snapshot gốc 27 ý được tài liệu lịch sử tham chiếu là `work/ac06-intake-1210/system-results.json`, nhưng đường dẫn đó không tồn tại trong checkout này.

Tệp `work/intake-portable/ac06-result.json` có 27 dòng, nhưng là báo cáo `MOCK_TEST_ONLY-C06`, ghi `test_data=true` và reviewer dữ liệu thử. `packet_sha256` trong tệp là `4ac9b86e3e07bcec7521f24b33b6c2acd60e2e13aae9e136ad5c7d5f19966884`, không trùng gói lịch sử. Không đổi tên hoặc dùng tệp đó làm snapshot thật cho so sánh.

Hành động cần có: đặt snapshot hệ thống thật, có nguồn trace và khớp 9 câu hỏi/câu trả lời của ZIP tái tạo, tại `work/cham_that_va_bao_cao/phan_tich_va_doi_chieu/AC06-system-results.json`. Sau đó kiểm hash và chạy đúng lệnh AC06 trong `LENH_DOI_CHIEU_SAU_KHI_CHAM.md`.
