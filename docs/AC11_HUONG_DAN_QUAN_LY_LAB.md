# AC11 · hướng dẫn và biểu mẫu cho quản lý lab

Tài liệu chuẩn bị; **chưa có ca Windows VM thật được nghiệm thu**. Không thực
hiện lệnh thay đổi trên host, không dùng Docker làm bằng chứng VM/AD/GPO.
[Kết quả phần mềm trước VM](AC11_KIEM_THU_TRUOC_VM_1213.md).

**Cập nhật phần mềm v2:** API đã dùng registry phía server và đi xuyên suốt qua
WindowsTransport với WindowsPort giả được tiêm trên DB thử. Đã kiểm12 ca lỗi
trên Edge. Chưa có concrete WinRM/Hyper-V port thật được đăng ký; phải hoàn
thiện bridge hệ điều hành và kiểm trên đúng VM/SID/profile trước khi thực thi.
Không coi thay biến transport sang WINRM là đã có provider; driver lạ bị chặn.

## Điều kiện môi trường

- Một Windows client thử riêng được cấp quyền sử dụng; ưu tiên hypervisor đã
  có, mạng internal/host-only được quản lý lab xác nhận, không domain doanh nghiệp.
- Định danh asset/VM/GUID và user/SID rõ ràng, user thử không phải tài khoản
  quản trị/service cần bảo vệ. Credential giữ ở secure store/env cục bộ; không
  ghi vào biểu mẫu công khai, source, prompt hoặc ảnh.
- Snapshot/checkpoint trước thay đổi phải gắn đúng VM/GUID, có recovery account
  và quyền phục hồi, xác nhận không có workload/dữ liệu thật cần giữ trong VM.
- Chủ lab duyệt đúng thao tác/đích/time window/rollback; tài khoản đề xuất,
  duyệt, thực hiện và xác minh phải theo gate, không mượn danh tính người khác.
- Có concrete adapter đã kiểm cho contract AC11 trước khi cho phép dispatch.
  Bật `LAB_ENABLED` hay điền snapshot không tự cấp quyền thực thi.

## Máy16GB: phương án ít tài nguyên

Lượt khảo sát13/12 trước đây ghi RAM khả dụng0,62GiB, D trống17,14GiB. Đây là số
đo thời điểm, cần đọc lại; **chưa đủ ngân sách dựng VM**. Không tự dọn backup.

Phương án dự kiến: một client,2vCPU/4GiB RAM, ổ VHDX trênD với ngân sách ví dụ
80GiB và chỗ trống checkpoint. Đây là dự toán nghiên cứu, không phải yêu cầu OS
chính thức; chủ lab xác nhận phù hợp image/license. Không chạy đồng thời model7B,
nhiều Edge và VM khi thiếu RAM; chỉ dừng/unload dịch vụ khi chủ máy đồng ý.
Chưa cần Windows Server/AD nhiều máy cho ca timeout đơn. Nếu máy này không đủ,
quản lý lab có thể cấp VM của trường hoặc máy nhóm được phép; cần đúng quyền,
isolation và cấu hình, không tự kết nối máy bên ngoài trong phiên chuẩn bị này.

## A. Đăng ký tài sản thử (chưa điền không phải phê duyệt)

| Trường | Người quản lý điền |
| --- | --- |
| Mã doanh nghiệp/đợt lab riêng | |
| Asset UUID, VM GUID, hypervisor | |
| Tên máy và mạng cô lập | |
| Checkpoint ID, VM ID sở hữu, giờ tạo, cách kiểm | |
| User thử, SID/profile được phép | |
| Quyền dùng image/OS | |
| Chính sách nghiên cứu/version, tiêu chí | |
| Giá trị trước, nguồn/giờ/hash | |
| Giá trị mục tiêu và lý do chỉ siết timeout | |
| Fixed script/catalog version và SHA-256 | |
| Người đề xuất / người duyệt / người thực hiện / verifier | |
| Cửa sổ, expiry, plan hash/version đã rà | |
| Phạm vi phục hồi exact checkpoint và người được duyệt | |
| Người quản lý lab xác nhận quyền và cách liên hệ nội bộ | |

## B. Checklist trước thực thi — bắt buộc người vận hành

- [ ] Xác nhận đủ quyền lab, license, đúng VM/GUID/user/SID, mạng và recovery account.
- [ ] Preflight đọc đúng VM và checkpoint; không dùng tên/chuỗi snapshot làm bằng chứng.
- [ ] Có adapter LAB thật đã được nghiệm thu theo contract, không dùng MockTransport.
- [ ] Đọc fresh baseline từ đúng user/profile, đối chiếu policy/version và secure/active.
- [ ] Chạy WhatIf cố định và rà delta, hash script, immutable plan, expiry.
- [ ] Người duyệt khác người đề xuất/thực hiện lưu quyết định theo đúng phạm vi.
- [ ] Kiểm không có drift trước dispatch; timeout/unknown không được tự chạy lại.
- [ ] Không có credential trong trace, screenshot, PDF/Excel hay log bàn giao.

## C. Xác nhận thực hiện (do tài khoản thực sự thao tác ghi)

| Trường | Ghi nhận thực tế |
| --- | --- |
| Mã plan/action, hash/version, asset/VM/user | |
| Approval actor/time/expiry/scope | |
| Before evidence ID/SHA-256/observed_at | |
| Dry-run result / script hash | |
| Dispatch actor/time, execution key, trạng thái công cụ | |
| New-read evidence ID/hash/time/same VM/user | |
| Giá trị mục tiêu / quan sát; kiểm tác động phiên thử | |
| Pending/error/unknown và cách xử lý | |
| Verifier actor/time/nhận xét/nguồn viện dẫn | |

## D. Xác nhận phục hồi

| Trường | Ghi nhận thực tế |
| --- | --- |
| Phạm vi và approval phục hồi còn hiệu lực | |
| Exact VM/checkpoint, pre-recovery drift check | |
| Actor/time, kết quả handler phục hồi | |
| New-read nguồn/hash/time sau phục hồi | |
| Giá trị sau có khớp baseline trước không | |
| Tình trạng phiên thử, lỗi còn lại và người xác minh | |

Khôi phục không phải thao tác mặc định trên mọi VM. Khi thiếu quyền, checkpoint
không chắc chắn hoặc có dữ liệu mới chưa được duyệt ghi đè: BLOCKED và dừng.

## E. Khi nào AC11 được xét PASS?

Ít nhất một thay đổi **thật và được phép** trên VM/AD/GPO; trước–sau cùng tài sản,
operator approval, phương án phục hồi và nguồn kiểm mới theo đặc tả§11/Phase12/AC11.
Với ca timeout đã chọn, cần kiểm bước phục hồi theo hồ sơ đã duyệt và giữ bằng
chứng tương ứng. Báo cáo React/JSON/PDF/Excel phải truy được actor, VM/checkpoint,
script/plan hash, giờ, nguồn và kết quả; không thay bằng phiếu Codex/mock.

Không yêu cầu vá OS chỉ để đạt AC11. Ca zlib1g/container và ứng dụng mẫu là minh
chứng bổ trợ cho workflow, không thay ca Windows. Chỉ người được phân quyền mới
ghi quyết định chính thức; Codex có thể hỗ trợ thao tác đã duyệt và rà minh chứng.
