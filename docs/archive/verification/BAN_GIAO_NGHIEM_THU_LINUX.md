Hãy trực tiếp hoàn thiện các phần còn thiếu của dự án ISO27001-AI-Agent trên nhánh ToanTuan7 theo hai ảnh tổng hợp góp ý của giảng viên. Làm trên repo hiện tại, giữ thay đổi đang làm dở của nhóm và tái sử dụng React, FastAPI, PostgreSQL, phân quyền, kho bằng chứng và lịch sử hiện có.

Yêu cầu thực hiện đến khi có kết quả kiểm chứng: đọc repo, chạy lại hiện trạng, sửa mã, kiểm thử lại và bàn giao toàn bộ kết quả. Nếu một hạng mục cần thiết bị, nguồn doanh nghiệp, người chấm hoặc quyết định phê duyệt chưa có, hãy hoàn thành phần kỹ thuật và chuẩn bị hồ sơ để người phụ trách tiếp tục. Ghi đúng đầu vào còn thiếu và tiếp tục các phần độc lập.

## 1. Xác nhận mốc hiện tại và các điểm còn thiếu

Đọc commit mới nhất, hướng dẫn chạy, báo cáo nghiệm thu Linux gần nhất, tài liệu bốn màn hình, báo cáo 17 lượt đối chiếu và SoA dự thảo. Kiểm tra các mốc sau trên dữ liệu và mã nguồn hiện hành:

- Phạm vi 56 control thuộc đồ án và 56 mẫu khắc phục.
- Đợt chính còn 37/56 control thiếu nguồn ngoài preset. Trong 19 control có nguồn, 18 có nội dung dùng được và 1 cần thay nguồn.
- Các ca bật MFA và cập nhật ứng dụng mẫu đã chạy trong lab. Bàn giao laptop đã có nhân viên thực hiện và người khác xác minh.
- Ca Linux đã giữ đúng môi trường và ứng dụng từ lúc thu nguồn ban đầu đến phép đo lại, có biên nhận và PDF/Excel. Bước tạo phát hiện và duyệt giao A.8.8 trong lượt đã ghi nhận vẫn đi qua API. Nhân viên đã từng thao tác cập nhật tiến độ, gắn nguồn và gửi xác minh trên Edge.
- Excel và JSON đã tra được mã phát hiện. PDF chưa hiện mã đó ở mốc trong ảnh.
- Bốn màn hình đã có liên kết theo đợt, control và nguồn. Màn Thực nghiệm A.8 vẫn chưa dẫn trực tiếp đến mã phát hiện khắc phục Linux tương ứng. Hồ sơ thực nghiệm và khắc phục hiện là hai hồ sơ riêng.
- Đã thử cùng ứng dụng mẫu trên Windows và Linux Debian trong container. Thiết bị thầy nêu ở đoạn ghi âm 08:43–09:35 chưa xác định chắc tên.
- Đã có báo cáo 17 lượt thử và SoA dự thảo 56 dòng. Tại mốc trong ảnh, chưa có người chấm đủ điều kiện để tính kết quả đối chiếu độc lập, đợt chính chưa ghi quyết định áp dụng hoặc thẩm định hiện hành đủ để trình duyệt SoA.

Nếu dữ liệu mới hơn ảnh, ghi số liệu mới kèm commit, đợt, ngày kiểm tra và nguồn. Ưu tiên xử lý những chỗ còn thiếu theo repo hiện hành.

## 2. Chốt một lượt demo A.8.8 qua bốn màn hình, cùng một mã phát hiện

Đây là hạng mục ưu tiên cao nhất. Tái sử dụng ca Linux giữ đúng đích đã tạo trước đó hoặc tạo một đợt nghiệm thu cô lập có cùng điều kiện. Dùng trình duyệt với React kết nối FastAPI và PostgreSQL thật. Dùng Edge nếu môi trường có Edge và ghi đúng trình duyệt thực tế.

