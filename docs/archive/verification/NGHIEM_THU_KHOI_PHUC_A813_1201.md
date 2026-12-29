# A.8.13 · Sao lưu và khôi phục tệp mẫu

**Chốt truy vết ngày 11/12:** [Đặt ca 22 byte khớp và các ca cố ý sai khác cạnh nhau](../../DOI_CHIEU_KHOI_PHUC_A813_1211.md). Hai capture sai khác là lượt mixed ngày 11/11 trên tài sản 08b11382ce92; ca khớp ngày 01/12 dùng tài sản 27188ef438ce, dữ liệu mẫu và mã bản sao khác. Không có kết quả mâu thuẫn của cùng một bản sao. Đã kiểm lại Docker 4/4, thẩm định/SoA lab truy được hai gói cặp tệp riêng; không đổi hồ sơ vận hành đợt chính.

Ngày 01/12/2026 · Mốc kiểm tra `ab46854` · Container lab riêng, đối tượng `lab-business-records`.

## Truy vết hai nguồn đã bàn giao

[Hồ sơ bàn giao](../reports/BAN_GIAO_THAM_DINH_NHOM_NHO_1201.md) ghi hai gói `A8CAP-9a4313b18c29c30afff20516ea49e166ac261b02` và `A8CAP-03c0aceb28e763c1a5fc5ffef66afd7a4973d552`, cùng tài sản `08b11382ce92`. Cả hai ghi bản sao lưu khớp seal và dữ liệu khôi phục khác dữ liệu sao lưu. Báo cáo gốc của gói thứ hai, lượt `67d38694-724e-4cc1-83f8-9df07f5cc3b2`, lưu lúc đo `2026-11-11T14:42:32Z` cùng hai tệp:

| Tệp | Nội dung mẫu | SHA-256 |
| --- | --- | --- |
| `backup.dat` | `business-records-backup` và ký tự xuống dòng | `2a12d75abad6bec7cb1be6b383cf1258d589454918e87024279a25c4405d12de` |
| `restored.dat` | `restore-does-not-match` và ký tự xuống dòng | `14548bc699c9ebda80b5b8ab98f44cff011f5b58c86ae5f0d9666d8746940568` |

Trong `live_setup.sh` ở `ab46854`, ca `mixed` sao chép bản sao lưu sang tệp khôi phục rồi chủ động ghi chuỗi lỗi vào tệp đó. Kết quả khác hash là tình huống được dựng có chủ đích. Bộ thu khi ấy chỉ so hai tệp trong cùng thư mục và đọc thời điểm thu chung. Vì vậy, bằng chứng cũ cho thấy chênh lệch nội dung, còn mã bản sao, đối tượng và thời điểm khôi phục chưa được ràng buộc bằng biên nhận. [Báo cáo gốc](../../a8-results/live-v2-ollama-pilot.json)

## Phép kiểm ở lượt mới

1. `lab_a8/backup_restore.py` sao chép tệp mẫu từ mount chỉ đọc, lưu checksum và biên nhận sao lưu. Sau đó tool khôi phục vào thư mục tạm riêng trong container và đo lại SHA-256 trước khi lưu hiện vật.
2. Bộ thu đọc hai biên nhận và đối chiếu cùng `backup_id`, `asset_id`, `object_id` và đúng tài sản lúc thu. Mỗi lần khôi phục có `restore_id`. Thời điểm sao lưu phải trước hoặc bằng thời điểm khôi phục, và thời điểm khôi phục phải trước hoặc bằng thời điểm thu.
3. Bộ thu tự tính lại hash. Hash trong biên nhận sao lưu phải khớp seal. Hai hash trong biên nhận khôi phục phải khớp tệp đầu vào và đầu ra đã thu. Nếu hồ sơ ghép hợp lệ nhưng bản khôi phục lệch bản sao đã niêm phong, tiêu chí khôi phục ghi **Không đạt**. Nếu thiếu biên nhận, sai mã, sai thứ tự thời điểm hoặc hash biên nhận mâu thuẫn với tệp, tiêu chí ghi **Chưa đủ bằng chứng**. Bộ đánh giá live dùng engine luật hiện có để tổng hợp hai tiêu chí.

Quy tắc mới áp dụng cho lượt live A.8.13. Khi đọc kho lab cũ chưa có biên nhận, bộ thu vẫn đối chiếu được hash sao lưu nếu có đủ tệp và ghi chưa đủ bằng chứng cho khôi phục. Báo cáo đã lưu và raw replay giữ phiên bản của từng lượt.

