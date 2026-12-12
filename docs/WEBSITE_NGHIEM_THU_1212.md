# Giao diện, thống kê và quyền · 12/12/2026

## Thay đổi và đường kiểm

| Trước | Sau | Căn cứ |
| --- | --- | --- |
| Tổng quan chưa tách Không áp dụng; kết quả cũ dễ lẫn với hiện hành | Tám nhóm gồm năm kết luận, chưa đánh giá, đang xử lý và cần đánh giá lại; chỉ dùng thẩm định hiện hành | `overviewSummary.js`, 4 test Node |
| Chỉ lọc nhóm | Tìm mã/tên không phân biệt dấu, lọc trạng thái, số lượng theo đợt API | Edge so tổng bộ đếm với 56 bản ghi API |
| Link nhân viên chỉ nhận EMP-999 | Giữ ID Unicode/chữ/số/_.- tối đa80 ký tự, từ chối đường dẫn | `navigation.test.mjs`; không mở rộng quyền backend |
| Bảng sáu cột làm trang390px rộng627px | Vùng cuộn riêng; đầu trang đo bằng ResizeObserver | 390/768/1366px không tràn trang, ảnh đã mở kiểm |

Lệnh từ gốc, Docker và bộ phụ thuộc dev đã cài:

```powershell
$env:ISO_PLAYWRIGHT_CHANNEL='msedge'
$env:ISO_WEBSITE_SURFACE_TRIAL='1'
.\.venv\Scripts\python.exe run_isolated_acceptance.py --execute --clean-demo --headed --artifact-dir work/ui-moi --output work/ui-moi/final.json
Remove-Item Env:ISO_WEBSITE_SURFACE_TRIAL
.\.venv\Scripts\python.exe scripts/audit_website_surface.py --output work/ui-inventory.json
```

Lượt đạt: `work/website-surface-1212-r5/final.json`; nguồn chi tiết tại
`work/iso_acceptance_a35fee675081/website-surface.json`. Bốn view scope56/a8/company/
dossier lần lượt ghi205/7/57/23 nút đang render trên dữ liệu thử. Đây là **kiểm kê**,
không phải khẳng định đã bấm mọi nút. Static inventory có125 khai báo route trong
backend và51 component JSX; đường khai báo chưa ghép router prefix. Hai lần lỗi
selector của test và ảnh tràn thật được giữ, không đổi thành kết quả đạt.

## Phạm vi vai trò

| Đường vào React | Chức năng / API chính | Vai trò và kiểm sử dụng |
| --- | --- | --- |
| Đăng nhập, góc tài khoản | `App`, `AccountProfile`, `team_api` | Phiên/token, hồ sơ cá nhân; admin quản lý thành viên |
| Tổng quan56 | `Scope56`, `AssessmentOverview`, `ResultExplorer` | Thành viên được gán đợt; chặn đợt không được cấp quyền |
| Tổng quan → yêu cầu/tìm nguồn | `AssessmentRequests`, `EnterpriseSourceSearch` | Tìm và yêu cầu theo đợt; không mở nguồn tenant khác |
| Control → nộp/xem nguồn | `SourceIntake`, `MappingReview`, `enterprise_api` | Nộp bản gốc, preflight, OCR, xác nhận mapping và tải lại |
| Control → Agent/báo cáo | `Scope56`, `AssessmentRunReport`, `/shared-work` API | Công việc/lượt/trace/nguồn, PDF/Excel; chưa đủ điều kiện giữ chặn |
| Tư vấn & khắc phục | `RemediationWorkspace`, `RemediationEvidence`, `remediation_api` | Consultant duyệt; operator thực hiện; verifier khác người làm |
| Control → thẩm định | `ControlCriteriaReview`, `Scope56` | Thẩm định có fingerprint/viện dẫn; nguồn đổi làm cũ kết quả |
| Báo cáo & SoA | `Scope56`, `governance_api` | Quyết định riêng của phụ trách; chỉ admin phê duyệt toàn phạm vi đủ điều kiện |
| Doanh nghiệp | `CompanyInventory`, `ClientManagement` | Doanh nghiệp/đợt, nhân viên/tài sản; quản trị tách quyền đọc |
| Doanh nghiệp → nhân viên thực hiện | `EmployeeWorkflows`, `employee_workflow_api` | Chủ thể nộp phản hồi, đào tạo/retest/NDA/MFA/bàn giao; người khác rà |
| Hồ sơ ISO | `ComplianceDossier`, `FindingContext` | Đánh giá và phát hiện; ngữ cảnh control/nhân viên/mã lượt trong link |
| Thực nghiệm A.8 | `A8ComplianceStudy`, `a8_api` | Chạy/thu/trace/nguồn và bộ luật A.8, không ghi quyết định SoA chính |
| Các màn hình lịch sử | `CompanyInventory`, báo cáo và remediation history | Actor/thời điểm/bản ghi; không suy đây là audit bất biến đã chứng nhận |

Tên component trong bảng là đầu mối đọc mã; inventory JSON liệt kê chính xác
file và125 hàm route đang có. Có tên component không tự chứng minh mọi nút hoặc
mọi tổ hợp vai trò đã chạy; kết quả sáu spec và lượt OCR/mapping/UI được dẫn riêng.

Vai trò toàn cục admin/assessor tách khỏi vai trò đợt consultant/verifier/
business_admin/operator. Hồ sơ nhân viên gắn định danh và quyền trên yêu cầu,
không gọi đó là tài khoản employee toàn cục nếu schema không có.

Lượt mới `work/product-roles-1212/final.json` đạt6/6spec trong3,5phút;
11 tài khoản thử,28 nguồn,5 đánh giá. Có nguồn bị sửa hash làm trạng thái stale,
giữ đánh giá cũ và chặn khởi chạy409. DB thử đã dọn; số bảng chính không đổi.

Bộ `--extended --remediation --governance --clients --employee-workflows` dùng
sáu spec hiện có: nguồn/thẩm định/SoA, phân vai/phê duyệt/thực hiện/xác minh,
quản trị quyết định, doanh nghiệp/phạm vi, phản hồi nhân viên/bàn giao và phiên.
Không suy kiểm thử sáu nhóm thành mọi tổ hợp chức năng/role của website. Các
phiên ghi này chỉ dùng DB dùng một lần, không cấp quyết định cho đợt chính.

Các UI trả lỗi401/403/409/422 và thiếu nguồn/nguồn đổi vẫn do backend quyết định;
đổi màu/nút không thay quyền hoặc kết luận rubric. AC vẫn11/15 theo hồ sơ chuyên
gia/nguồn ISO/VM, không nâng bằng độ phủ nút hay số control trong danh mục.

Kiểm bổ sung `work/website-surface-1212-r6/final.json` đạt50,3giây: đã bấm đủ
56/56 ô control và đối chiếu mã trong hash điều hướng, ngoài bộ lọc/ba kích thước.
Danh sách kết quả chi tiết cũng dùng cùng quy tắc hiện hành với dashboard:
nguồn đổi hiển thị **Nguồn đã đổi · cần đánh giá lại**, không để nhãn Đạt cũ như
kết luận hiện hành. Lịch sử và viện dẫn trước đó vẫn giữ; không chạy56đánh giá mới.
