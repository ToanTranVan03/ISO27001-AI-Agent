# Đối chiếu cùng tài sản · A.8.8

Giữ [báo cáo Edge gốc](a8-results/a88-react-ui-acceptance-2911.json), lượt `032917c6-262d-4d02-af28-88ed8adfa387`, và `Goi-doi-chieu-A88-cung-tai-san-2911.zip` (file local), mã `A88-SAME-ASSET-EDGE-2911`. Rubric nghiên cứu `a88-collab-rubric-v1` chỉ bao phủ hai tiêu chí đại diện. ZIP SHA-256 `55d7de1b650e43d09367192db87255fbd1fd1b21bad6d60f32da80d69988e844`. Đã tính lại hash các tệp trong manifest và khớp byte hai nguồn LIVE với trace.

## Tài sản và ánh xạ khóa trước khi tính

Container Debian 12 Bookworm `08b11382ce92`, image `sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db`. Metadata Docker lúc rà ghi container đang chạy, bắt đầu lúc 17:28:57 ngày 29/11/2026 (UTC+7). Mốc so sánh lấy trạng thái đã ghi trong bộ nguồn đông lạnh sau đây. Container trùng ID/image khi rà lại chưa đủ để xác nhận nội dung hệ thống vẫn y hệt thời điểm đo.

| Nguồn và thời điểm UTC+7 ngày 29/11/2026 | Dữ kiện và phạm vi tương đương | Ngoài phạm vi phép đọc |
| --- | --- | --- |
| `WEB-d755782d3355988b69fce1647d8b5abf`, 19:16:49 | Đọc kiểm kê đã lưu và danh mục cảnh báo mô phỏng. Thể hiện khả năng thu gói cho tiêu chí quét. | Tần suất, lịch sử nhiều kỳ, nguồn cảnh báo thực và kết quả quét toàn phạm vi. |
| `LIVE-A88-b9a1e48809249f38de5f`, 20:50:24 | `dpkg-query` ghi `base-files 12.4+deb12u15` và `dpkg 1.21.23`. Đây là phiên bản hiện trạng trên container. | Phiên bản trước và sau cùng VM, mã bản vá, biên nhận và trạng thái khởi động lại. |
| `LIVE-A88-8603d879ae3fe24b2790`, 20:50:26 | `/etc/os-release` xác nhận Debian 12 Bookworm cho cả hai phép đối chiếu. | Mức đáp ứng tiêu chí quét định kỳ hoặc quy trình vá OS. |

Hash từng nguồn, rubric và mẫu phiếu nằm trong `manifest.json` của ZIP. Nếu trạng thái nguồn thay đổi, lập lượt mới và khóa lại nguồn cho cả hai bên. Không ghép lần thu mới vào kết quả Edge gốc.

## Kết quả đối chiếu

| Tiêu chí | Agent và nguồn đã đọc | Tham chiếu | Khớp/lệch |
| --- | --- | --- | --- |
| Quét lỗ hổng định kỳ | Báo thiếu lịch sử quét trong lý do cấp control. Căn cứ là bản kiểm kê WEB, hai nguồn LIVE chỉ bổ sung hiện trạng và định danh. | Chờ phiếu độc lập. Rubric yêu cầu chính sách và báo cáo gốc qua các kỳ đúng đích/phạm vi. | Chưa tính. |
| Vá hệ điều hành | Báo thiếu hồ sơ vá OS trên VM trong lý do cấp control. Hai nguồn LIVE chỉ cho biết phiên bản gói và OS hiện hành. | Chờ phiếu độc lập. Rubric yêu cầu gói trước–thực thi–sau cùng VM và phiếu duyệt. | Chưa tính. |

