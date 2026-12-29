# Rà soát hồ sơ khắc phục cũ và xác minh đúng phạm vi

**Trạng thái hiện hành 13/12, 17:46:** [đã nghiệm thu kế nhiệm zlib1g CLOSED](../../ZLIB1G_CLOSED_1213.md), chỉ hành động một gói. Kiểm readonly khớp API/DB/Edge, hai nguồn/sáu tham chiếu và tệp xuất; không gửi lại verify/close. Những trạng thái trước đó ở tài liệu này là lịch sử. AC06/AC13/AC03/AC11 và A.8.8 REWORK không tự đổi.

## Bổ sung 13/12: giải thích nút bị khóa

Đã kiểm DOM và state React của một kế nhiệm hiện hành: `busy=false`,
`blocked=false`, không có `successor_id`, `rubric_changed=false`,
`context_changed=false`, baseline/review token khớp. Khi chọn người thực hiện,
nhập ngày hợp lệ và ghi chú từ 10 ký tự sau trim, nút duyệt được bật. Không tái
hiện lỗi kế nhiệm tự hết hiệu lực. Không suy đoán trạng thái nhập liệu trong tab
cũ chưa truy cập được, và không tạo lại kế nhiệm hoặc sửa hash để mở khóa.

Thiếu sót giao diện đã xử lý: các nút bị vô hiệu hóa trong phần khắc phục, kế
nhiệm/phạm vi và tài liệu tham chiếu có lý do tiếng Việt cạnh nút, tooltip và
`aria-describedby`. Nêu rõ thiếu người/ngày/ghi chú, đang xử lý, hồ sơ đã có kế
nhiệm, rubric/context/snapshot cũ, thiếu nguồn/công việc/phép đo hoặc cản trở xác
minh từ server. Hai ô chọn người thực hiện/phối hợp có tên truy cập riêng để
không lẫn với tên thành viên trong các danh sách khác. Không đổi quyền hay điều
kiện bảo vệ backend; kiểm đủ 128 tổ hợp guard duyệt cho cùng kết quả trước/sau.

Hồi quy Edge trên DB cô lập: kế nhiệm mới không stale; nút khóa có mô tả khi
thiếu hạn/ghi chú, bật khi đủ trường; tiếp tục kiểm nộp lại nguồn, người thực hiện
không tự xác minh, bản gốc sai hash và snapshot đổi chặn đóng. Giữ log hai lần
test setup chưa đồng bộ trang/locator trùng tên; đã sửa kiểm thử và chạy lại đạt.
Không bấm duyệt hồ sơ thật trong phép kiểm nút.

Kiểm mới: Python **1.915 đạt / 8 PostgreSQL skip mặc định**; DB thử riêng
**8/8**, JavaScript **40/40**, lint/build/Ruff/mypy đạt; Edge **1/1**.
Các kết quả này không thay checklist, nhãn chuyên gia hay kết luận control.

Tái lập từ gốc: `npm --prefix frontend-react run test:unit`,
`npm --prefix frontend-react run build`, rồi
`python scripts/check_disposable.py remediation-revisions --output work/kiem-nut-duyet-moi`.
Trên Windows muốn quan sát Edge, đặt `ISO_PLAYWRIGHT_CHANNEL=msedge` và thêm
`--headed`. Dùng thư mục output mới; DB thử được dọn, không sửa DB dự án.
Các ghi nhận hồ sơ ở phần dưới là snapshot của lượt nghiệm thu trước, không phải
trạng thái vận hành trực tiếp; luôn đọc lại API trước khi thao tác.

Ngày nghiệm thu: 13/12/2026. Nền `2af3393`, thực hiện trên `main`.
Đây là nghiệm thu phần mềm trên dữ liệu thử cô lập; không phải quyết định của
người xác minh đối với hồ sơ vận hành. Checklist giữ 11/15 PASS.

## Nguyên nhân đã kiểm chứng

Hồ sơ zlib1g gốc vẫn `AWAITING_VERIFICATION`, phiên bản bản ghi 14.
Rubric lúc lập hồ sơ có hash `dbf106d4cc9cf939e8bd3aba2cc7bf61c605b4c0e0068d6f113a14c942087c9c`;
rubric danh mục tại nền kiểm tra là
`4761bc57fa241278f975ede08593eb29ce9ba7cfbaca27020d57a7354340f619`.
Hai tiêu chí A.8.8 vẫn là báo cáo quét định kỳ và hồ sơ cập nhật bản vá OS.
Không có căn cứ nói chính hai câu tiêu chí này đã đổi.