1. Xác định đúng tên, đường dẫn và luồng chuyển tiếp của bốn màn hình hiện có, trong đó có màn Thực nghiệm A.8. Hiển thị mã phát hiện và một đường dẫn trực tiếp tới hồ sơ khắc phục ở nơi người xem cần truy vết. Khi cần, cung cấp đường quay lại lượt thực nghiệm hoặc nguồn liên quan.
2. Lưu liên kết rõ ràng giữa lượt Thực nghiệm A.8, kết quả hoặc nguồn quan sát và phát hiện khắc phục A.8.8 tương ứng. Kiểm tra cùng đợt, control, mục tiêu và quyền truy cập trước khi tạo liên kết. Cùng đợt và control vẫn có thể có nhiều phát hiện, nên cần đối chiếu theo mã phát hiện hoặc quan hệ đã lưu.
3. Chạy một lượt bằng thao tác thật trên giao diện. Có thể chuẩn bị trước tài khoản, đợt và dữ liệu lab. Các thao tác cần trình diễn gồm thu và xem nguồn ban đầu, tạo phát hiện A.8.8, lập hoặc mở đề xuất, duyệt giao, người thực hiện mở việc, xử lý và cập nhật tiến độ, thu kết quả sau, gắn bằng chứng, gửi xác minh, chuyên viên thẩm định và xuất báo cáo.
4. Đặc biệt chuyển hai bước từng chỉ được kiểm qua API sang nghiệm thu bằng thao tác trình duyệt: **tạo phát hiện A.8.8 và duyệt giao**. Dùng tài khoản chuyên viên và nhân viên riêng. Khi cần xác minh độc lập, dùng tài khoản đúng quyền và khác người thực hiện.
5. Từ màn đầu đến báo cáo cuối, ghi lại cùng mã phát hiện, đợt, tiêu chí, mã môi trường đích, ứng dụng và ID nguồn trước–sau. Kiểm tra điều hướng, tải lại trang và mở liên kết trực tiếp. Thử một phát hiện khác cùng control để xác nhận giao diện mở đúng hồ sơ.
6. Nếu giao diện thiếu nút, mất ngữ cảnh khi chuyển trang hoặc yêu cầu người dùng nhập lại thông tin đã có, sửa điểm đó bằng luồng và API hiện hành. Ghi riêng bước chạy trên UI thật, qua API, dùng mock hoặc chưa chạy. Chỉ đánh dấu demo xuyên suốt đạt khi các bước người dùng chính đã đi qua giao diện.

## 3. Bổ sung mã phát hiện vào PDF và làm rõ kết quả trước–sau

- Sửa trình xuất PDF để hiện mã phát hiện dễ đọc ở phần chi tiết của từng phát hiện. Nếu báo cáo chứa nhiều phát hiện, mỗi mục phải hiện đúng mã của mình.
- Xuất lại PDF, Excel và JSON cho cùng ca A.8.8. Mở file và đối chiếu mã phát hiện, mã đợt, control, tiêu chí, mục tiêu Linux, ứng dụng, phiên bản trước–sau, ID bằng chứng, biên nhận, người thực hiện, người xác minh và kết luận.
- Kiểm tra người xem có thể dùng riêng PDF để tra lại phát hiện trên giao diện. Kiểm tra tiếng Việt và trường hợp mã dài bị xuống dòng hoặc cắt mất.
- Giữ kết luận theo đúng phạm vi quan sát. Nếu bằng chứng chỉ xác minh phiên bản ứng dụng mẫu đã thay đổi, ghi đúng nội dung đó và các phần còn thiếu. Trạng thái “cải thiện một phần” chỉ được cập nhật khi có căn cứ mới và thẩm định phù hợp.

## 4. Phân biệt thao tác của công cụ và thao tác của con người

- Đối chiếu 56 mẫu khắc phục với catalog. Mỗi mẫu cần có tiêu chí liên quan, đích áp dụng, bước thực hiện, vai trò phụ trách, bằng chứng cần nộp và cách đo hoặc kiểm tra lại.
- Trên từng đầu việc, hiển thị rõ bước nào công cụ chạy trong lab, bước nào nhân viên thực hiện, bước nào chuyên viên duyệt hoặc thẩm định. Với bước dùng công cụ, hiện đích, người duyệt, kết quả thực thi và biên nhận. Với bước thủ công, dẫn đến đúng chỗ thao tác và nộp nguồn.
- Ghi riêng các thao tác đã có công cụ thực hiện và các mẫu hỗ trợ giao việc, thu bằng chứng, xác minh. Giữ đúng phạm vi góp ý: 56 mẫu khắc phục phục vụ quy trình xử lý theo control. Hai ảnh không đặt yêu cầu triển khai 56 công cụ tự sửa.
- Kiểm tra việc hoàn thành công việc, công cụ báo thành công hoặc nhân viên tải tệp chỉ cập nhật tiến độ tương ứng. Kết luận tiêu chí dựa vào bằng chứng và bước thẩm định có thẩm quyền.

## 5. Xác minh thiết bị thầy nêu và bổ sung ca bản vá hệ điều hành

