# Nghiệm thu kết luận theo tiêu chí A.8.8

## Kết quả ngày 01/12/2026

Lượt `a8cb2edc-38c2-4595-94d0-6187422a44f5` chạy trên commit `116eba9` qua **Edge → React → FastAPI → LangGraph → Qwen2.5:7b**. Bấm **Agent đánh giá hồ sơ đã thu**, mở **Mở báo cáo lượt này** và tải JSON theo cùng mã lượt. Đợt PostgreSQL cô lập `iso_acceptance_d5a10aab8d00` đã được dọn sau khi xuất. Runner kiểm số bản ghi chính trước và sau. Đồ thị chạy **22,906 giây**, từ lúc bắt đầu thao tác Edge đến khi tải báo cáo **24,627 giây**.

| Tiêu chí | Kết luận được lưu | Căn cứ đã viện dẫn và phần còn thiếu |
| --- | --- | --- |
| `periodic_vulnerability_scan` | **Chưa đủ bằng chứng** | `WEB-d755782d3355988b69fce1647d8b5abf` là kiểm kê container dùng cảnh báo mô phỏng. Cần chính sách tần suất và hồ sơ các kỳ cùng phạm vi, với nguồn cảnh báo phù hợp. |
| `os_patch_verification` | **Chưa đủ bằng chứng** | `LIVE-A88-06457c490873cf651358` và `LIVE-A88-3ca178f9f7b95d1627ca` là hai phép đọc trực tiếp trên cùng container Debian. Cần hồ sơ đo trước, phê duyệt/thực thi, đo lại trên cùng VM và trạng thái khởi động lại khi liên quan. |

Lần đầu Qwen chọn **Không đạt** cho phép kiểm vá OS. Cổng chặn với `criterion_rubric_mismatch` vì nguồn chỉ cho biết trạng thái container. Lần thứ hai Qwen viện dẫn đúng hai phép đọc và trả **Chưa đủ bằng chứng**. Cả hai phản hồi đều còn trong trace. Đối chiếu lại SHA-256 của ba nguồn với bản gốc và kiểm bản tải JSON khớp với hai dòng hiển thị. [JSON tải từ giao diện](../a8-results/a88-criterion-edge-1201.json)

### Kiểm thử

- **Chạy thật**: một lượt A.8.8 qua Edge, FastAPI, PostgreSQL và Qwen. Đọc hai nguồn LIVE từ Docker và dùng một nguồn kiểm kê đã lưu. Đạt hồi quy A.8.19 trên Edge ở lượt `235a6c2f-38bf-48f5-b576-bf70f41fe736`, với `base-files` khớp danh mục trong phạm vi một phép kiểm gói.
- **Fixture**: cả hai thiếu nguồn, một tiêu chí đạt và một không đạt dẫn đến tuân thủ một phần, nguồn mâu thuẫn, viện dẫn sai tiêu chí/đợt/tài sản, nhãn trái rubric và thử lại có kiểm soát. Báo cáo cấp control từ lượt Edge gốc được dùng để kiểm UI đọc dữ liệu cũ và API có ca hồi quy riêng.
- `python -m pytest -q` đạt **596 test**, 8 test PostgreSQL chuyên biệt bỏ qua vì đợt này không thiết lập ba DSN cho bộ đó. Hai ca nghiệm thu Edge vẫn ghi và đọc báo cáo trên DB PostgreSQL riêng. Frontend lint và build đạt. Build có cảnh báo kích thước bundle.

## Phạm vi

Lượt mới áp dụng rubric nghiên cứu `a88-collab-rubric-v1` cho hai tiêu chí đại diện của A.8.8. LangGraph chuẩn hóa các dữ kiện đã thu, Qwen đề xuất kết luận và danh sách viện dẫn cho từng tiêu chí. Cổng kiểm tra đối chiếu từng đề xuất với nguồn đã đọc, đúng đợt và đúng tài sản. Mỗi lần mô hình trả lời đều có trong trace. Nếu phản hồi vẫn sai sau một lần thử lại, dòng đó chuyển sang **Cần rà thủ công**.

Control tổng hợp theo rubric. Khi một tiêu chí còn thiếu, mâu thuẫn hoặc đang chờ rà, kết quả chung là **Chưa đủ bằng chứng**. Khi đủ căn cứ cho cả hai, 2 tiêu chí đạt là **Tuân thủ**, 1 đạt là **Tuân thủ một phần**, 0 đạt là **Không tuân thủ**.