`scope_rubric_hash` cũ gộp cả danh mục/rubric; commit `2763376` bổ sung toàn bộ
`record_rules` vào hash. Vì review token còn chứa hash toàn danh mục, thay quy tắc
một control có thể làm cũ review của control khác. API khắc phục kiểm hash đó
cho mọi sự kiện, kể cả trả hồ sơ. Vì thế lối xử lý hồ sơ cũ cũng bị khóa.

Baseline token, token khi gửi và token hiện hành là ba giá trị khác nhau.
Đã đối chiếu bản ghi gốc: nguồn baseline không mất/đổi hash; context doanh nghiệp
vẫn cùng phiên bản. Token còn phụ thuộc kết quả đánh giá và snapshot doanh nghiệp.
Hồ sơ cũ không lưu đủ toàn bộ rubric/kết quả đầu vào để suy ngược mọi thành phần
đã thay đổi từ một hash; không dựng lại lịch sử bằng suy đoán.

Phát hiện có `criterion_index=null`, tức toàn A.8.8, trong khi đầu việc chỉ nâng
một gói Debian. Điều kiện `accepted` cũ đòi thẩm định Compliant toàn control.
Biên nhận nâng gói không chứng minh lịch sử quét hoặc hồ sơ vá OS trên VM.

## Quy trình được bổ sung

1. Board/báo cáo trả `revision_status`: so rubric, tiêu chí, context, baseline,
   nguồn mất/đổi hash và snapshot gửi xác minh. Hiển thị trước khi người dùng lưu.
2. Người xác minh độc lập có thể trả/yêu cầu rà soát hồ sơ cũ. Chỉ chuyển về
   NEEDS_INFORMATION, thêm lịch sử người/thời gian/lý do và bản đối chiếu;
   không sửa baseline, rubric hash, submitted token, phê duyệt hoặc kết luận cũ.
3. Tư vấn chọn lại phạm vi tiêu chí hiện hành và lập hồ sơ kế nhiệm. Khóa hàng
   tiền nhiệm trong giao dịch; gửi lặp/đồng thời trả cùng mã kế nhiệm.
   Hai phía liên kết được; không kế thừa hành động, người thực hiện hoặc phê duyệt.
4. Lập kế hoạch mới. Có thể giữ phạm vi toàn control, một tiêu chí, hoặc chốt
   hợp đồng nghiệm thu riêng một gói/tài sản trước khi duyệt hành động.
   Hợp đồng này không thay phạm vi phát hiện hoặc kết luận control.
5. Với hợp đồng riêng, chốt tài sản, đối tượng, giá trị trước/sau và các JSON
   Pointer trong nguồn gốc; chốt kết quả phép đo độc lập, thời gian thực hiện/đo
   và tuổi phép đo tối đa theo chính sách kế hoạch. Đây không phải ngưỡng ISO.
   Phê duyệt đóng dấu hash hợp đồng; không đổi phạm vi hồi tố cho hành động đã duyệt.
6. Nguồn cũ chỉ là tham khảo cho tới khi người chính được giao chủ động nộp lại.
   Server kiểm đúng tiền nhiệm, đợt, evidence ID, chất lượng và bản gốc/hash.
   Nguồn đã có trong baseline kế nhiệm chỉ được nộp lại khi được chọn tường minh
   trong hợp đồng xác minh riêng **đã phê duyệt đúng hash**. Không đổi ID/hash để
   giả làm nguồn phát sinh sau. Tài liệu tham chiếu đơn thuần không đủ điều kiện.
   Thao tác lặp không nhân nguồn; lịch sử giữ thời điểm thật của nguồn đã có.
   Tái chấp nhận không tự tạo phép đo hoặc lần thực hiện mới. Tài liệu tham chiếu
   vẫn tách khỏi evidence được chấp nhận.
7. Người xác minh tự quyết định. Với `accepted` theo phạm vi riêng, server đọc lại
   JSON nguyên gốc, đối chiếu năm giá trị, thứ tự/thời hạn đo và biên nhận trái nhau.
   Mã thành công trong `/execution` không được dùng thay phép đo độc lập.
   Sai đích/phiên bản, thiếu nguồn, sai hash, quá hạn hoặc mâu thuẫn đều chặn.
8. Xác minh lưu phạm vi, nguồn/hash, JSON Pointer, giá trị và người/thời điểm.
   Có thể VERIFIED hành động nhưng control vẫn thiếu bằng chứng. SoA không tự đổi.
   Đóng hành động cũng phải kiểm lại nguồn/thời hạn và phiên bản xác minh.