1. Tìm bản ghi âm hoặc bản chép trong tài liệu được cung cấp, tập trung vào đoạn 08:43–09:35. Ghi tên thiết bị nghe rõ, mốc thời gian và phần còn mơ hồ. Nếu thiếu bản ghi hoặc chưa xác định chắc, ghi câu hỏi cụ thể cần nhóm hoặc giảng viên xác nhận trước khi chọn thiết bị đích.
2. Lập bảng từng thiết bị hoặc môi trường đã xác định, gồm loại thiết bị, hệ điều hành, định danh tài sản, cách kiểm kê, nguồn đo phiên bản, loại cập nhật được hỗ trợ, quyền thực thi cần có và ca kiểm thử tương ứng. Phân biệt máy vật lý, máy ảo và container.
3. Chạy hồi quy ca cập nhật ứng dụng mẫu trên Windows và Debian. Mỗi ca giữ đúng môi trường, ứng dụng, phép đo và biên nhận trước–sau. Ghi rõ Debian chạy trong container khi đó là môi trường thực tế.
4. Với bản vá hệ điều hành, tìm môi trường thử nghiệm phù hợp, có quyền rõ ràng và đã được cấu hình cho đợt thử. Nếu có đủ điều kiện, triển khai hoặc tích hợp phép kiểm kê và đo trước–sau cho một ca bản vá cụ thể. Dùng công cụ cập nhật được hỗ trợ và phê duyệt trên môi trường thử. Ghi đúng định danh đích, bản vá hoặc gói đã áp dụng, phiên bản/build trước–sau, trạng thái khởi động lại nếu liên quan, biên nhận và kết quả thẩm định.
5. Nếu chưa có môi trường hoặc quyền thực thi, hoàn thiện phần nhập nguồn, giao việc, ghi nhận kết quả và thẩm định. Chuẩn bị dữ liệu, điều kiện và kịch bản để chạy ngay khi có môi trường. Ghi kết quả cập nhật ứng dụng mẫu và kết quả bản vá hệ điều hành thành hai ca riêng.
6. Thao tác thay đổi hệ thống chỉ dùng môi trường thử đã được cấp quyền. Với thiết bị doanh nghiệp, chuẩn bị đầu việc và hướng dẫn để người có thẩm quyền thực hiện, nộp bằng chứng rồi chuyển chuyên viên xác minh.

## 6. Hoàn thiện nguồn và quyết định áp dụng cho phạm vi 56 control

- Lập ma trận 56 dòng từ dữ liệu đợt chính, gồm mã control, tiêu chí, phạm vi, trạng thái áp dụng, nguồn hiện tại, loại nguồn, khả năng sử dụng, khoảng trống và người hoặc bộ phận cần cung cấp.
- Đối chiếu danh sách 37 control thiếu nguồn ngoài preset và khoanh đúng 1 control cần thay nguồn ở mốc trong ảnh. Rà các tài liệu hợp lệ nhóm đã cung cấp, gắn vào đúng control khi đủ căn cứ và kiểm tra lại nội dung sau nhập.
- Với từng nguồn còn thiếu, ghi cụ thể cần tài liệu, bản trích xuất hay phép đo gì, cần từ hệ thống hoặc bộ phận nào, thuộc thời điểm nào và tiêu chí nào dùng để nhận nguồn.
- Phân biệt nguồn doanh nghiệp, nguồn lab và preset. Chỉ tính nguồn phù hợp với phạm vi và mục đích của đợt. Trường hợp cần quyết định áp dụng, lưu lý do, căn cứ, người có thẩm quyền và trạng thái chờ nếu chưa có quyết định.
- Xuất số liệu trước–sau của đợt bổ sung nguồn để nhóm biết chính xác control nào đã có căn cứ và control nào còn chờ.

## 7. Hoàn thiện đối chiếu Agent với người đánh giá và trình duyệt SoA

- Đọc và kiểm tra lại báo cáo 17 lượt thử. Ghi số lượt đủ điều kiện, đã chấm độc lập, đang chờ chấm, thiếu nguồn, lỗi và bất đồng. Nêu mẫu số, nguồn nhãn và rubric. Chỉ tính kết quả đối chiếu độc lập từ các lượt có nhãn hợp lệ của người đủ điều kiện.
- Dùng cùng phạm vi, rubric và bộ nguồn đã chốt cho Agent và người đánh giá. Giữ lịch sử từng bên. Nếu có người chấm thật, đưa hồ sơ qua đúng luồng chấm độc lập và xuất kết quả từ dữ liệu ghi nhận. Nếu chưa có, tạo bộ hồ sơ sẵn để giao chấm, cùng hướng dẫn, danh sách ca và số lượng đang chờ.
- Xuất SoA dự thảo đủ 56 dòng theo dữ liệu hiện tại. Mỗi dòng có trạng thái quyết định áp dụng, lý do, tình trạng triển khai, nguồn và trạng thái thẩm định. Kiểm tra màn hình chỉ rõ điều kiện còn thiếu để trình duyệt.
- Kiểm tra cổng trình duyệt và phê duyệt trên đợt cô lập. Trên đợt chính, chỉ ghi quyết định, thẩm định hoặc phê duyệt thật khi có đủ đầu vào và người có thẩm quyền. Bàn giao danh sách chính xác các dòng đang chờ và ai cần xử lý.