## Kết quả Docker lab

Lượt thu trên container `27188ef438ce` vào khoảng **09:47:48–09:47:49 (UTC+7)**, dùng `lab_a8/raw/conforming/A.8.13/backup.dat`. SHA-256 của tệp mẫu gốc trước và sau chạy đều là `1f288f4b30e86e7c818ed91db0c54ea2bf71299cf467a7752c234228be2cb88f`.

| Ca | Mã nguồn | Sao lưu | Khôi phục | Kết luận theo rubric lab |
| --- | --- | --- | --- | --- |
| Khôi phục đúng | `A8LIVE-fd91396687c9a8e1575d4b51` | Hash khớp seal | Biên nhận cùng đích và SHA-256 khớp | **Tuân thủ** |
| Khôi phục khác nội dung | `A8LIVE-4080bd2c9b1172c90c247668` | Hash khớp seal | Biên nhận đúng đích, hash dữ liệu sau khác | **Tuân thủ một phần** |
| Thiếu biên nhận | `A8LIVE-5c6a7a6c925134109df40a31` | Hash khớp seal | Dữ liệu giống nhau, thiếu `restore-receipt.json` | **Chưa đủ bằng chứng** |
| Bản sao hỏng sau khi niêm phong | `A8LIVE-fb12fe77fca9c23d0169d862` | Hash khác seal | Hash dữ liệu sau cũng khác | **Không tuân thủ** |

[Báo cáo gốc](../../a8-results/a813-backup-restore-lab-1201.json) chứa nội dung hai biên nhận của các ca có hồ sơ, bản sao, bản khôi phục, hash từng hiện vật, thời điểm và kết luận. SHA-256 của báo cáo là `462746ec440bacbb5b19dfa8b9995434248285ebc28a1244f09b92a26f7cc73f`. Đã tính lại hash từng hiện vật. Một lượt Compose riêng sau khởi động lại cũng đạt 4/4 và giữ nguyên SHA-256 biên nhận khôi phục đã tạo.

## Chạy lại và kiểm thử

Từ thư mục dự án sau khi kích hoạt môi trường Python. Docker cần image lab `iso-a8-live-lab:v2` sẵn có. Nếu thiếu image, dựng theo [hướng dẫn lab](../development/LIVE_A8_V2.md#dựng-và-kiểm-tra).

```powershell
$labName = 'iso-a8-lab-a813-' + [Guid]::NewGuid().ToString('N').Substring(0,12)
$labId = docker compose -p $labName -f docker-compose.a8.yml run --detach --no-deps --pull never --name $labName a8-lab
if ($LASTEXITCODE -ne 0 -or $labId -notmatch '^[a-f0-9]{64}$') { throw 'Không khởi động được lab A.8.13.' }
try {
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        $health = docker inspect --format '{{.State.Health.Status}}' $labId
        if ($health -eq 'healthy') { break }
        Start-Sleep -Milliseconds 500
    }
    if ($health -ne 'healthy') { throw 'Lab A.8.13 chưa sẵn sàng.' }
    python -X utf8 -m lab_a8.verify_a813 --container $labName --output "work/$labName.json"
    if ($LASTEXITCODE -ne 0) { throw 'Có ca A.8.13 khác kết luận mong đợi.' }
} finally {
    docker stop $labId | Out-Null
    docker rm $labId | Out-Null
}
```

- `python -X utf8 -m pytest -q tests/test_a8_live.py tests/test_a8_raw.py tests/test_a8_assessment.py` đạt **48 bài**. Bổ sung ca biên nhận sai bản sao, sai tài sản, sai đối tượng, sai thứ tự thời điểm hoặc sai hash. Các ca pytest dùng tệp tạm thật và giả lập đầu ra Docker. Lượt báo cáo gốc dùng Docker thật.
- `python -X utf8 -m pytest -q` đạt **626 bài**, bỏ qua 8 bài cần DSN riêng. Frontend lint/build đạt. Build có cảnh báo kích thước bundle.

Phạm vi kết quả là hai tiêu chí của phép sao lưu và khôi phục **một tệp mẫu** trong lab. Thẩm định vận hành còn cần log theo kỳ, biên bản khôi phục đúng hệ thống và căn cứ RPO/RTO từ IT vận hành. SoA tiếp tục ở trạng thái dự thảo.