Agent trả một kết luận cấp control, **Chưa đủ bằng chứng**. Hai dòng trên diễn giải lý do đã xuất. Chỉ ghép control khi cả hai tiêu chí có nhãn hợp lệ cùng bộ nguồn. Theo rubric, thiếu một tiêu chí bắt buộc thì kết luận thiếu bằng chứng. Khi đủ cả hai, hai đạt là tuân thủ, một đạt là tuân thủ một phần, hai không đạt là không tuân thủ.

| Chỉ số | Số đếm và mẫu số hiện có |
| --- | --- |
| Khớp chuyên gia | **0/2** tiêu chí có nhãn hợp lệ. Chưa có mẫu số để tính số khớp hoặc tỷ lệ. |
| Control đúng/sai | **0/1** control đủ điều kiện đối chiếu. Chưa tính đúng/sai. |
| Báo thiếu đúng lúc và báo thiếu nhầm | **0** ca tham chiếu xác nhận thiếu và **0** ca tham chiếu xác nhận đủ. Agent báo thiếu một lượt, chưa phân loại đúng hay nhầm. |
| Thời gian từng bên | **19,360 giây** từ gọi đến hoàn tất đồ thị. **22,711 giây** từ mở đúng đợt sau đăng nhập đến kiểm tra báo cáo Edge. Chấm tay đo từ lúc mở gói đến khóa phiếu. Chưa có phép đo tương đương để so tốc độ. |

Đã kiểm tra tại container: thiếu cả `lynis` và `oscap`, cache APT chưa có kết quả cho hai gói. Lúc đó chưa có bản chạy hay báo cáo gốc. Kể cả khi có công cụ, phép kiểm phiên bản/cấu hình hiện trạng chỉ chia sẻ dữ kiện thành phần, chưa có mục tương đương để chấm hai tiêu chí này. Nếu thử công cụ trên trạng thái mới, cần môi trường cô lập, quyền và profile chỉ đọc đã xác nhận. Khóa lại nguồn hai bên trên cùng trạng thái rồi chỉ tính mục ánh xạ được.

**Cập nhật 27/12/2026:** đã chạy Lynis 3.1.7 thật trên container `iso-a8-lab` (hardening index 62, 229 phép kiểm; report SHA-256 `8113fe8b…2d4a93`, log SHA-256 `20a39e5d…34c4460`). Bảng 8 phép kiểm đối chiếu với Agent nằm ở [DOI_CHIEU_LYNIS_LAB_A8.md](DOI_CHIEU_LYNIS_LAB_A8.md). Container đó khác tài sản `08b11382…` của lượt chấm A.8.8 phía trên nên không trộn hai bộ số liệu; nội dung lịch sử phía trên không phải phép đối chiếu Lynis.

Chưa xác nhận sai lệch trong lượt Edge vì chưa có tham chiếu đủ điều kiện. [Lượt V2 trước đó](a8-results/a88-react-lab-v2-2911.json) là ví dụ lỗi suy luận riêng: Qwen đọc kiểm kê container và biên nhận cập nhật ứng dụng nhưng suy ra vá OS chậm hơn 7 ngày. Nguồn thiếu mốc phát hành và áp dụng bản vá OS. Lượt Edge gốc giữ nguyên. **214/216 lượt khớp đáp án thiết kế** và **AI tham khảo 4/4** thuộc các bộ lịch sử riêng.

## Gửi người chấm

Rà lại ZIP: sáu tệp gồm ba nguồn, rubric, manifest và mẫu phiếu trống. Hai mã tiêu chí là `periodic_vulnerability_scan` và `os_patch_verification`. Hash từng tệp khớp manifest. ZIP chỉ chứa bộ nguồn giao chấm, chưa có kết luận Agent, trace hoặc bảng kết quả điều phối. Chưa tìm thấy phiếu điền của bộ này trong thư mục làm việc và Downloads. Các phiếu của bộ bốn ca thuộc đợt đối chiếu khác.

