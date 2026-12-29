# Phiếu thu hoặc thay nguồn cho đợt chính

Mốc 2026-11-29T17:54:38.574680+07:00 · `72b73e4` · Đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976`.

Rà qua API đọc hồ sơ. 37 control thiếu nguồn ngoài preset, A.6.2 cần thay. 18 control có bản thu lab qua kiểm tra kỹ thuật; phạm vi tiêu chí vẫn chờ thẩm định. Trong tổng số 29 control có bản ghi nguồn, có 10 control chỉ có preset. 56 dòng SoA chờ quyết định áp dụng, 0 thẩm định hiện hành, SoA là dự thảo.

### Rà nguồn thay thế A.6.2 ngày 30/11/2026

- Tra cứu chỉ đọc đợt `7f7c009b-bdcd-5b33-934e-15251ad2c976`. Tệp đã nộp vẫn có lỗi `too_little_extracted_text`. Ba snapshot doanh nghiệp còn lại cho biết bối cảnh danh mục. Manifest nhận nguồn A.6.2 đang trống. Chưa tìm thấy tài liệu thay thế trong workspace.
- **Cần xin từ chủ hồ sơ Nhân sự** — Bản hợp đồng lao động hoặc phụ lục đã ký, đủ nội dung đọc được về trách nhiệm ATTT, ngày hiệu lực và nhóm áp dụng trong kỳ đánh giá. Nếu giấy tờ được lưu riêng, kèm bản ghi ký hoặc xác nhận điện tử đối chiếu được với mã hợp đồng/phụ lục và phiên bản điều khoản. Dùng bản sao được phép chia sẻ và che dữ liệu cá nhân ngoài phần cần thẩm định.
- **Người thực hiện** — Toàn liên hệ chủ hồ sơ Nhân sự. Người phụ trách ATTT xác nhận điều khoản trong phạm vi. Khi có nguồn, chuẩn bị hồ sơ `EVID_PPL_CONTRACT_NDA` cho đúng đợt và A.6.2, kiểm tra khả năng trích xuất, lập viện dẫn theo trang hoặc mục trước khi chuyển người đánh giá thẩm định. Trạng thái hiện tại là **Chờ nguồn thay thế**.

Các mục dưới đây là yêu cầu thu tài liệu hoặc phép đo theo rubric nghiên cứu. Nộp bản gốc đọc được, ghi đối tượng, môi trường, thời điểm, xuất xứ và người chịu trách nhiệm, rồi đối chiếu đủ tiêu chí trong hàng. Hồ sơ nhạy cảm dùng bản che thông tin theo quyền được giao. Nguồn thiếu một tiêu chí cần ghi rõ phần chưa bao phủ.

Bản chụp đợt và hồ sơ nguồn được lưu trong phạm vi nội bộ. Tài liệu có thể mở từ repo gồm ma trận phạm vi và bản SoA dự thảo của mốc bảo vệ. [Ma trận 56 dòng](../../a8-results/matrix56-defense-2911.csv) · [SoA dự thảo tại mốc bảo vệ](../../a8-results/soa56-defense-draft-2911.json) · [Hồ sơ tiếp nhận](THU_HO_SO_VA_THAM_DINH_56.md)

Ngày 01/12/2026 đã kiểm lại API và thư mục tiếp nhận trên mốc `2199858`. Có **56 manifest trống**, chưa có tệp mới. Trong **19/56** control có nguồn ngoài preset, **18** có nguồn lab đọc được và A.6.2 chờ bản thay thế vì chỉ trích được một ký tự. **37/56** còn thiếu nguồn ngoài preset, **56** chờ quyết định áp dụng và **0** có thẩm định hiện hành. SoA vẫn là dự thảo. Bản chụp ma trận 56 dòng, trạng thái thẩm định và fingerprint SoA lưu nội bộ tại `work/week8-source-matrix-2199858-1201.json`. [Yêu cầu nguồn của bốn control ưu tiên](../reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md#yêu-cầu-nguồn-ưu-tiên-ngày-0112)

| Control | Nguồn cần thu và nội dung kiểm | Bộ phận đề nghị | Phạm vi cần ghi |
| --- | --- | --- | --- |
| A.6.1 | Tồn tại hồ sơ kiểm tra lý lịch; Có xác nhận từ bộ phận nhân sự (HR) | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.2 | Thay bc.docx bằng hợp đồng hoặc phụ lục đọc được; có điều khoản ATTT, ngày hiệu lực, phạm vi và xác nhận ký. Lỗi bản cũ: too_little_extracted_text. | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.3 | Tỷ lệ nhân sự hoàn thành khóa học đạt 100%; Có bài kiểm tra đánh giá nhận thức | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.4 | Có tài liệu quy trình xử lý kỷ luật đã ban hành; Được truyền đạt đến toàn bộ nhân viên | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.5 | Có checklist thu hồi tài sản; Biên bản xác nhận cắt quyền truy cập hệ thống | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.6 | Danh sách nhân sự/đối tác đã ký NDA; Văn bản NDA còn hiệu lực | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.7 | Có chính sách remote work; Thiết bị từ xa được cài đặt bảo mật và VPN | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.6.8 | Có kênh/biểu mẫu báo cáo sự cố; Nhật ký ghi nhận sự kiện ATTT | Nhân sự / người phụ trách ATTT | Nhóm nhân sự/đối tác trong đợt và kỳ đánh giá |
| A.7.1 | Sơ đồ phân chia khu vực an ninh; Checklist kiểm tra cửa/khóa vật lý đạt yêu cầu | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.2 | Có nhật ký quẹt thẻ/sinh trắc học; Chỉ những người được cấp quyền mới được vào phòng Server | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.3 | Biên bản kiểm tra an toàn định kỳ; Quy định khóa cửa ngoài giờ làm việc | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.4 | Hệ thống CCTV hoạt động; Thời gian lưu trữ video đáp ứng quy định | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.5 | Biên bản nghiệm thu/bảo trì PCCC; Cảm biến nhiệt độ, độ ẩm hoạt động | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.6 | Nhật ký giám sát khách/nhà thầu; Quy định cấm quay phim/chụp ảnh | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.7 | Biên bản kiểm tra bàn làm việc sạch; Máy tính có cấu hình tự khóa màn hình | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.8 | Danh mục tài sản có ghi nhận vị trí vật lý; Thiết bị quan trọng được đặt trong tủ rack có khóa | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.9 | Biên bản bàn giao thiết bị mang ra ngoài; Thiết bị được mã hóa ổ cứng | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.10 | Danh mục thiết bị lưu trữ (USB, ổ cứng rời); Chính sách kiểm soát sử dụng USB | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.11 | Nhật ký bảo trì UPS, máy phát điện; Biên bản kiểm tra hệ thống làm mát | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.12 | Hệ thống dây cáp được đi trong máng/ống bảo vệ; Biên bản kiểm tra hạ tầng vật lý | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.13 | Có hợp đồng/lịch bảo trì; Biên bản bảo trì thiết bị lưu hệ thống | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.7.14 | Biên bản xóa dữ liệu (wiping) đạt chuẩn; Biên bản tiêu hủy vật lý đối với ổ cứng hỏng | Hành chính / an ninh vật lý | Địa điểm, khu vực hoặc mã tài sản trong đợt; kỳ đánh giá |
| A.8.4 | Cấu hình Git bảo vệ branch (branch protection); Phân quyền read/write kho mã nguồn rõ ràng | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.6 | Hệ thống giám sát CPU/RAM/Disk đang thu thập dữ liệu; Cấu hình cảnh báo khi quá ngưỡng dung lượng | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.11 | Cấu hình hoặc quy tắc che giấu dữ liệu PII; Dữ liệu nhạy cảm bị ẩn trên môi trường không phải Production | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.14 | Cấu hình High Availability (HA) hoặc Load Balancing; Tài liệu kiến trúc hệ thống dự phòng | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.18 | Giới hạn quyền thực thi các file SUID/SGID; Danh sách công cụ quản trị được cấp quyền hợp lý | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.21 | Tài liệu yêu cầu SLA bảo mật với nhà cung cấp mạng; Cấu hình bảo mật dịch vụ mạng (DNS, VPN) | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.23 | Cấu hình Proxy/DNS lọc web; Danh sách blacklist tên miền/IP bị cấm | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.25 | Tài liệu quy trình SDLC; Có pipeline CI/CD tích hợp quét bảo mật mã nguồn | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.26 | Tài liệu đặc tả yêu cầu bảo mật phần mềm (VD: theo OWASP ASVS) | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.27 | Tài liệu thiết kế kiến trúc bảo mật; Bằng chứng triển khai theo kiến trúc đã duyệt | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.28 | Quy chuẩn lập trình an toàn (Secure Coding Guidelines); Kết quả quét mã tĩnh (SAST report) không có lỗi nghiêm trọng | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.29 | Báo cáo kiểm thử động (DAST) hoặc Pentest report; Biên bản nghiệm thu bảo mật | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.30 | Hợp đồng thuê ngoài có điều khoản bảo mật; Biên bản rà soát mã nguồn do bên gia công bàn giao | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.31 | Danh sách máy chủ/mạng phân định rõ các môi trường; Tài khoản dev không thể truy cập DB Production | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.33 | Quy định làm ẩn danh dữ liệu test; Bằng chứng dữ liệu trên môi trường test là dữ liệu giả lập (synthetic) | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
| A.8.34 | Tài khoản audit chỉ được cấp quyền Read-Only; Kế hoạch kiểm toán được phê duyệt trước khi chạy scan | IT / vận hành / ATTT | Ứng dụng, kho mã, máy hoặc cấu hình dịch vụ trong phạm vi; kỳ đánh giá |
