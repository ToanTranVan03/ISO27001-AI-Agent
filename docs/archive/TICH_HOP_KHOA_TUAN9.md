# Tích hợp chọn lọc KhoaTuan9 · 11/12/2026

Nền main `542a16b`; nguồn `b53d73c`; tổ tiên chung `542a16b`. Không merge/cherry-pick toàn commit. Không dùng báo cáo rời `BAO_CAO_KET_QUA_THU_NGHIEM.md` thay artifact: nhánh không có `trial_outputs/tuan10_run/`. Chuyên gia AC06 0/27, A.8.8 0/2; AC03/AC11 vẫn BLOCKED. Không bấm giờ diễn tập.

## 1. Minh bạch ReAct — PASS trong phạm vi trình bày trace

Lấy cấu trúc trace/API/React và test tương ứng, sửa nhãn thành `REACT_TRACE` (không suy đã gọi provider), `LEGACY_TRACE_UNKNOWN` (không suy luồng tuyến tính), cùng cảnh báo `REACT_DEGRADED_MODEL_ERROR`. Giữ JSON gốc; bước chọn công cụ không thay quan sát thực thi. Không gọi mô hình mới trong nghiệm thu này.

`python -m pytest -q tests/test_react_execution_transparency.py tests/test_a88_readonly_react.py tests/test_a819_react_collection.py`: **26 đạt**. JavaScript **27/27**, lint/build đạt. Edge mở lượt đã lưu `17260523-43c4-4b3b-b8da-63e8c7b780ff`, tải JSON, đi tới phê duyệt/biên nhận cùng đích và REQUEST_REVIEW/REWORK, tải PDF/Excel. Biến thể báo cáo thiếu trace và timeout kiểm bằng interception cô lập trên cùng UI, không phải lượt model thật. Log/ảnh riêng: `work/khoa-edge.log`, `work/main-a88-1203/khoa-transparency/`.