> Em gửi gói A.8.8 gồm ba nguồn cùng một tài sản, rubric cho hai tiêu chí và phiếu chấm. Nhờ thầy/anh/chị chấm từng tiêu chí trước khi xem kết quả Agent, ghi kết luận, tên tệp và trường viện dẫn, lý do, giờ bắt đầu và giờ nộp kèm múi giờ. Khi gửi lại, cho em xin mã gói, SHA-256 ZIP, phiên bản rubric và xác nhận đã xem kết quả lượt này hay chưa. Em cảm ơn ạ.

Khi nhận phiếu, giữ bản gốc và kiểm mã gói, hash, rubric, hai mã tiêu chí, viện dẫn hợp lệ, căn cứ, thời gian và điều kiện chấm trước khi ghép. Lượt này chỉ rà tệp và khả năng chạy công cụ, dùng lại minh chứng Edge đã đạt.

Rà workspace ngày 30/11/2026: SHA-256 của ZIP và các mục trong manifest khớp. Hai nguồn LIVE trong ZIP trùng byte với trace của lượt Edge gốc. Mẫu phiếu có đủ hai mã tiêu chí và chưa điền. Chưa tìm thấy phiếu điền cho gói này. Trạng thái giữ **0/2 tiêu chí có nhãn hợp lệ**. Tỷ lệ khớp chuyên gia để trống.

Rà lại ngày 01/12/2026: SHA-256 của ZIP và năm mục trong manifest khớp. Hai nguồn LIVE trùng byte với trace và hai dòng chấm còn trống. Trong các tệp giao chấm đã rà ở workspace và các tệp có tên liên quan tại Downloads, chưa có phiếu chuyên gia đủ điều kiện. Bảng điều phối bộ bốn ca riêng vẫn có **0/4** nhãn độc lập hợp lệ.

Khi có phiếu hợp lệ, ghi từng tiêu chí, kết luận hai bên, nguồn và lý do bất đồng. Mẫu số khớp chuyên gia là số tiêu chí có nhãn hợp lệ. Tỷ lệ báo thiếu đúng dùng số tiêu chí tham chiếu xác nhận thiếu làm mẫu số. Báo riêng số lần báo thiếu nhầm trên các tiêu chí được xác nhận có đủ căn cứ. Chỉ tính đúng/sai cấp control khi đủ nhãn của cả hai tiêu chí. Chỉ so thời gian khi hai bên dùng cùng phạm vi và mốc đo. Ghi tỷ lệ trống khi mẫu số bằng 0.

**Kiểm tra tiếp nhận sau mốc `626c5f8`, ngày 01/12.** ZIP vẫn khớp SHA-256 và hash từng tệp. Chưa thấy phiếu trả về của lượt `032917c6-262d-4d02-af28-88ed8adfa387` trong các tệp tiếp nhận đã rà.

| Chỉ số | Kết quả hiện tại |
| --- | --- |
| Tiêu chí có nhãn độc lập hợp lệ | **0/2** |
| Số kết luận Agent khớp / số tiêu chí có nhãn hợp lệ | — |
| Tỷ lệ khớp chuyên gia | — |
| Thời gian chấm và bất đồng theo tiêu chí | Chờ phiếu |

Người chấm gửi bản CSV đã điền và ghi kèm mã gói, SHA-256 ZIP, phiên bản rubric và xác nhận chưa xem kết quả Agent của đúng lượt này. Với mỗi tiêu chí, cần kết luận, tên tệp và trường viện dẫn, lý do áp dụng rubric. **Chưa đủ bằng chứng** là một kết luận hợp lệ nếu chỉ rõ nguồn còn thiếu và lý do. Nếu có số đo, gửi giờ bắt đầu, giờ nộp và múi giờ. Điều phối viên giữ nguyên phiếu gốc, đối chiếu hash nguồn với manifest và ghi rõ trường cần bổ sung trước khi đưa dòng vào mẫu số. Theo dõi bộ bốn ca trong [hồ sơ riêng](archive/KIEM_CHUNG_A816_VA_CHAM_MU_A88_2911.md).

