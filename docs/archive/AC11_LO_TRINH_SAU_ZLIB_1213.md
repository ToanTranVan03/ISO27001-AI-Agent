# AC11 — phần mềm, đầu vào và phương án lab sau 13/12

**Trạng thái: BLOCKED.** Bản khảo sát ban đầu chỉ rà code/preflight đọc;
phần triển khai mock tiếp theo được cập nhật bên dưới. Không tạo VM,
không bật WinRM, đổi mạng/Windows hoặc chạy executor Windows thật.
Zlib1g CLOSED trên container không thay ca VM/AD/GPO của AC11.

## Cập nhật sau triển khai mock cùng ngày

Đã hoàn thành contract/ledger/API/React, đo lại–xác minh–phục hồi thử và báo cáo,
cùng adapter Windows typed tắt mặc định, kiểm WhatIf/delta với fake port.
[Kết quả mới, lệnh và giới hạn](AC11_KIEM_THU_TRUOC_VM_1213.md) ·
[Biểu mẫu cho quản lý lab](AC11_HUONG_DAN_QUAN_LY_LAB.md).
Vẫn thiếu concrete port Windows thật được nối/kiểm và VM/quyền/phê duyệt;
AC11 BLOCKED. Các bảng khảo sát dưới đây là trạng thái **trước triển khai mock**.

## Điều kiện nghiệm thu gốc