## 8. Hồi quy và bàn giao

- Chạy lại MFA, cập nhật ứng dụng Windows/Linux và bàn giao laptop. Với MFA xác minh riêng đăng ký và bắt buộc sử dụng. Với bàn giao kiểm tra đúng nhân viên, mã thiết bị và biên nhận.
- Kiểm thử quyền xem, sửa, duyệt và tải báo cáo. Kiểm tra chặn tự xác minh, chặn gắn nguồn sai mục tiêu, xử lý nguồn thay đổi sau xác minh và khả năng truy lại hồ sơ sau tải lại trang hoặc khởi động lại API.
- Chạy test backend, frontend, lint, build và các ca trình duyệt phù hợp. Sửa lỗi phát hiện được rồi chạy lại các phần liên quan.

Bàn giao:
1. Bảng đối chiếu từng ý trong hai ảnh, ghi trạng thái đạt, một phần, chưa đạt hoặc chờ đầu vào, kèm căn cứ.
2. Một mã phát hiện A.8.8 truy được qua cả bốn màn hình, cùng đường dẫn/thứ tự thao tác, bằng chứng trước–sau, PDF có mã phát hiện, Excel và JSON đối chiếu.
3. Kịch bản demo 7–10 phút ghi rõ màn hình, tài khoản theo vai trò, thao tác và kết quả cần nhìn thấy. Chỉ rõ bằng chứng chứng minh tạo phát hiện và duyệt giao đã chạy qua trình duyệt.
4. Bảng thiết bị và hệ điều hành, kết quả hồi quy, kết quả ca bản vá nếu có và các mục cần xác nhận từ đoạn 08:43–09:35.
5. Ma trận nguồn 56 control, danh sách nguồn còn cần, báo cáo đối chiếu Agent–người đánh giá và SoA dự thảo hoặc kết quả trình duyệt nếu đủ điều kiện.
6. Danh sách file thay đổi, migration nếu có, môi trường, test, kết quả, lệnh chạy lại và các phần còn chờ người phụ trách.

Thứ tự làm: hoàn thiện liên kết bốn màn hình và mã phát hiện trên PDF, chạy một lượt Linux trên giao diện từ đầu đến cuối, rồi chạy hồi quy và hoàn thiện các hạng mục về thiết bị, nguồn, đối chiếu và SoA. Ưu tiên chứng minh rõ cùng một phát hiện trả lời được ba câu hỏi của thầy: phát hiện gì, ai hoặc công cụ đã làm gì và bằng chứng nào cho thấy kết quả sau khắc phục.# Bàn giao nghiệm thu khắc phục Linux và hồ sơ 56 control

| Góp ý | Kết quả |
|---|---|
| Cùng đối tượng trước và sau | Nguồn đầu được thu theo môi trường đã chọn. Phát hiện lưu mã đợt, môi trường, ứng dụng, phiên bản và mã nguồn đầu. Đầu việc lấy đích từ phát hiện. Backend chặn yêu cầu khác đích, rồi kiểm lại ngay trong công cụ trước khi đổi gói. |
| Đúng bằng chứng và quyền | Chỉ nhận nguồn lab do server tạo cho bước ràng buộc. Nguồn sau gắn với đúng đầu việc và đích. Dùng quyền và khóa phiên bản hiện có. Hồ sơ cũ vẫn đọc được. Muốn chạy lại ca cũ thiếu định danh phải thu nguồn đầu và tạo phát hiện mới. |
| Việc nhân viên và chuyên viên | Nhân viên thao tác trên thẻ đầu việc, gắn nguồn đúng đích và gửi. Chuyên viên xác minh riêng. Ca A.8.8 ghi cải thiện một phần vì biên nhận ứng dụng mẫu chưa chứng minh tiêu chí bản vá hệ điều hành. |
| Báo cáo và hồ sơ phạm vi | PDF/Excel giữ biên nhận trước–sau và lịch sử. Đã xuất ma trận 56 control, SoA dự thảo và báo cáo đối chiếu theo đợt. |
| Chấm độc lập và phê duyệt | Báo cáo có 17 lượt thử được lưu. Chưa có người chấm đủ điều kiện đối chiếu độc lập trong báo cáo đã xuất. SoA còn chờ rubric, quyết định áp dụng và thẩm định của người phụ trách. |
| Nhiều thiết bị và hệ điều hành | Đã kiểm Windows tại backend và Debian 12 trong container cô lập. Container là đích thử ứng dụng tổng hợp. Tên thiết bị ở khoảng 08:43–09:35 của bản ghi chưa đủ rõ để chọn lab khác. |

