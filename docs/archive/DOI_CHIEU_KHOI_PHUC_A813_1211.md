# A.8.13 · Chốt truy vết sao lưu–khôi phục · 11/12/2026

Tác giả nhận định kỹ thuật: **Codex**. Nền `main` tại `c2c87c2`. Phạm vi: tệp mẫu trong Docker lab; không xác nhận khả năng khôi phục hệ thống vận hành hoặc tự phê duyệt SoA đợt chính.

## Câu trả lời khi bảo vệ

> Báo cáo khôi phục khớp dùng ca conforming ngày 01/12, tệp mẫu 22 byte trên container 27188ef438ce và biên nhận có mã bản sao. Hai mẫu bị ghi khác là hai lượt mixed ngày 11/11 trên container 08b11382ce92: kịch bản cố ý ghi dữ liệu khác vào tệp khôi phục. Đó là các ca khác nhau, không phải cùng một bản sao đổi kết quả. Em đã kiểm lại từng cặp bằng byte và SHA-256, đồng thời tách hash tệp dữ liệu khỏi hash biên nhận JSON. Hai mẫu cũ chưa có biên nhận ràng buộc bản sao, nên khi phát lại theo rubric hiện hành phải giữ thiếu bằng chứng, không sửa ngược lịch sử.

## Đối chiếu từng ghi nhận

[Báo cáo Docker gốc ngày 01/12](../a8-results/a813-backup-restore-lab-1201.json) có SHA-256 tệp `462746ec440bacbb5b19dfa8b9995434248285ebc28a1244f09b92a26f7cc73f`. Đã kiểm lại hash **tất cả artifact**, định danh, thời gian và kết luận hai ca dưới đây. ID A8LIVE là mã quan sát của collector; báo cáo `verify_a813` không có job_id Qwen riêng.

| Ca / lượt hoặc quan sát | Tài sản, thời điểm UTC | Mã bản sao / mã khôi phục | Cặp dữ liệu và kết quả |
| --- | --- | --- | --- |
| `A8LIVE-fd91396687c9a8e1575d4b51` · conforming | `27188ef438ce`, `2026-12-01T02:47:48.944547Z` | `93cc71dc-14b6-4098-8a27-d6c0c17bbaf0` / `94763835-70e9-46ed-80d8-72d07ed89b93` | `backup.dat` 22 byte và `restored.dat` 22 byte cùng `1f288f4b…cb88f`. Sao lưu đạt, khôi phục đạt → **Tuân thủ trong lab**. |
| `A8LIVE-4080bd2c9b1172c90c247668` · mixed | `27188ef438ce`, `2026-12-01T02:47:49.043126Z` | `32cb0205-53fa-4af3-9199-01e2806966d1` / `4095c1bd-2ac7-483f-a8a1-5e985540cd5f` | Backup 22 byte `1f288f4b…cb88f`; restored 23 byte `14548bc6…40568`. Biên nhận đúng cặp, khác dữ liệu có chủ đích. Sao lưu đạt, khôi phục không đạt → **Tuân thủ một phần trong lab**. |
| `67d38694-724e-4cc1-83f8-9df07f5cc3b2` · mixed, nguồn `A8CAP-03c0aceb28e763c1a5fc5ffef66afd7a4973d552` | `08b11382ce92`, `2026-11-11T14:42:32Z` | Không được lưu trong nguồn cũ | Backup 24 byte `2a12d75a…d12de`, restored 23 byte `14548bc6…40568`. Khác nội dung; lịch sử ghi Partially Compliant. Phát lại rubric hiện tại: **Chưa đủ bằng chứng** do thiếu biên nhận ghép bản sao. |
| `0b7dc9e9-4d6c-4e0a-9a0f-df3a78feea9e` · mixed, nguồn `A8CAP-9a4313b18c29c30afff20516ea49e166ac261b02` | `08b11382ce92`, `2026-11-11T15:24:43Z` | Không được lưu trong nguồn cũ | Cùng loại cặp dữ liệu cố ý lệch như lượt trước. Lịch sử ghi Partially Compliant; phát lại rubric hiện tại: **Chưa đủ bằng chứng**. |

Tệp nguồn conforming là `lab_a8/raw/conforming/A.8.13/backup.dat`, nội dung `enterprise-backup-v2` kèm CRLF, 22 byte trong bản lưu đã kiểm. Hai capture cũ chứa `business-records-backup` và LF (24 byte), còn restored chứa `restore-does-not-match` và LF (23 byte). Đã đối chiếu mã profile trong hai hồ sơ gốc tại `data/a8-study/7f7c009b-bdcd-5b33-934e-15251ad2c976/<run_id>.json`: đều **mixed**. Cả artifact và hash báo cáo khai trong capture khớp hồ sơ tương ứng, không có ghép nhầm nguồn.