[Đặc tả v1.0 §16 AC11](CODEX_BUILD_SPEC.md#16-final-acceptance-checklist-and-traceability)
yêu cầu ít nhất một thay đổi thật được phép trên VM/AD/GPO, có LAB trước–sau,
phê duyệt và phương án phục hồi. [§11.2](CODEX_BUILD_SPEC.md#112-minimum-real-actions)
và Phase 12 ưu tiên thay đổi nhỏ có thể phục hồi, ví dụ timeout khóa màn hình
của đúng người dùng thử. Vá OS không bắt buộc. Phải kiểm cả dữ kiện đo lại và
phục hồi theo ca đã duyệt; mô phỏng hoặc script có sẵn chưa đủ PASS.

## Mã hiện có và khoảng trống

| Phần | Đã có trong repo | Còn thiếu để thực thi thật |
| --- | --- | --- |
| Cấu hình/allowlist | [lab.py](../../src/compliance_ai/lab.py): schema chặt, mạng cô lập, đích, user, snapshot, biến credential; mặc định tắt | Cấu hình đích thật được duyệt; không dùng GUID/phiếu mẫu làm quyền thật |
| Hypervisor/snapshot | VMware probe; Hyper-V đọc VM/GUID và checkpoint gắn đúng VM, test sai định danh | Quyền đọc thực tế và snapshot có thể phục hồi; recheck tại thời điểm áp dụng |
| Thu trạng thái Windows | WinRM đọc screen saver/timeout, kiểm đích/user; [script đọc cố định](../../lab/Read-ScreenLock.ps1) | Đọc thật đúng người/SID/profile trong VM, lưu nguồn trước–sau; kiểm hiệu lực trong phiên thử thay vì chỉ suy từ một giá trị registry |
| Script thay đổi | [Set-ScreenLockTimeout.ps1](../../lab/Set-ScreenLockTimeout.ps1): đúng máy/user, trước khớp, chỉ siết timeout, `WhatIf`, `Approved` | Catalog/hash script được duyệt và dispatcher an toàn; không coi switch Approved hoặc tên snapshot là phê duyệt/khôi phục đã xác minh |
| Luồng phê duyệt | [actions.py](../../src/compliance_ai/actions.py), [workflow_api.py](../../src/compliance_ai/workflow_api.py): hash, expiry, quyền, idempotency và đọc lại cho simulator | Plan hiện chỉ nhận `execution_mode=SIMULATION`; registry vẫn `apply_sim_baseline`/`apply_sim_patch`. Chưa nối một action LAB Windows thật vào đường này |
| Thực thi và phục hồi | Preflight/dry-run; script thay đổi cố định; recovery trong simulator | Typed LAB port/executor, ledger/timeout không lặp mù, fresh-read trước/sau; handler phục hồi đúng VM/checkpoint theo quyền duyệt và đọc lại sau phục hồi |
| React/báo cáo | Luồng khắc phục, nguồn, actor, xác minh/phạm vi; lab MFA/ứng dụng mẫu có đường riêng | Nối đúng action LAB Windows vào giao diện/API, tách nhãn LAB/SIMULATION và nguồn, không tái sử dụng biên nhận Docker thành bằng chứng VM |

Vì vậy **có VM chưa đủ**: vẫn phải nối và kiểm đường thực thi thật, đo lại, phục
hồi và truy nguồn qua ứng dụng. Không mở rộng enum sang LAB rồi chạy thẳng script
để bỏ qua gate của đích/hash/người duyệt.

## Có thể chuẩn bị bằng code trước khi có VM

1. Hoàn thiện typed port và schema LAB tách simulator; catalog script cố định,
   tham số giới hạn, VM/GUID/user/SID/checkpoint, immutable plan hash và quyền.
2. Dùng transport giả để kiểm từ chối sai đích, thiếu/đổi approval, hash script
   sai, baseline drift, expired/replay, timeout/unknown outcome và retry đồng thời.
3. Nối ledger/API/React và báo cáo LAB có nguồn trước–sau; thiếu đích/quyền phải
   trả BLOCKED, không fallback sang simulator rồi ghi như thực thi thật.
4. Kiểm handler recovery với transport giả; chỉ phục hồi thật khi exact VM,
   checkpoint và thao tác đó đã được duyệt. Không dùng lệnh LLM tự viết.

Đây là danh sách công việc tiếp theo, **chưa triển khai trong lượt rà này**.
Test mock/parse PowerShell không chứng minh đọc hoặc ghi VM thực tế.

## Việc bắt buộc có VM/quyền thật

- Chủ lab cấp một VM Windows riêng, hệ điều hành được phép dùng, đúng GUID,
  mạng cô lập, tài khoản thử giới hạn và snapshot/checkpoint có thể phục hồi.
- Người có quyền duyệt đúng thay đổi, đích/user, cửa sổ và phục hồi. Nếu chọn
  siết timeout, phải đọc giá trị thật trước rồi mới khóa kế hoạch; các số giây
  minh họa thuộc chính sách lab, không phải ngưỡng ISO.
- Chạy đường LAB đã nối: đọc trước → dry-run → duyệt → ghi một lần → đọc độc
  lập trên cùng VM/user → kiểm tác động trong phiên thử → phục hồi đã duyệt và
  đo lại. Giữ cả lỗi/pending, không chỉ biên nhận thành công.
- Mở lại trên React/JSON/PDF/Excel để thấy VM, snapshot, actor, hash và kết quả.
  Đủ chuỗi này mới xét PASS AC11, không suy từ CLOSED của zlib1g.

## Docker/Linux hỗ trợ đến đâu?

Có thể kiểm schema/receipt, hash, ràng buộc nguồn, phân vai/approval, idempotency,
đối chứng “công cụ thành công nhưng đo chưa đạt” và recovery bằng adapter thử.
Các ca zlib1g, ứng dụng mẫu và A.8.13 là bằng chứng bổ trợ cho luồng phần mềm;
không thay HKCU/GPO, Windows identity, WinRM hay checkpoint của VM thật.

## Máy 16 GB: phương án có điều kiện

Lượt đọc hiện tại: Windows 10 Pro, khoảng **15,78 GiB RAM**, còn **0,62 GiB**;
C còn **10,93 GiB**, D còn **17,14 GiB**. Get-VM bị từ chối quyền; preflight
cấu hình Hyper-V mẫu trả **BLOCKED**, enabled=false, connected/executed=false.
Đây là số đo tức thời, không phải dung lượng dự phòng đã cam kết.

- Ưu tiên Hyper-V đã có, **một client Windows riêng**, chưa dựng Server/AD nhiều
  máy. Ví dụ ngân sách lab: 2 vCPU, 4 GiB RAM; VHDX dự kiến 80 GiB trên D và
  dung lượng bổ sung cho checkpoint. Chủ lab phải xác nhận cấu hình phù hợp bộ
  ảnh được phép dùng; đây không phải tuyên bố yêu cầu tối thiểu chính thức của OS.
- **Hiện chưa đủ tài nguyên để khởi tạo**: 17,14 GiB trống không đáp ứng ngân
  sách trên. Người dùng cần bố trí dung lượng, không tự dọn đĩa hoặc tạo VM.
- Không chạy đồng thời Qwen 7B, nhiều Edge, Docker và VM khi RAM gần đầy. Khi
  được cho phép, chia giai đoạn lập kế hoạch/đọc model và thử VM, giải phóng model
  cùng cửa sổ không cần thiết rồi đo lại tài nguyên. Không tự tắt dịch vụ ở lượt này.
- Chủ máy/quản lý lab chuẩn bị quyền Hyper-V, VM/snapshot và credentials cục bộ;
  Codex có thể nối code/test trên nhánh được giao và chạy đúng ca sau khi đủ quyền.

Lệnh đọc lại, không thực thi VM:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/preflight_ac11_windows_vm.py --config configs/lab.hyperv.example.json
.\.venv\Scripts\python.exe -m pytest -q tests/test_ac11_vmware_winrm_preflight.py tests/test_hyperv_checkpoint_identity.py tests/test_winrm_optional_boundaries.py tests/test_development_lab.py
```

Giữ [hồ sơ preflight lịch sử](AC11_PREFLIGHT_1211.md) và [checklist](../ACCEPTANCE.md)
nguyên vẹn. AC03, AC06, AC13, SoA đợt chính và hồ sơ A.8.8 REWORK không được gỡ
chặn bằng kết quả cập nhật một gói.