## Đối chiếu AI tham khảo · Codex

Ngày 01/12/2026, **Codex (AI)** đã điền bản sao phiếu dựa trên ba nguồn và rubric `a88-collab-rubric-v1` của gói `A88-SAME-ASSET-EDGE-2911`. Codex đã biết kết quả Agent từ các lượt trước. Sau khi lưu phiếu, nhóm đối chiếu với báo cáo Edge gốc `032917c6-262d-4d02-af28-88ed8adfa387`. Phiếu CSV và mẫu gốc được lưu riêng. Bản điền cục bộ là `work/phieu-cham-codex-edge-a88-1201.csv`, SHA-256 `2001735dd0859294d30858ea2884b62fea8d005962554db8ba0d027eec7f4bb7`.

| Tiêu chí | Kết luận và căn cứ của Codex | Căn cứ Agent trong kết luận cấp control | Đối chiếu |
| --- | --- | --- | --- |
| Quét lỗ hổng định kỳ (`periodic_vulnerability_scan`) | **Chưa đủ bằng chứng**. Tệp `WEB-d755782d3355988b69fce1647d8b5abf.json` có `validated_history_runs=1`, `periodicity_confirmed=false` và `real_vulnerability_feed=false`. Rubric cần chính sách tần suất và báo cáo gốc các kỳ cùng đích, phạm vi, thời điểm và nguồn cảnh báo phù hợp. | Lý do của Agent ghi thiếu báo cáo quét định kỳ. Nguồn WEB thể hiện một lượt kiểm kê với cảnh báo mô phỏng. Hai bản LIVE bổ sung hiện trạng container. | Khớp nhận định thiếu lịch sử quét và bằng chứng phù hợp. |
| Vá hệ điều hành (`os_patch_verification`) | **Chưa đủ bằng chứng**. Trường `output` của `LIVE-A88-b9a1e48809249f38de5f.json` cho biết phiên bản gói đang cài. Trường `output` của `LIVE-A88-8603d879ae3fe24b2790.json` nhận diện Debian 12. Thiếu mã VM, gói vá cụ thể, kiểm kê trước–sau cùng VM và biên nhận áp dụng đã duyệt. Cần trạng thái khởi động lại nếu liên quan. | Lý do của Agent ghi thiếu bằng chứng vá OS trên VM. Hai nguồn LIVE chỉ thể hiện phiên bản gói và hệ điều hành của container ở thời điểm thu. | Khớp nhận định thiếu hồ sơ vá trên VM. |

**Codex đã chấm 2/2 tiêu chí. Hai trên hai tiêu chí so được về căn cứ thiếu bằng chứng** vì báo cáo Edge nêu riêng cả hai khoảng trống. Báo cáo lưu một kết luận **Chưa đủ bằng chứng** ở cấp control. Vì vậy, số cặp nhãn cấp tiêu chí so trực tiếp là **0**. Kết luận tổng hợp cho phạm vi ca khớp **1/1** khi áp dụng quy tắc tổng hợp của rubric. [Báo cáo Edge dùng đối chiếu](a8-results/a88-react-ui-acceptance-2911.json)

Chấm độc lập bởi người có chuyên môn vẫn **0/2 tiêu chí có nhãn hợp lệ**. Số khớp và tỷ lệ chuyên gia để trống. Bộ bốn ca A.8.8 trước đây được theo dõi riêng.

Nếu chuẩn bị lượt kỹ thuật mới, cần bản sao lab được phép, phiên bản công cụ và profile có phép kiểm khớp trực tiếp tiêu chí. Chốt ánh xạ trước khi chạy. Với hai tiêu chí hiện tại, muốn có tham chiếu đầy đủ cần lịch sử quét cùng đích và bộ hồ sơ vá trên VM. Cài công cụ chỉ để lấy thêm thông tin cấu hình hoặc phiên bản hiện hành vẫn để mẫu số so sánh hai tiêu chí ở 0.