`git show ab46854:lab_a8/live_setup.sh` xác nhận kịch bản cũ sao chép `backup.dat` rồi chủ động ghi `restore-does-not-match` vào `restored.dat` ở profile mixed. Các tệp khi ấy nằm dưới `/lab/live/mixed/`. Bộ hiện tại dùng `/lab/live/<profile>/backup-exercise/` với biên nhận. Không coi hai đường dẫn hoặc hai loại tệp mẫu là cùng một bản sao.

**Giới hạn nguồn cũ:** nội dung byte còn trong artifact đã niêm phong và đã được xuất lại để đối chiếu; không khẳng định đó là nội dung còn nằm trên filesystem container hôm nay. Không có `backup-receipt.json`/`restore-receipt.json`, `backup_id`, `restore_id` hay thời điểm khôi phục trong hai capture cũ; không tự bổ sung các trường đó. Kết quả phát lại của Codex tách khỏi kết luận lịch sử đang lưu trong đợt chính.

## Hash dữ liệu và hash biên nhận là hai phép kiểm khác nhau

| Đối tượng được hash | SHA-256 đầy đủ / ý nghĩa |
| --- | --- |
| Dữ liệu mẫu 22 byte | `1f288f4b30e86e7c818ed91db0c54ea2bf71299cf467a7752c234228be2cb88f` |
| Dữ liệu backup cũ 24 byte | `2a12d75abad6bec7cb1be6b383cf1258d589454918e87024279a25c4405d12de` |
| Dữ liệu restored khác, 23 byte | `14548bc699c9ebda80b5b8ab98f44cff011f5b58c86ae5f0d9666d8746940568` |
| JSON biên nhận sao lưu conforming | `0cca42f080e405d9632cbb43e6baabb49a309581f19abd40224853eea7cd8bf7` |
| JSON biên nhận khôi phục conforming | `c833848d8fe30bcec9b3051424d3df6e860a77c525493a370531c7ba1872d15d` |
| JSON biên nhận sao lưu mixed | `f5cadc3923e6a1734697346d59a5e6931a689771733183d6046747a55aab6e39` |
| JSON biên nhận khôi phục mixed | `265c772bee1cb97e4b1951919199abf2d3f3252abd6e2b957f8d6d1fe79157e4` |

Hash JSON xác nhận đúng byte của **biên nhận**, không được đem so trực tiếp với hash `backup.dat`. Đối chiếu dữ liệu dùng các trường `backup_sha256`, `input_sha256`, `restored_sha256`, seal và hash tính lại từ cặp tệp. Hai biên nhận phải cùng asset/object/backup_id, đúng thứ tự thời gian; thiếu hoặc mâu thuẫn hồ sơ thì unknown. Logic hiện hành tại [`_restore_matches`](../../evidence_collectors/a8_live.py) đã phân biệt đúng, không sửa rubric hoặc bộ thu trong lượt này.

Hai bản sao ngày 01/12 có cùng hash dữ liệu mẫu nhưng **backup_id khác nhau**. Chuỗi lỗi khôi phục cũng được dùng lại ở nhiều ca, nên cùng hash restored không chứng minh cùng lần khôi phục. Không dùng hash đơn lẻ để thay liên kết asset/object/backup_id. Phép phát lại nguồn cũ của Codex giữ thời điểm quan sát gốc để kiểm các quy tắc ghép biên nhận, không phải lượt thu mới hay đánh giá Qwen mới.

Hai hồ sơ cũ có hash báo cáo canonical lần lượt `c39d7e9b…ed540` và `9df9690f…e6925`, đã xác minh đúng quy ước bỏ trường tự chứa `sha256` trước khi hash. Đây cũng không phải hash byte tệp dữ liệu hoặc hash toàn bộ tệp JSON chứa cả metadata hồ sơ.

## Đường SoA → thẩm định → đúng hai cặp tệp đã kiểm trên Edge