## Kịch bản trình bày 7–10 phút

1. **Doanh nghiệp** (`#view=company`): chọn đợt demo riêng và giải thích đối tượng thử. Tài khoản tư vấn quản lý phạm vi. Ca tự động dùng cấu hình tổng hợp, không dùng danh mục doanh nghiệp thật.
2. **Tổng quan 56 control** (`#view=scope56&control=A.8.8`): trong Tư vấn & khắc phục chọn Linux Debian ở phần thu nguồn, thu phiên bản 1.0.0, tạo phát hiện A.8.8 chọn nguồn đầu đó. Lập kế hoạch, duyệt và giao cho nhân viên. Kiểm mã nguồn và đích đã khóa trên thẻ. Tư vấn chạy công cụ và lưu nguồn sau. Phiên bản quan sát 1.1.0, hash khớp.
3. **Hồ sơ ISO** (`#view=dossier&control=A.8.8`): xem nguồn trong đúng đợt và control. Nhân viên quay lại đầu việc, hoàn thành các bước, gắn biên nhận sau và gửi xác minh. Tư vấn đọc nguồn và kết luận mức cải thiện của đầu việc, giữ phần OS chưa có nguồn.
4. **Thực nghiệm A.8** (`#view=a8&control=A.8.8`): minh họa khác biệt giữa một lượt probe kỹ thuật và hồ sơ khắc phục. Chỉ mở lượt A.8 đã lưu khi có liên kết nguồn phù hợp. Ca cập nhật ứng dụng có mã phát hiện dùng chung ở bốn màn hình. Lượt thử A.8 chỉ liên kết khi có nguồn phù hợp.
5. Quay về **Tư vấn & khắc phục**, tải PDF/Excel, chỉ mã phát hiện, mã môi trường, nguồn đầu, phiên bản trước/sau, người duyệt/chạy/xác minh và kết quả còn thiếu.

Lượt hồi quy dùng tài khoản thử do runner tạo. Bản mới đã tạo phát hiện chính, duyệt giao và chuyển bốn màn hình qua Edge. Phép thử quyền và bước tạo phát hiện đối chứng được thực hiện qua API.

## Chạy lại và tệp liên quan

```powershell
npm --prefix frontend-react run build
$env:ISO_TEST_LINUX_LAB='1'
.venv\Scripts\python.exe run_isolated_acceptance.py --execute --remediation --remediation-only --output work/linux-nghiem-thu-moi.json
```

Linux cần Docker và image cục bộ iso-a8-live-lab:v2. Dùng giá trị 0 cho biến kiểm thử Linux để chọn backend Windows. Biên nhận dùng dữ liệu thử, runner giữ kết quả và dọn database riêng.

Thay đổi ở backend/remediation_api.py, backend/compliance_report.py và evidence_collectors/control_packages.py để ràng buộc, lưu và đọc định danh nguồn lab. lab_a8/software_update_demo.py kiểm đích trong ca chạy. frontend-react/src/RemediationWorkspace.jsx chọn môi trường khi thu nguồn và giữ đích đã chọn ở phát hiện. frontend-react/tests/live-remediation-mfa.spec.js kiểm hồi quy. Dùng cột xuất xứ nguồn và JSONB sẵn có nên không cần migration mới.

Mốc đợt chính đã xuất: 19/56 có nguồn ngoài preset, 18 có nội dung dùng được, 0 quyết định áp dụng và 0 thẩm định hiện hành. Cần nguồn cho 37 control thiếu, chỉnh nguồn không dùng được, xác nhận rubric, tập kiểm định và người chấm độc lập. SoA đang ở dạng dự thảo. Phê duyệt cần người có thẩm quyền.


## Minh chứng đã kiểm