Hồ sơ mới lưu hash và bản chụp rubric theo control, định danh lượt đánh giá,
trạng thái đánh giá và hash snapshot doanh nghiệp tại lúc mở phát hiện.
Hồ sơ legacy thiếu các định danh này được hiển thị rõ, không tự điền lại.
Review token mới dùng hash
control để thay quy tắc control khác không tự làm cũ hồ sơ này. Phê duyệt rubric
toàn danh mục vẫn giữ nguyên. **Đổi cấu trúc token có tác động chuyển phiên bản
một lần**: review cũ không được tự chuyển sang hiện hành; phải rà/gửi lại.
Hồ sơ legacy không có hash theo control được đối chiếu bảo thủ theo hash toàn bộ.

## Người dùng bấm ở đâu

Tổng quan 56 control → chọn đúng đợt/control → **Tư vấn & khắc phục**.

- Đọc **Hồ sơ cần rà soát phiên bản**, **Đối chiếu rubric và tiêu chí trước / sau**,
  và bản chụp rubric. Nút xác minh cũ bị vô hiệu hóa và có lý do.
- Người xác minh độc lập điền căn cứ → **Trả hồ sơ để cập nhật snapshot**.
- Tư vấn điền lý do, chọn lại phạm vi → **Lập hồ sơ kế nhiệm** → mở liên kết mới.
- Lập kế hoạch; nếu nghiệm thu một gói, mở **Chốt phạm vi nghiệm thu riêng của
  hành động trước phê duyệt**, chọn nguồn và trường JSON, thời gian/phạm vi đo.
- Người có quyền duyệt/giao lại. Người chính mở **Kiểm bản gốc và nộp lại nguồn
  lịch sử**, hoặc nộp phép đo mới nếu bản cũ quá hạn/không còn đúng trạng thái.
  Hoàn thành công việc rồi gửi xác minh; không kế thừa chữ ký cũ.
- Tú chỉ xác minh bằng tài khoản được phân quyền của mình, sau khi đọc nguồn,
  phạm vi đã duyệt, thời hạn và phần còn thiếu. Kết quả do Tú quyết định.

Hồ sơ gốc:
`781f9732-aab8-46ec-9399-d2f51d201d9e` / phát hiện
`6a61e24e-0779-4342-8fcd-7c39697b9707` / hành động
`1a57e315-eeb9-42e9-84ce-4a7dc021420c`.
Phiên này không gửi sự kiện ghi nào tới hồ sơ đó, không cấp lại vai trò,
không đăng nhập thành viên thật, không đóng zlib1g.

Đã chuẩn bị thêm bản đọc độc lập riêng ngày 13/12 lúc **12:48:31 UTC+7**:
`dpkg-query` thấy `1:1.2.13.dfsg-1+deb12u1`, phép nén/giải nén trong bộ nhớ khớp,
có hash thư viện và SHA-256 JSON. Chỉ lưu trong `work/`, **chưa nộp vào hồ sơ gốc**.
Bản trước/giờ thực hiện được viện dẫn từ biên nhận 01/12, chỉ phần sau là phép đọc mới;
không có lần nâng gói hoặc xác minh mới.

Nếu người phụ trách chủ động nộp bản đọc này qua luồng nguồn hiện có, nên kiểm
nguồn và hoàn tất thay đổi nguồn/phạm vi trước khi lập kế nhiệm, để baseline mới
đúng hiện trạng. Sau đó chọn đúng evidence ID trong hợp đồng, duyệt lại rồi
người chính chủ động tái chấp nhận nguồn baseline có trong phạm vi đã duyệt.
Thời điểm nâng gói vẫn là lịch sử, không tạo thêm một lần nâng gói. Các trường để rà là:

| Căn cứ | JSON Pointer |
| --- | --- |
| Tài sản | `/after/asset/id` |
| Gói | `/after/package/package` |
| Phiên bản trước lịch sử | `/historical_before/package/version` |
| Phiên bản đọc lại | `/after/package/version` |
| Kết quả phép thử độc lập, chế độ exit_zero | `/after/smoke/returncode` |
| Giờ thực hiện lịch sử | `/historical_execution/finished_at` |
| Giờ đọc độc lập | `/after/observed_at` |

Tuổi phép đo tối đa phải do người duyệt chốt theo chính sách kế hoạch; không tự
kéo dài để ép nguồn cũ đạt. Hai mốc gốc vẫn mở từ tiền nhiệm/sáu tài liệu, không bị thay thế.

## Tái lập từ gốc repo

