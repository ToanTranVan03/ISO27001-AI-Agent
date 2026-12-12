# AC11 · nghiệm thu điều kiện VM ngày 11/12/2026

## Kiểm tra chỉ đọc bổ sung · 12/12/2026 · nền a8a179c

Windows10 Pro, phiên bản10.0.19045. Cmdlet Hyper-V `Get-VM` có sẵn nhưng
truy vấn VM bị từ chối theo authorization policy. Không phát hiện `vmrun` hoặc
`VBoxManage` trong PATH; điều này không chứng minh chắc chắn phần mềm không
cài ở nơi khác. Thuộc tính firmware virtualization không trả dữ liệu đủ để
kết luận, không suy Hyper-V/WSL đang có thành một VM Windows được phép thử.
Preflight cấu hình VMware mẫu trả BLOCKED, enabled=false, connected=false,
executed=false; log tại `work/ac11-final-readonly.json`. Không nâng quyền hoặc
thay cấu hình host. Lần đọc CIM thường bị sandbox từ chối; lượt công cụ được
phép đọc hệ thống lấy được OS, nhưng quyền Hyper-V vẫn bị từ chối.

Phương án ít thêm phần mềm nhất là tận dụng Hyper-V đã có **nếu chủ máy cấp
quyền và có Windows VM cô lập hợp lệ**. Cần VM/snapshot, allowlist, tài khoản
thử, phiếu duyệt thao tác và phục hồi. Ưu tiên thay đổi screen-lock timeout nhỏ
theo adapter hiện có, không vá OS chỉ để đạt AC11. Nếu không có VM/giấy phép,
không tự tải ảnh Windows hoặc cài hypervisor khác. Codex đã có preflight,
schema/gate/script đọc–đổi–đọc lại; chỉ thực thi khi đầu vào quyền được bàn giao.
AC11 giữ BLOCKED; không thể khép lại chỉ bằng phần mềm trong repo.

Tác giả: Codex. SHA kiểm tra `e34e0063bac025cffaec7da66880d01792eb9300`. [Kết quả máy đọc được đã lọc thông tin riêng](defense/ac11-preflight-1211.json). Trạng thái **BLOCKED → BLOCKED**; không có thao tác ghi VM hoặc thay đổi host.

## Điều kiện gốc và phương án thay thế có căn cứ

[Đặc tả v1.0, mục 16, AC11](../CODEX_BUILD_SPEC.md#16-final-acceptance-checklist-and-traceability): “At least one actual authorized VM/AD/GPO change”; minh chứng gồm LAB trước–sau, operator approval và recovery plan. Đây là đặc tả kỹ thuật đang có trong repo; chưa tìm thấy đề bài môn học riêng có phê duyệt để gọi nó là nguyên văn tài liệu môn học.

[Mục 11.2](../CODEX_BUILD_SPEC.md#112-minimum-real-actions) và Phase 12 cho phép dùng thay đổi khóa màn hình hoặc disable/re-enable **đúng tài khoản AD thử** đã được duyệt. Vá OS không bắt buộc là thao tác của AC11. Phương án khác vẫn đòi VM/đích thật, snapshot/phục hồi, quyền và phê duyệt cụ thể; không thay bằng cập nhật ứng dụng Docker hoặc fixture mô phỏng.

Thoại 045 nói cần có hành động và so trước–sau (bản chép cục bộ khoảng 03:46–03:49, 06:07–06:19). Bản này không chỉ định tên VM hoặc tự cấp quyền thay đổi host. Góp ý “thiết bị/hệ điều hành” và tên model chưa rõ tiếp tục để chưa xác nhận; [bảng nguồn góp ý](RA_SOAT_GOP_Y_VA_DEMO_1202.md#nguồn-và-cách-hiểu) phân biệt lời thầy, ví dụ và prompt triển khai.

## Phép kiểm thực sự đã chạy

| Bước | Quan sát | Kết luận phạm vi |
| --- | --- | --- |
| Preflight VMware/WinRM bằng cấu hình mẫu | Exit 2, BLOCKED, connected=false, executed=false; cấu hình tắt, không có vmrun, thiếu thông tin WinRM và snapshot chưa xác minh. | File có tên snapshot/phiếu mẫu không phải snapshot hoặc phê duyệt thật. |
| Preflight cấu hình lab chung | Exit 2, BLOCKED; cấu hình tắt, chưa có đích WinRM/snapshot dùng được. | Không có allowlist hoạt động để chọn đích. |
| Đọc Hyper-V hiện tại | Có cmdlet và dịch vụ vmms đang chạy, nhưng Get-VM bị từ chối phân quyền trong ngữ cảnh tool require_escalated. Không dùng UAC/RunAs. | Không xác minh được VM/snapshot hay quyền tạo VM. Tool escalation không cấp quyền quản trị Hyper-V của Windows. |
| Tìm VM hiện có | Không tìm thấy đích dùng được trong các thư mục VM thông dụng đã kiểm. | Không tuyên bố đã quét mọi vị trí trên máy. Không tự tạo VM hoặc cài hypervisor. |
| Hồi quy bộ chặn | 10/10 bài, 1,06 giây. | Đây là test biên dùng adapter thử, không phải thực thi VM thật. |

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/preflight_ac11_windows_vm.py --config configs/lab.vmware-winrm.example.yaml
.\.venv\Scripts\python.exe -X utf8 -m compliance_ai.cli lab-check --config configs/lab.example.yaml --read-only --probe
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_ac11_vmware_winrm_preflight.py tests/test_winrm_optional_boundaries.py
```

Lệnh đầu có mã thoát 2 khi bị chặn, đây là kết quả dự kiến theo hiện trạng. Để đủ AC11 vẫn cần **một VM Windows cô lập có định danh/snapshot xác minh được, quyền truy cập giới hạn, đích allowlist và phiếu duyệt đúng thao tác có phục hồi**. Chưa có các dữ kiện này nên không chạy bước thay đổi, không ghi before/after giả và không tăng số PASS. Log đầy đủ, vị trí VM và thông tin truy cập giữ ngoài Git; bản công khai chỉ giữ trạng thái và hash biên bản nguồn.