- [Linux qua Edge](../../../work/linux-nghiem-thu-2026-11-28.json), [Windows hồi quy](../../../work/windows-bound-2026-11-28.json), [bàn giao laptop](../../../work/ban-giao-hoi-quy-2026-11-28.json). MFA cũng chạy trong bộ Linux và Windows. Linux và bàn giao có kiểm sau restart. Database thử đã dọn.
- Phát hiện Linux `77c63f0d-8cd8-4bf7-8506-346484795a89` truy vết trong biên nhận và Excel sau khi database thử được dọn. [Mã phát hiện](../../../work/ban-giao-nghiem-thu-2026-11-28/ma-phat-hien-linux.json). PDF đã đối chiếu môi trường, ứng dụng, phiên bản và kết quả một phần. Dùng Excel hoặc JSON để tra UUID phát hiện.
- [PDF trước–sau](../../../work/ban-giao-nghiem-thu-2026-11-28/khoi-phuc-linux.pdf), [Excel trước–sau](../../../work/ban-giao-nghiem-thu-2026-11-28/khoi-phuc-linux.xlsx).
- [Ma trận nguồn 56](../../../work/ban-giao-nghiem-thu-2026-11-28/ma-tran-nguon-56.xlsx), [SoA dự thảo](../../../work/ban-giao-nghiem-thu-2026-11-28/soa-du-thao.json), [Đối chiếu người đánh giá theo từng lượt](../../../work/ban-giao-nghiem-thu-2026-11-28/doi-chieu-giang-vien.json).
- 38 test Python liên quan đạt, frontend lint/build đạt. Hai lần kiểm thử Edge ban đầu vấp vì phép kiểm checkbox chưa chờ API và phép đợi phản hồi bắt nhầm yêu cầu gắn nguồn. Đã chỉnh phép kiểm, chạy lại đạt. Windows chạy ca ràng buộc nguồn và công cụ trước khi bổ sung kiểm thao tác nhân viên ở bản Linux cuối.

## Bổ sung nghiệm thu ngày 28/11/2026

- Edge đã tạo phát hiện A.8.8 từ nguồn đo Linux, lập kế hoạch, duyệt và giao trên giao diện. Cùng mã `8f9cbd48-caf6-47dc-92a0-cf3cf866f57e` xuất hiện ở Doanh nghiệp, Thực nghiệm A.8, Hồ sơ ISO và Tổng quan 56 control, kể cả sau tải lại. Màn Thực nghiệm A.8 hiển thị ngữ cảnh phát hiện. Lượt đo kỹ thuật A.8 vẫn có nguồn và kết quả riêng.
- Trên Edge, chuyên viên chạy công cụ lab, lưu biên nhận, nhân viên gắn nguồn sau và gửi xác minh, chuyên viên ghi cải thiện một phần. Ứng dụng mẫu `iso-demo-inventory` chuyển từ 1.0.0 lên 1.1.0 trên Linux. Phạm vi vá hệ điều hành còn thiếu bằng chứng. Các phép thử quyền và thao tác trước duyệt trong kịch bản dùng API.
- Edge kết nối FastAPI và PostgreSQL thật trên database thử riêng. Runner kiểm tra dữ liệu sau khi khởi động lại API, dọn database thử và xác nhận số dòng các bảng được theo dõi của database chính giữ nguyên. Hồ sơ thử dùng chung với ca MFA và phần khai phạm vi mẫu đang mô tả MFA; khi demo riêng Linux, khai phạm vi ứng dụng và đích Linux ngay ở bước đầu.
- [Biên nhận lượt đạt](../../../work/linux-bon-man-lai-2026-11-28.json), [lượt đầu lỗi định vị ô nhập](../../../work/linux-bon-man-2026-11-28.json), [PDF mới](../../../work/ban-giao-nghiem-thu-2026-11-28/linux-bon-man.pdf), [Excel mới](../../../work/ban-giao-nghiem-thu-2026-11-28/linux-bon-man.xlsx). Đã đọc lại hai file và kiểm UUID trong PDF và Excel, phiên bản trước/sau và nhãn tiếng Việt trong PDF.
- Không cần migration. Luồng điều hướng dùng mã phát hiện trong URL và đọc hồ sơ qua API có phân quyền hiện hành. Mốc này bổ sung cho ca đã ghi ở trên.

Chạy lại bằng lệnh ở trên với tên tệp kết quả mới. Phần còn chờ gồm hồ sơ ngoài preset cho 37 control, thay một nguồn chưa dùng được, đối chiếu độc lập, thẩm định và duyệt SoA. Cần xác nhận tên thiết bị trong ghi âm trước khi chọn môi trường thử tương ứng.

## Đối chiếu hai yêu cầu nghiệm thu

