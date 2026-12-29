# Hướng dẫn điền phiếu chấm mù bằng CLI

## Phạm vi

Tiện ích để **người thật tự chấm**, dựa trên đóng góp của Lê Đăng Khoa tại
`3b40564` ngày 20/12/2026. Không gọi model, không tự chọn nhãn và không ghi vào
kho chuyên gia. Người điều phối chỉ mở kết quả máy sau khi người chấm khóa phiếu.
Excel vẫn là phương án thay thế; xem [hướng dẫn Excel](../verification/FINAL_BUSINESS_VALIDATION_1213.md).

Hai bộ nghiên cứu không thay đổi:

| Bộ | Nội dung | SHA-256 của ZIP |
| --- | --- | --- |
| AC06 v2 | 9 câu, 27 ý | `b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707` |
| A.8.8 | 2 tiêu chí của lượt a8cb2edc | `9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae` |

CLI kiểm hash ZIP trước khi đọc; tiếp tục kiểm manifest, thành phần, rubric và định
danh bằng các hàm của bộ tiếp nhận main. Không có cờ bỏ kiểm hoặc nhận hash tùy ý.
Chỉ đọc gói chấm mù; không đọc báo cáo Agent, snapshot Qwen hoặc đáp án thiết kế.

## 1. Mở công cụ

Cài Python và các dependency theo [README](../../../README.md). Mở PowerShell tại gốc
repo. Không cần bật API, Docker hoặc Ollama để điền phiếu.
Các lệnh dưới dùng ZIP đã có trên máy; bản clone mới không chứa ZIP riêng và
không được tự tạo lại ZIP để thay gói đã khóa.

AC06:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/interactive_blind_grader.py ac06 --packet work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip --output work/phieu-cli/ac06.csv
```

A.8.8:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/interactive_blind_grader.py a88 --packet work/Goi-cham-mu-A88-a8cb2edc-1201.zip --output work/phieu-cli/a88.csv
```

Nhập tên hoặc mã người thực sự chấm. Khai trung thực `no` (chưa xem) hoặc `yes`
(đã xem kết quả/đáp án của chính bộ này). `yes` vẫn được lưu trung thực, nhưng
phiếu không đáp ứng điều kiện chấm độc lập khi tiếp nhận. Tên/mã phải nhập lại
đúng khi tiếp tục; có thể dùng `--reviewer "Mã người chấm"` trong lệnh.

Không đưa người chấm xem tài liệu nghiệm thu, nguồn đáp án, báo cáo đối chiếu
hoặc video trước khi nộp. Tiện ích không thể tự chứng nhận chuyên môn, danh tính
hoặc việc người chấm thực sự chưa xem đáp án; người điều phối xác nhận riêng.

## 2. Điền, xem và sửa trước khi chốt

CLI hiển thị rubric, câu hỏi/câu trả lời AC06 hoặc toàn bộ JSON nguồn A.8.8.
Màn hình tiến độ liệt kê mã dòng còn thiếu.

| Thao tác tại dòng lệnh điều khiển | Tác dụng |
| --- | --- |
| Enter | Chấm ý còn thiếu tiếp theo |
| `xem C01\|recognize` | Xem dòng AC06 đã nhập của chính mình |
| `sửa C01\|recognize` | Điền lại dòng AC06 trước khi chốt |
| `sửa os_patch_verification` | Điền lại tiêu chí A.8.8 trước khi chốt |
| `lưu` | Lưu nháp và thoát |
| `chốt` | Chỉ xuất khi đủ 27 hoặc 2 dòng hợp lệ |

Mã trên là ví dụ; dùng đúng mã CLI đang hiển thị. Khi đang nhập nhãn hoặc viện
dẫn, hoàn thành ý hiện tại rồi dùng lệnh sửa ở dòng điều khiển, hoặc Ctrl+C để dừng.

- AC06: `1=present` (có ý), `2=absent` (thiếu ý), `3=unclear` (chưa rõ).
  Trích nguyên văn đoạn trong câu trả lời; `*` lấy cả câu. CLI tự thêm `C01.answer:`.
  Câu phủ định phải được người chấm xét theo ý nghĩa, không chỉ sự xuất hiện từ khóa.
- A.8.8: `1=Compliant`, `2=Non-Compliant`, `3=Insufficient Evidence`.
  Viện dẫn dạng `ten-tep.json:$.field`, nhiều căn cứ ngăn bằng dấu `;`.
  Chọn trường thật từ JSON hiển thị; có thể dùng chỉ số mảng, ví dụ `$.items[0].name`.