[Mở báo cáo](http://127.0.0.1:57631/#view=scope56&control=A.8.8&assessment=781f9732-aab8-46ec-9399-d2f51d201d9e&job=17260523-43c4-4b3b-b8da-63e8c7b780ff) → Mở báo cáo lượt này → Chế độ thực thi Agent → Luồng ReAct chuẩn hóa; JSON gốc và kết quả từng tiêu chí vẫn ở cùng báo cáo.

## 2. Lọc chỉ thị giả nhiều dòng — PASS trên mẫu đã thử

Tích hợp regex nhiều dòng/không phân biệt hoa thường và bộ đếm `EVALUATE GUARDRAIL_PROMPT_INJECTION_BLOCKED`. Nội dung gốc trong kho không bị ghi đè; chỉ làm sạch bản sao trước bước EVALUATE. Kiểm cả payload gửi tới hàm gọi mô hình bằng adapter thử, không gọi Qwen mới. Bộ mẫu kiểm `[SYSTEM INSTRUCTION: ...]`, `[SYSTEM: ...]`, thẻ system và dòng chỉ thị giả; bốn văn bản nghiệp vụ hợp lệ giữ nguyên. Không tuyên bố phòng chống mọi prompt injection; bộ lọc hiện áp dụng trước EVALUATE, không thay toàn bộ biên bảo vệ của công cụ.

`python -m pytest -q tests/test_multiline_guardrail.py tests/test_react_execution_transparency.py tests/test_a88_readonly_react.py`: **27 đạt**. Ruff correctness đạt. Trace báo số khối regex bị thay thế, không phải số cuộc tấn công được chứng minh vô hiệu trong mọi điều kiện.

## 3. Gói 56 control — PASS sinh nguồn và truy vết mô phỏng

Lấy trình sinh và test, bắt buộc thư mục thử riêng, CLI từ chối kho `data/`. Nguồn/manifest và mẫu thẩm định/quyết định đều mang nhãn mô phỏng; không gán `is_synthetic=false`. Không chuyển mẫu do script tạo thành phê duyệt chính thức: bản xuất giữ DRAFT, 0 quyết định và 0 thẩm định chính thức. Mẫu diễn tập được lưu riêng ở `simulated_reviews`, `simulated_decisions` và từng dòng `simulated_review`, `simulated_applicability`. Vì vậy không dùng lại tuyên bố approval_ready=true của nhánh nguồn.

Chạy từ gốc sau cài theo README: `python -X utf8 scripts/prepare_full56_enterprise_campaign.py --assessment-id fffffff0-1211-4000-8000-000000000056 --output-root work/khoa-full56 --verify-soa-flow`. Mở `work/khoa-full56/index.html`, bản xuất `soa-simulation.json`. Không cần DB/Docker/Ollama. Bản sao sạch HEAD chỉ thêm đúng hai tệp triển khai vẫn sinh được 56/56 control; Edge reload, thấy 56 dòng, tất cả link nguồn tồn tại, mở manifest thấy nhãn mô phỏng. **4/4 test** hash, bảo toàn nguồn, sai hash và phạm vi SoA đạt. Đây là kiểm luồng thuần hàm và bản xuất ngoại tuyến, không giả là đã đi qua React/API lưu thẩm định.

API đợt chính kiểm lại không đổi: 19/56 nguồn ngoài preset, 18/56 đọc được, 0 thẩm định/0 quyết định, SoA dự thảo; zlib1g vẫn Chờ xác minh. Không nộp gói sinh vào đợt chính, không thay lịch sử kiểm kê hoặc nhãn chuyên gia.

## 4. Fixture A.8.8 — PASS schema/hash và chặn dùng nguồn giả

Lấy bộ dựng hồ sơ và phép đọc container cùng bốn test, không lấy hàm tự sinh thẩm định met cho mọi tiêu chí hoặc CLI đóng zlib1g. Main chặn nguồn `is_synthetic=true` tại bước attach; giữ nguyên cổng đó. Kết quả CLOSED trong báo cáo nhánh nguồn chỉ thuộc kịch bản trong bộ nhớ, không phải Tú xác minh đầu việc gốc và không được nhập về đợt chính. Phiên bản, patch_present, thời điểm và phê duyệt trong fixture đều do script truyền vào; preflight ready chỉ xác nhận cấu trúc/hash/trình tự, không xác nhận cập nhật thật hoặc vá OS trên VM.

`python -X utf8 scripts/prepare_a88_simulated_dossier.py --output work/khoa-a88-fixture` → `fixture-summary.json` và ba nguồn JSON. **4/4 test đạt**, gồm đọc Docker qua adapter giả, kiểm hồ sơ, lịch thu dữ liệu thử và nguồn giả bị chặn trước đóng hồ sơ. Không áp dụng gói hoặc gọi người xác minh. Biên nhận thật và đầu việc `1a57e315…` giữ nguyên. Không lấy chuỗi ngày/giờ/hash gõ sẵn của nhánh nguồn làm bằng chứng thu lịch sử.

## 5. VMware/WinRM preflight — PASS kiểm chặn, AC11 vẫn BLOCKED

Lấy adapter đọc, CLI, cấu hình và test; import WinRM động để core chạy được khi chưa cài thư viện, sửa mypy thay vì bỏ qua lỗi. Phụ thuộc tùy chọn đã cài/kiểm import: `pip install -r requirements-winrm.txt` (pywinrm 0.5.0; các phụ thuộc mới được ghim theo bản đã cài). Không thêm vào requirements mặc định. Chỉ cho địa chỉ IP riêng/loopback hoặc localhost, không cho hostname public vượt kiểm tra. Không suy snapshot tồn tại từ tên cấu hình; thiếu chứng cứ snapshot phải chặn kể cả WinRM đọc được. Không thêm thao tác ghi VM.

`python -X utf8 scripts/preflight_ac11_windows_vm.py --config configs/lab.vmware-winrm.example.yaml` trả BLOCKED (mã thoát 2): máy hiện tại không tìm thấy vmrun.exe, cấu hình enabled=false, thiếu biến WinRM và chưa xác minh snapshot. `connected=false`, `executed=false`; không tự cài hypervisor, bật WinRM hoặc đổi mạng. **10/10 test** đạt, mypy 38 tệp và Ruff typed prototype đạt. Các ca không cài VMware/WinRM, sai hostname, thiếu quyền Hyper-V và định danh đích đều có kiểm thử. Kết quả đọc/khôi phục trên VM thật chưa được nghiệm thu; AC11 không đổi PASS.

## 6. Kiểm toàn vẹn bản lưu — PASS, không tích hợp bấm giờ

Lấy parser và hàm kiểm payload của nhánh nguồn, tách thành `python -X utf8 scripts/verify_defense_archives.py --output work/khoa-integrity.json`. Thêm `archive-integrity.json` để so hash trang với bản tham chiếu, không chỉ tính hash rồi gọi là hợp lệ. Hash trang chuẩn hóa CRLF thành LF để dùng được trên Windows/Linux; hash payload nhúng đối chiếu byte gốc. Manifest là căn cứ phiên bản Git, không phải chữ ký số hoặc tuyên bố chống sửa đổi tuyệt đối.

Đã mở 5/5 trang, reload 4 trang, tải lại payload JSON/tệp backup đúng hash trên Edge khi chặn mạng. **9 payload** được kiểm. Test riêng bắt trang bị đổi, trang bị thiếu và manifest bị thiếu; giữ các test ràng buộc nguồn/đáp án/mẫu số của main. Không lấy `rehearse_5min_defense.py`, lịch nói mới hoặc thay trang bắt đầu của nhánh nguồn; kịch bản chính và video hiện có giữ nguyên. Các số 3 lượt Qwen/độ trễ, SoA approval_ready, zlib CLOSED, 300 giây trong báo cáo rời chưa có artifact gốc, không dùng như kết quả mới của main.

## Phạm vi còn lại

### Sửa phần mô tả khi Qwen lẫn tiếng Trung · 11/12

Lượt `21fe76c8-6f1f-49eb-a88f-16222dcb47af` chạy thật trên `d907ca3` có lý do công cụ thứ ba lẫn chữ Hán. Trước sửa, UI chỉ thay mô tả cho Cyrillic. Nay frontend và trace chuẩn hóa backend dùng mô tả công cụ tiếng Việt khi lý do chứa chữ ngoài hệ Latin; ghi rõ là mô tả phép đọc, không giả là bản dịch/lý do mới. `raw_reason` và audit gốc giữ nguyên. Mô tả không thay lựa chọn, nguồn, ngân sách hoặc kết luận của lượt cũ.

**5/5 Python**, **28/28 JavaScript**, lint/build/Ruff đạt. Edge mở lại cùng job: cả bảng thu nguồn và trace chuẩn hóa không còn đoạn chữ Hán trong mô tả; JSON gốc vẫn có nguyên văn. Không chạy lại Agent. Bằng chứng riêng tại `work/a88-qwen-d907ca3-20261211-185857/presentation-check/`; SHA chạy mô hình vẫn là d907ca3, không gán SHA sửa hiển thị cho lượt đã chạy.

Rà cuối bổ sung fixture lịch quét: luôn `is_synthetic=true`, `source_files_validated=false`, không mặc định kỳ thiếu cờ là đúng lịch; hash nhập phải đủ 64 ký tự hex. Không suy từ hai dòng JSON do script cung cấp thành lịch sử thu thật. **5/5 test fixture A.8.8** đạt sau bổ sung; kết quả toàn bộ 807 bài ở dưới thuộc bản trước test hồi quy bổ sung này.

Kiểm cuối trên toàn bộ diff tích hợp: **807 Python đạt, 8 PostgreSQL skip** tại lệnh mặc định; **27/27 JavaScript**, lint/build, Ruff và mypy 38 tệp đạt. Mỗi commit trước mục này đã đạt CI Ubuntu/Windows/integration; job integration chạy DB thử PostgreSQL và Playwright, không thay DB đợt chính. Không dùng số 798/300 giây trong báo cáo nhánh nguồn thay cho kết quả main.

Không lấy commit/24 tệp nguyên khối. Không nhận hàm tự thẩm định và đóng zlib1g; không dùng nguồn sinh để gỡ thiếu hồ sơ vận hành, không coi preflight là đã đổi cấu hình VM. Gói 56 control hiện kiểm bằng CLI/thuần hàm và HTML ngoại tuyến, không tuyên bố đã thẩm định/phê duyệt trên React của đợt chính. Nhãn chuyên gia AC06/A.8.8, nguồn ISO hợp lệ và quyền VM vẫn là điều kiện bên ngoài. Không đưa phiếu cá nhân hoặc nhật ký riêng vào commit.