| Hạng mục | Trạng thái | Căn cứ |
| --- | --- | --- |
| Nhận diện đúng môi trường từ nguồn đầu đến đo lại | Đạt trong lab Linux và ca Windows hồi quy | Ràng buộc đợt, môi trường, ứng dụng và mã nguồn đầu trong phát hiện; phiên bản 1.0.0 → 1.1.0 trong biên nhận. |
| Tạo phát hiện và duyệt giao qua React | Đạt | Lượt Edge trên PostgreSQL riêng chờ phản hồi tạo và duyệt ngay sau thao tác bấm; người thực hiện dùng phiên đăng nhập riêng. |
| Bốn màn hình, tải lại và mở liên kết trực tiếp | Đạt | Ca Edge dùng hai UUID cùng A.8.8, kiểm tra chỉ đúng hồ sơ xuất hiện sau tra mã và mở URL. Tra mã phát hiện MFA từ A.8.8 chuyển đồng thời về đúng A.8.5. |
| Quan hệ với lượt đo Thực nghiệm A.8 | Một phần | Đã có ngữ cảnh phát hiện và đường về hồ sơ. Probe A.8.8 của lượt kỹ thuật đọc inventory và cấu hình quét; nguồn Linux này ghi phiên bản ứng dụng mẫu. Chưa có lượt kỹ thuật thu đúng quan sát của ứng dụng để liên kết theo mã nguồn. |
| Báo cáo trước–sau | Đạt cho ca ứng dụng | PDF, Excel và JSON cùng chứa hai UUID riêng. Hồ sơ có hành động ghi biên nhận, nguồn sau và thẩm định một phần. |
| Phân vai và hành động theo phạm vi | Đạt trong ca đại diện | Tư vấn duyệt và khởi chạy công cụ lab; nhân viên đánh dấu tiến độ, gắn nguồn, gửi xác minh; tư vấn xác minh. Phép thử tự xác minh, chạy trước duyệt và gửi nguồn sai chạy qua API. |
| Hồi quy | Đạt theo phạm vi ca đã lưu | Linux/MFA và Windows chạy lại; xem biên nhận hồi quy dưới đây. |
| Bản vá hệ điều hành và thiết bị trong ghi âm | Chờ đầu vào | Cần chốt tên/model thiết bị, hệ điều hành và máy thử được chỉ định. Xem bảng bên dưới. |
| Nguồn, chấm độc lập và SoA | Một phần | Ma trận và báo cáo đã xuất; các quyết định nghiệp vụ cần nguồn và người xác nhận. |

### Báo cáo cùng lượt Edge

- Phát hiện có đầu việc: `dc8ed051-9ca9-4740-a7a2-14320ee897ad`. Nguồn đầu `WEB-397d6a4877958baf07457d1d025baeb8`, nguồn sau `WEB-ffbc71a51eeca319d68b60dec4e2046f`. Đích `linux_lab`, ứng dụng `iso-demo-inventory`.
- Phát hiện đối chứng cùng control `3980b9ea-464b-4154-83f0-477e640c49c8` được tạo qua API để thử điều hướng. Trong giao diện, vào Tổng quan 56 control → Tư vấn & khắc phục → dán mã từ PDF vào ô **Mã phát hiện từ báo cáo** → **Mở theo mã phát hiện**. Các mã trong gói này thuộc cơ sở dữ liệu kiểm thử đã dọn, nên cần tạo ca mới để thao tác với dữ liệu đang chạy.
- [PDF](../../../work/ban-giao-nghiem-thu-2026-11-28/linux-doi-chieu-final.pdf), [Excel](../../../work/ban-giao-nghiem-thu-2026-11-28/linux-doi-chieu-final.xlsx), [JSON](../../../work/ban-giao-nghiem-thu-2026-11-28/linux-doi-chieu-final.json), [biên nhận kiểm thử](../../../work/linux-doi-chieu-final-2026-11-28.json).

### Thiết bị, cách đo và ca chờ

| Đích | Loại | Đo và hành động đã kiểm | Điều kiện để mở rộng |
| --- | --- | --- | --- |
| Windows, đích local của backend | Máy chạy ca thử Windows | Đọc thông tin nền tảng và phiên bản ứng dụng mẫu, cập nhật trong thư mục thử, kiểm lại phiên bản và hash | Muốn kiểm bản vá cần máy ảo thử riêng, tài sản định danh rõ và người phê duyệt |
| Debian 12, `linux_lab` | Container cô lập | Đọc từ container, chạy lại ứng dụng mẫu sau cập nhật và kiểm hash | Bản vá hệ điều hành cần máy thử có vòng đời reboot và khả năng phục hồi phù hợp |
| Laptop bàn giao | Tài sản mô phỏng | Nhân viên và người tiếp nhận đối chiếu mã tài sản, người xác minh thẩm định biên nhận | Muốn áp dụng thật cần danh mục tài sản và biên bản có người chịu trách nhiệm xác nhận |
| Thiết bị đoạn 08:43–09:35 | Chưa xác định | Bản chép có các chuỗi nghe thành SEBA, Doutor và Sougwick, chưa đủ để định danh | Nhờ nhóm xác nhận tên/model và hệ điều hành từng thiết bị trước khi gán đích |