- Nhập lý do theo rubric. Kiểm đoạn trích tồn tại không đồng nghĩa kiểm chứng được
  ý nghĩa hoặc tính đúng của nhãn; quyết định vẫn thuộc người chấm.

CLI ghi giờ thực theo `+07:00` từ đồng hồ máy. Khoảng thời gian từng ý được ghi từ
lúc mở ý đến lúc lưu; không tự coi đó là toàn bộ thời gian đọc gói hoặc so tốc độ
với AI. Khi sửa, dòng nháp đó nhận giờ của lần sửa trước chốt.

## 3. Tiếp tục sau khi dừng hoặc mất điện

Chạy lại **cùng lệnh, cùng tên đầu ra và đúng mã người chấm**. Mỗi ý hoàn thành
được lưu vào `ac06.csv.draft.json` hoặc `a88.csv.draft.json` bằng ghi tạm, flush,
fsync rồi thay tệp nguyên tử. Phiên mới kiểm gói, rubric, người chấm, từng mã dòng,
nhãn, viện dẫn và giờ trước khi nhận nháp. Ý đang nhập dở chưa được lưu cần nhập lại.

Tệp `.lock` nhỏ được giữ lại có chủ đích, nhưng khóa do hệ điều hành quản lý sẽ
tự nhả khi tiến trình kết thúc, kể cả thoát đột ngột. Không xóa khóa khi còn phiên
đang mở. Nếu báo đang dùng ở phiên khác, đóng phiên CLI đó rồi chạy lại.

Nếu nháp hỏng hoặc sai người chấm, CLI từ chối và giữ nguyên nháp; không âm thầm
bỏ qua. Giữ bản lỗi để điều phối kiểm tra hoặc chọn **tên đầu ra mới** để chấm lại.
Độ bền khi mất điện còn phụ thuộc hệ thống tệp và thiết bị lưu trữ; đây không phải
cơ chế chống sửa dữ liệu hoặc xác thực danh tính bằng mật mã.

## 4. Chốt và tiếp nhận

`chốt` ghi đầy đủ CSV vào tệp tạm, đồng bộ xuống đĩa rồi công bố bằng hard link
không ghi đè. Cần hệ thống tệp hỗ trợ hard link như NTFS trên máy hiện tại.
Nếu không hỗ trợ, xuất bị từ chối, nháp vẫn còn; dùng thư mục NTFS hoặc Excel.
CSV đã tồn tại luôn bị từ chối, kể cả nhập lại cùng lệnh. Bản nháp được giữ riêng;
CSV đã chốt không bị sửa. Phiếu, nháp và khóa đặt trong `work/`, không stage lên Git.

**Người điều phối** sàng lọc trước, không có cờ xác nhận chuyên gia:

```powershell
.\.venv\Scripts\python.exe -X utf8 receive_ac06.py --returned work/phieu-cli/ac06.csv --store work/ac06-1210/ket-qua-chuyen-gia
.\.venv\Scripts\python.exe -X utf8 prepare_a88_criterion_handoff.py check work/Goi-cham-mu-A88-a8cb2edc-1201.zip --returned work/phieu-cli/a88.csv
```

Chỉ khi đã có căn cứ người chấm đáp ứng điều kiện độc lập mới dùng
`--confirm-reviewer` theo [quy trình AC06](../../CHAM_DOC_LAP_AC06.md) hoặc
[quy trình A.8.8](../../verification/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md). Không xác nhận phiếu thử/AI
thành chuyên gia. Bộ tiếp nhận hiện có giữ phiếu gốc, chống nhập trùng và tạo bảng
đối chiếu; không cần tạo luồng thống kê thứ hai trong CLI.

Hai nhãn A.8.8 hợp lệ vẫn tính đủ 2/2 dù khác Agent; mức đồng ý tính riêng. AC06
đối chiếu riêng từ khóa và các ý Qwen có căn cứ, không đổi ý chưa viện dẫn thành
`absent`. Macro-F1 dùng những cặp so được theo báo cáo hiện có.

## Kiểm thử và giới hạn

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/test_interactive_blind_grader.py
```

Kiểm thử dùng gói/phiếu tổng hợp trong thư mục tạm, không ghi kho chuyên gia.
Bao gồm 27 ý AC06, 2 tiêu chí A.8.8, nhập lặp, bản nháp lỗi, gói lỗi, sửa nhãn,
thoát đột ngột và bảo vệ CSV. Không đổi checklist **11/15 PASS**; đây là hỗ trợ
nhập phiếu, không phải một thực nghiệm chấm chuyên gia mới.