Cài theo README, build React và bật Docker. Không cần DB dự án, Ollama, hồ sơ
trong máy cũ hoặc quyền VM. Bộ mới không gọi model; kiểm nghiệp vụ bằng dữ liệu thử.

```powershell
npm --prefix frontend-react run build
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge' # chỉ trên Windows có Edge; bỏ biến này trên Linux
.\.venv\Scripts\python.exe -X utf8 scripts/check_disposable.py remediation-revisions --headed --output work/kiem-ho-so-cu-moi
.\.venv\Scripts\python.exe scripts/check_disposable.py postgres --output work/kiem-postgres-moi
.\.venv\Scripts\python.exe -m pytest -q tests/test_remediation_revision.py tests/test_remediation.py tests/test_scope56.py
```

Luôn dùng thư mục output mới. Runner tạo/dọn PostgreSQL riêng và kiểm số bảng DB
chính không đổi. Mã hồ sơ, JSON, PDF/Excel và ảnh nằm trong `work/iso_acceptance_<id>`;
đọc tên DB trong `acceptance.json`. API thử dừng và DB được dọn sau phép thử,
không dùng link cổng tạm như một hồ sơ còn hoạt động.

## Kết quả thực chạy và giới hạn

- Python **1.915 đạt**, **8 skip** PostgreSQL ở lượt mặc định; PostgreSQL riêng
  **8/8**, không skip. Bộ luật hồ sơ **392/392**; ràng buộc nghiệp vụ **448/448**.
- Script độc lập tám ca gốc **8/8**; JavaScript **36/36**, lint/build/Ruff/mypy đạt.
- Edge cuối `remediation-revisions-20261213-10-final`: **1/1**, có thao tác React trả hồ sơ,
  lập kế nhiệm và xác minh; API/DB thật cô lập. Đọc file ứng dụng mẫu thực tế
  từ 1.0.0 → 1.1.0, đọc lại riêng; không gọi đây là nâng gói Debian hoặc vá VM.
- Kiểm gửi lặp/đồng thời chỉ một kế nhiệm, nộp nguồn lặp thêm 0, người thực hiện
  bị từ chối tự xác minh; control chưa có human review đạt vẫn giữ riêng.
  Đổi context được phát hiện; người thực hiện không được lập kế nhiệm. Sau khi
  xác minh, cố ý thêm nguồn khác: đóng hành động bị chặn 409. Bản báo cáo/ảnh lưu
  đúng thời điểm xác minh, trước phép thử thêm nguồn có chủ đích này.
  Nguồn baseline đã chọn được tái chấp nhận đúng phạm vi/hợp đồng; nguồn trùng
  không nhân bản, nguồn chỉ tham khảo hoặc chưa có phê duyệt bị từ chối.
- Đã tái hiện riêng lỗi UI: bản gốc sai SHA, server đã chặn nhưng nút đóng vẫn
  bật. Giữ log `07-before-close-guard`; sửa nút đóng/hiển thị cùng readiness,
  chạy lại ca hỏng hash có phục hồi đúng byte trong kho thử. Không tác động kho gốc.
- Unit kiểm sai tài sản/đối tượng/phiên bản, measurement false hoặc sai kiểu,
  thiếu/trùng căn cứ, pointer không tồn tại, nguồn không dùng được, mâu thuẫn,
  thời gian thiếu múi giờ/quá hạn/tương lai/trước thực hiện.
- Giữ lượt lỗi Edge đầu (mã hóa chữ mới) và lượt pytest đầu (mock board cũ thiếu
  phụ thuộc đọc scope). Đã sửa hiển thị và cập nhật mock, không hạ kỳ vọng phân quyền.
- Hợp đồng tự động hiện hỗ trợ **JSON có cấu trúc**. PDF/Excel/tài liệu nghiệp vụ
  vẫn theo thẩm định tiêu chí hiện có; không tuyên bố máy hiểu mọi biên nhận.
  Giá trị trước/sau của hợp đồng hiện là chuỗi định danh/phiên bản; không ép
  số/bool hoặc áp dụng tự động cho mọi loại cấu hình, đào tạo và hoàn trả tài sản.
- Chặn hash bản gốc dùng lại `verified_original`; không tải hoặc thay đổi nguồn
  vận hành. Các chốt thẩm định toàn control, tenant, người thực hiện/người xác minh,
  phê duyệt thực thi lab và SoA vẫn giữ riêng.

Nhận định kỹ thuật: Codex. Chuyên gia AC06 **0/27**, A.8.8 **0/2**;
không tính vai trò thử hoặc kết quả Codex thành quyết định chuyên gia.