**Ca vá hệ điều hành chờ máy thử.** Tạo phát hiện riêng cho tiêu chí Patch OS ở A.8.8, ghi mã máy và build ban đầu vào nguồn trước. Chuyên viên duyệt đầu việc với mã bản vá, cửa sổ thực hiện và điều kiện hồi phục; người được giao thực hiện trên máy thử được cấp quyền. Đính kèm nguồn bản vá đã áp dụng và phép đo riêng sau thao tác gồm mã máy, build/gói, thời điểm và trạng thái khởi động lại nếu áp dụng. Chuyên viên đối chiếu hai lần đo trước khi ghi kết quả. Có thể dùng ngay đường nộp nguồn, giao việc và thẩm định hiện có. Trạng thái ca này vẫn chờ thực thi.

### Việc cần người phụ trách xử lý

- Đợt chính có 19/56 control có nguồn ngoài preset, 18 có nội dung dùng được ở ngưỡng kỹ thuật, 37 thiếu nguồn. A.6.2 có tệp DOCX chỉ trích xuất 1 ký tự chữ/số. Nhân sự/pháp chế cần nộp bản đọc được, trích phần điều khoản ATTT liên quan và nêu phạm vi áp dụng. Các dòng khác có yêu cầu nguồn và vai trò phụ trách trong [gói yêu cầu 56 control](../../../work/ban-giao-nghiem-thu-2026-11-28/nguon-56/handoff.json).
- Trong 17 lượt đã xuất, 14 dùng LLM, 3 dùng luật, 14 có đủ metadata, 8 có nguồn cho cả 18 control, 6 có nguồn cho 5 control và 3 có độ bao phủ ghi nhận bằng 0. Có 6 lỗi cuối trên 5 lượt. Cả 17 đang chờ đối chiếu độc lập, nên độ đúng độc lập chưa có mẫu số. Với lượt chấm mới, thống nhất người chấm và phạm vi, chốt report hash và rubric của cùng bộ nguồn, giao qua tài khoản chấm mù và lưu nhãn riêng của từng người. [Báo cáo đối chiếu](../../../work/ban-giao-nghiem-thu-2026-11-28/doi-chieu-giang-vien.json).
- SoA mốc xuất có 56 dòng, 0 quyết định áp dụng và 0 thẩm định hiện hành. Người phụ trách ghi quyết định, lý do, nguồn, rồi thẩm định trước khi trình duyệt theo [điều kiện SoA](../development/DIEU_KIEN_DUYET_SOA_56.md).

### Kiểm thử đợt bổ sung

- 488 test Python đã theo dõi trong Git đạt. Chạy pytest không giới hạn đường dẫn còn vướng 10 tệp chưa được Git theo dõi, thuộc cây kỹ thuật riêng, thiếu dependency/import trong venv hiện tại.
- 15 test JavaScript đã theo dõi trong Git và một phép đối chiếu mới cho 56 mẫu khắc phục đạt. Phép kiểm đối chiếu mã với catalog và kiểm trường bộ phận, bước làm, nguồn, cách kiểm lại và điều kiện nghiệm thu. Lint và build frontend đạt; build cảnh báo kích thước chunk.
- Edge với FastAPI/PostgreSQL thật đạt, giữ dữ liệu sau restart API, runner dọn database thử. Không có migration mới. Chạy lại lệnh ở trên và dùng tên file JSON mới.

Hồi quy bổ sung ngày 28/11/2026 đạt cho [Windows và MFA](../../../work/windows-doi-chieu-2026-11-28.json) và [bàn giao laptop](../../../work/ban-giao-doi-chieu-final-2026-11-28.json), có kiểm giữ dữ liệu sau restart. Lượt bàn giao chạy kèm phép kiểm gián đoạn lô đánh giá trả HTTP 409 ở phần lô; trình duyệt và kiểm giữ hồ sơ bàn giao đã đạt. Lượt chuyên biệt bàn giao chạy lại đạt với lệnh:

```powershell
.venv\Scripts\python.exe run_isolated_acceptance.py --execute --remediation --governance --clients --employee-workflows --handover-only --output work/ban-giao-moi.json
```