| Nguồn | Phạm vi sử dụng |
| --- | --- |
| Bản kiểm kê container kèm cảnh báo mô phỏng | Căn cứ giải thích thiếu lịch sử quét và dữ liệu cảnh báo phù hợp. |
| Đo phiên bản gói Debian và đọc nhận diện OS trên container | Căn cứ giải thích vì sao quan sát hiện trạng chưa đủ cho phép kiểm vá trên VM. |
| Nguồn theo giao thức JSON `a88-criterion-evidence-v1` đã qua kiểm tra bản lưu | Cho phép đối chiếu hồ sơ có cấu trúc. Kết quả của hồ sơ vẫn cần người đánh giá thẩm định nguồn gốc và phạm vi. |

Chỉ đợt lab A.8.8 được định danh trong `evidence_collectors/a88_live_reads.py` áp dụng rubric này. Đích mặc định là container Debian đã khóa. Có thể đặt `ISO_A88_CRITERIA_VM_ASSET_ID` trong cấu hình backend cho cùng đợt khi có VM được phép và thu hồ sơ tại VM đó. Khi dùng cấu hình này, công cụ Docker của A.8.8 bị tắt và đồ thị đọc hồ sơ đã thu của đúng VM. Máy chủ kiểm tra quyền vào đợt trước khi trả báo cáo.

### Dữ liệu có cấu trúc

Mỗi tệp JSON gốc được nộp như một nguồn riêng qua luồng tiếp nhận hiện có. Các trường chung là `protocol`, `rubric_version`, `assessment_id`, `asset_id`, `control_id`, `criterion_id` và `role`. Định danh đợt và tài sản phải khớp cấu hình đích. Tệp gốc phải đọc được và khớp SHA-256 trong kho bằng chứng.

- **Quét định kỳ** dùng một `policy` có `scope`, `scanner`, `feed`, `effective_at`, danh sách `due_at` và `period_end`. Mỗi kỳ cần nguồn `history` riêng, khớp phạm vi và công cụ, có `due_at`, `observed_at`, `tool_version`, `feed_version`, `result_reference`, `is_simulated: false` và `outcome`. Kết quả `missed` hoặc `failed` cần có bản ghi xác nhận sau khi kỳ đã đóng. Một kỳ không có bản ghi dẫn đến thiếu bằng chứng.
- **Xác minh bản vá OS** dùng ba tệp `before`, `execution`, `after` của cùng VM, hệ điều hành và mã bản vá. Hồ sơ cần đo trước, phê duyệt có định danh, biên nhận có trạng thái, đo lại có phiên bản gói hoặc OS và trạng thái khởi động lại/tình trạng máy. Có đủ dữ kiện mà đo sau vẫn thiếu bản vá thì tiêu chí không đạt. Thiếu bản ghi hoặc dữ kiện mâu thuẫn thì chưa đủ bằng chứng.

## Cách chạy lại

Dùng PowerShell trong worktree. Giữ PostgreSQL, Docker lab và Ollama `qwen2.5:7b` hoạt động. Runner tạo và dọn cơ sở dữ liệu nghiệm thu riêng. Với worktree mới, cần cài dependency của frontend, build React và cung cấp tệp baseline lab cục bộ đã kiểm SHA-256. Chạy các lệnh sau với môi trường Python của dự án.

```powershell
python -m pytest -q
npm --prefix frontend-react run lint
npm --prefix frontend-react run build
python run_isolated_acceptance.py --execute --a88-react-only --output work/a88-criterion-recheck.json
python run_isolated_acceptance.py --execute --a819-react-only --output work/a819-criterion-regression.json
```

Runner A.8.8 cần cấu hình kết nối PostgreSQL cục bộ và bản gốc `work/a88-container-inventory-initial-2911.json` đã nhập trong đợt lab chỉ định. Hash bản gốc là `8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3`. Dùng một tên tệp đầu ra mới cho mỗi lần chạy.

## Đối chiếu và giới hạn

[Lượt Edge gốc](../a8-results/a88-react-ui-acceptance-2911.json) `032917c6-262d-4d02-af28-88ed8adfa387` chỉ có nhãn cấp control. [Phiếu Codex và bảng đối chiếu cũ](../archive/verification/DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md#đối-chiếu-ai-tham-khảo--codex) ghi **khớp căn cứ 2/2, chưa có cặp nhãn để so trực tiếp**. Mỗi lượt dùng bộ nguồn riêng, nên kết luận đã lưu của Codex không được ghép với lượt mới.

Lượt mới chưa có phiếu chuyên gia hợp lệ. Tỷ lệ khớp chuyên gia để trống và SoA giữ trạng thái dự thảo. Hồ sơ và bộ phiếu của lượt cũ được giữ riêng.