[Mở SoA lab A.8.13](http://127.0.0.1:53450/#view=scope56&control=A.8.13&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976), DB thử riêng `iso_acceptance_99c8d87ae8b5`. UUID đợt seed trùng đợt chính nhưng **DB, cổng và kho nguồn tách riêng**. Tất cả quyết định là dữ liệu thử.

1. **Quản lý nguồn, tiêu chí và hồ sơ bàn giao → Lọc điều kiện trình duyệt SoA: Đủ điều kiện hồ sơ → tìm A.8.13 → Bổ sung**.
2. Mở **02 · Thẩm định kết luận trên nguồn hiện hành → Thẩm định đã lưu**. Căn cứ ghi rõ conforming khớp và mixed cố ý khác; viện dẫn riêng các nguồn bên dưới. Người thẩm định thử khác người admin thử ghi tính áp dụng.
3. Mở **01 · Đọc tiêu chí & bổ sung bằng chứng → Đọc nội dung bằng chứng** hoặc tải **Bản gốc** của `a813-conforming-pair.json` và `a813-mixed-pair.json`. Mỗi gói chứa đúng mã bản sao, mã khôi phục, tài sản, hai biên nhận, nội dung cặp tệp và hash từng artifact.

| Tệp nguồn trong lab mới | Mã nguồn |
| --- | --- |
| Biên nhận sao lưu conforming | `WEB-a6297deac26ab610768eedd65ff00698` |
| Biên nhận khôi phục conforming | `WEB-9591024dc7816b49119e4cfabbf701ce` |
| Cặp dữ liệu và biên nhận conforming | `WEB-f151443cfa9adb404efc0ac8679b7f72` |
| Cặp dữ liệu và biên nhận mixed | `WEB-8de0645fbe5beaf45e85eee7a792c2fd` |

Edge đã tải lại trang, đi từ dòng SoA đến thẩm định và nguồn, tải lại hai gói từ API và kiểm hash. Cặp tệp trích nguyên byte nằm ở `work/a813-closeout-1211/browser/a813-pairs/{conforming,mixed}/`. SoA tải mới ở `work/a813-closeout-1211/browser/a813-soa-final.json`; hai nguồn được tải lại từ giao diện ở `work/a813-closeout-1211/downloaded/`. Bảng bốn ca cạnh nhau có liên kết tới cặp tệp tại `work/a813-closeout-1211/trace/index.html` và `history-audit.json`. Nhật ký/thông tin đăng nhập và các hiện vật sinh ra không đưa Git.

**Kết luận thẩm định lab tổng thể vẫn Chưa đủ bằng chứng**, SoA `DRAFT_NOT_APPROVED`: hai phép thử một tệp không thay log sao lưu theo kỳ, khôi phục vận hành và RPO/RTO. Thêm nguồn làm thẩm định cũ cần rà lại; sau thẩm định lại SoA vẫn chặn duyệt toàn đợt. Đợt chính cổng 8000 giữ nguyên nguồn và quyết định thực tế; runner xác nhận bộ đếm bảng chính không đổi.

## Kiểm thử và tái lập từ gốc repo

Lượt Docker mới chỉ đọc lại những ca có sẵn trên container `08b11382ce92`, đạt **4/4**: conforming Compliant, mixed Partially Compliant, incomplete Insufficient Evidence, nonconforming Non-Compliant. Hai mã bản sao hiện tại là `81c4b51a-752f-4386-b397-2229c5b70f80` và `557bd4c3-396c-4621-9f3c-ae7607addc9c`, khác các mã trong báo cáo lưu ngày 01/12. Báo cáo mới lưu riêng `work/a813-closeout-1211/docker-recheck.json`, không ghi đè lịch sử. Không gọi Qwen mới; kết luận kỹ thuật từ bộ luật/rubric hiện hành.

**79/79** Python liên quan đạt; frontend lint và **24/24 JavaScript** đạt; **1/1 ca Edge/PostgreSQL thử** đạt sau bổ sung kiểm cả hai cặp tệp trong cùng đường SoA. Mở lại bằng Edge có kiểm reload và hash hai gói tải xuống. Không phát hiện lỗi triển khai cần sửa; thay đổi mã chỉ mở rộng nghiệm thu trình duyệt, các sửa còn lại làm rõ tài liệu. Checklist toàn đề tài giữ **11/15 PASS**.

Bộ Python đầy đủ chạy mới trên cùng diff: **770 đạt, 8 PostgreSQL bỏ qua** ở lệnh mặc định, 14,27 giây. Ca Edge A.8.13 nêu trên dùng DB thử thật; không gộp nó với tám bài PostgreSQL chuyên biệt. CI của commit bàn giao được theo dõi riêng theo SHA.

```powershell
$out = "work/a813-demo-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $out | Out-Null
.\.venv\Scripts\python.exe -X utf8 -m lab_a8.verify_a813 --container iso-a8-lab --output "$out/docker-recheck.json"
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe -X utf8 run_isolated_acceptance.py --execute --a813-soa-revalidation --keep-a813-soa --headed --output "$out/acceptance.json" --artifact-dir "$out/browser"
Get-Content "$out/acceptance.json" -Raw -Encoding utf8 | ConvertFrom-Json | Select-Object -ExpandProperty retained_a813_soa
```

Cần môi trường đã cài/build theo README, Docker lab và PostgreSQL cục bộ được cấu hình. Mỗi lượt có DB/cổng/mã nguồn thử mới. Mật khẩu lab giữ bằng DPAPI trong thư mục DB thử; không đưa vào tài liệu/Git. [Kiểm thử đường SoA hai cặp](../../frontend-react/tests/live-a813-soa-revalidation.spec.js).
