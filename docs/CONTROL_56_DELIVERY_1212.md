# Bàn giao luật hồ sơ 56 control · 12/12/2026

**Cập nhật nguồn vật lý:** [13 adapter A.7 theo hồ sơ gốc](PHYSICAL_RAW_SOURCE_1212.md),
39/39 ca thử đi qua mapper, gồm một lượt degraded. Bảng nền dưới đây giữ lịch sử
phạm vi luật hợp đồng; không dùng nhãn đó thay cho phạm vi adapter mới.

**Đợt nguồn nhân sự tiếp theo:** [bảy adapter A.6 còn lại](PEOPLE_RAW_SOURCE_1212.md)
đã có dữ liệu CSV/DOCX gốc và lượt Qwen thực; cùng A.6.3 thành8/8 mã con người có
mapper nguồn theo đối tượng trong phạm vi hồ sơ đã định nghĩa. Tính cả A.7.2 và
A.8.13, có10 mã được bổ sung adapter nguồn riêng sau `9f12b9f`; không tính đây
là đã hoàn tất adapter mới cho46 mã còn lại hoặc xác thực toàn bộ nội dung ISO.

**Bổ sung sau reader `9f12b9f`:** A.6.3 đã đọc XLSX/CSV gốc cho 50 nhân viên;
A.7.2 đọc/ghép quyền và nhật ký theo vùng/thời điểm; A.8.13 đối chiếu bytes bản
sao–khôi phục. Ba chu trình khắc phục có vai trò thử, nguồn mới, đánh giá lại và
SoA đã chạy; xem [A.6.3](A63_RAW_SOURCE_ACCEPTANCE_1212.md) và
[hai ca vận hành thử](OPERATIONAL_SOURCE_LOOPS_1212.md).
[Runner Qwen 56](CONTROL_BATCH_QWEN_1212.md) là kiểm đường chạy hồ sơ cấu trúc:
56 job hoàn tất/52 trace thường/bốn degraded, khớp smoke55/56. Không thay cột
"thiếu để kết luận toàn control" bằng số lượt Qwen hoặc coi53 mã khác đã có
adapter nguồn nghiệp vụ mới.

**Kết quả:** 56/56 mã có profile đối chiếu hồ sơ chạy được trong LangGraph/React; chưa phải 56 control được nghiệm thu toàn nội dung ISO. Bộ luật nghiên cứu so hai tiêu chí trường dữ liệu mỗi mã, tổng 112 phép so. Hồ sơ và chính sách do người dùng cung cấp vẫn cần xác thực/thẩm định.

Nền rà `de89f34`; nền registry `2c7cd98`; tích hợp `53916cb`; runner/CI `2763376`. [Hợp đồng và đường dùng](CONTROL_RECORD_RULES_56.md) · [JSON tổng hợp](control-records-summary-1212.json) · [Registry thực thi](../configs/control_record_rules.json).

## Trước và sau

| Nhóm | Có xử lý riêng ít nhất một phần trước | Profile hồ sơ sau | Trường hợp kỹ thuật đã kiểm | Probe Docker đại diện |
|---|---:|---:|---:|---:|
| A.6 | 8/8 | 8/8 | 56/56 | 0/8 |
| A.7 | 5/14 | 14/14 | 98/98 | 0/14 |
| A.8 | 18/34 | 34/34 | 238/238 | 18/34 |
| Tổng | 31/56 (55,4%) | 56/56 (100% hợp đồng hồ sơ) | 392/392 | 18/56 (32,1%) |

25 mã trước chỉ có luồng tài liệu nay có phép đối chiếu trường nghiệp vụ riêng. Không cộng 25 profile này thành 25 probe mới. 56 mã đều còn giới hạn khi xét toàn bộ nội dung control; không gọi 100% hợp đồng dữ liệu là 100% đề tài hoặc tỷ lệ tuân thủ doanh nghiệp.

Mỗi mã đã kiểm đạt, không đạt, một phần, thiếu, mâu thuẫn, sai đợt và loại trừ bằng quyết định tin cậy. Đó là 7 trường hợp kỹ thuật/mã; nguồn và nhãn mong đợi tổng hợp được khóa trước khi chạy. Không phải bộ đối chiếu chuyên gia.

## Đủ từng mã

Mọi dòng dưới đều có kiểm đơn vị, graph và HTTP/PG cho hồ sơ đạt; ba nhóm có đại diện Edge, tải nguồn, reload, thẩm định thử bằng vai trò khác và xuất SoA. “Có” ở cột probe chỉ là thuộc tính lab đã nghiệm thu trước, không phải toàn control.

| Mã | Tên tiếng Việt (nhóm dịch) | Trước | Hai phép đối chiếu mới | Probe lab | Còn thiếu để kết luận toàn control |
|---|---|---|---|---|
| A.6.1 | Sàng lọc | Chuyên biệt một phần | `screened_at` before `employment_started_at`; `required_screening_roles` subset `reviewed_roles` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.2 | Điều khoản tuyển dụng | Chuyên biệt một phần | `in_scope_employees` subset `contract_signatories`; `required_security_clauses` subset `contract_clause_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.3 | Nhận thức, giáo dục và đào tạo ATTT | Chuyên biệt một phần | `required_learner_ids` subset `completed_learner_ids`; `retest_score` min `training_min_score` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.4 | Quy trình kỷ luật | Chuyên biệt một phần | `published_procedure_version` equal `approved_procedure_version`; `required_recipient_ids` subset `communication_receipt_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.5 | Trách nhiệm sau nghỉ việc/chuyển công tác | Chuyên biệt một phần | `remaining_active_accounts` subset `approved_retention_accounts`; `required_return_asset_ids` subset `receipted_asset_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.6 | Thỏa thuận bảo mật | Chuyên biệt một phần | `in_scope_parties` subset `nda_signatories`; `signed_document_versions` subset `valid_document_versions` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.7 | Làm việc từ xa | Chuyên biệt một phần | `remote_users` subset `approved_remote_users`; `remote_asset_ids` subset `protected_asset_ids` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.6.8 | Báo cáo sự kiện ATTT | Chuyên biệt một phần | `reported_event_ids` subset `received_event_ids`; `response_seconds` max `max_response_seconds` | Không | Nguồn nhân sự hợp lệ; đối chiếu từng người/phiên bản; người đánh giá xác thực |
| A.7.1 | Vành đai an ninh vật lý | Chuyên biệt một phần | `required_zone_ids` subset `inspected_zone_ids`; `required_boundary_points` subset `protected_boundary_points` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.2 | Kiểm soát ra vào | Luồng tài liệu chung | `entry_subject_ids` subset `authorized_subject_ids`; `visitor_event_ids` subset `escorted_visitor_event_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.3 | Bảo vệ văn phòng, phòng và cơ sở | Luồng tài liệu chung | `required_room_ids` subset `inspected_room_ids`; `after_hours_room_ids` subset `secured_room_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.4 | Giám sát an ninh vật lý | Luồng tài liệu chung | `required_monitoring_points` subset `covered_monitoring_points`; `retention_days` min `required_retention_days` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.5 | Bảo vệ trước nguy cơ vật lý và môi trường | Luồng tài liệu chung | `identified_hazard_ids` subset `mitigated_hazard_ids`; `environment_test_at` fresh `inspection_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.6 | Làm việc trong khu vực an toàn | Luồng tài liệu chung | `secure_area_visits` subset `supervised_visits`; `secure_area_worker_ids` subset `briefed_worker_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.7 | Bàn sạch và màn hình sạch | Chuyên biệt một phần | `screen_lock_seconds` max `max_screen_lock_seconds`; `inspected_desk_ids` subset `clear_desk_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.8 | Bố trí và bảo vệ thiết bị | Luồng tài liệu chung | `critical_asset_ids` subset `located_asset_ids`; `exposed_asset_ids` subset `physically_protected_asset_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.9 | An toàn tài sản ngoài cơ sở | Chuyên biệt một phần | `offsite_asset_ids` subset `authorized_offsite_asset_ids`; `offsite_asset_ids` subset `protected_offsite_asset_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.10 | Phương tiện lưu trữ | Chuyên biệt một phần | `observed_media_ids` subset `registered_media_ids`; `transferred_media_ids` subset `custody_receipt_media_ids` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.11 | Tiện ích hỗ trợ | Luồng tài liệu chung | `tested_autonomy_minutes` min `required_autonomy_minutes`; `utility_maintenance_at` fresh `utility_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.12 | An toàn cáp | Luồng tài liệu chung | `required_cable_routes` subset `inspected_cable_routes`; `exposed_cable_routes` subset `protected_cable_routes` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.13 | Bảo trì thiết bị | Luồng tài liệu chung | `due_maintenance_asset_ids` subset `maintained_asset_ids`; `maintenance_completed_at` fresh `maintenance_due_at` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.7.14 | Thải bỏ/tái sử dụng thiết bị an toàn | Chuyên biệt một phần | `disposed_media_ids` subset `sanitization_receipt_media_ids`; `disposed_asset_id` equal `authorized_disposal_asset_id` | Không | Biên bản đúng địa điểm/tài sản/kỳ; quan sát và người xác nhận thực tế |
| A.8.1 | Thiết bị đầu cuối | Chuyên biệt một phần | `in_scope_endpoint_ids` subset `protected_endpoint_ids`; `encryption_required_asset_ids` subset `encrypted_asset_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.2 | Quyền truy cập đặc quyền | Chuyên biệt một phần | `observed_privileged_grants` subset `approved_privileged_grants`; `privilege_review_at` fresh `privilege_review_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.3 | Hạn chế truy cập thông tin | Chuyên biệt một phần | `observed_access_pairs` subset `authorized_access_pairs`; `access_review_at` fresh `access_review_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.4 | Truy cập mã nguồn | Luồng tài liệu chung | `repository_write_subjects` subset `approved_repository_writers`; `required_reviewers` min `policy_min_reviewers` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.5 | Xác thực an toàn | Chuyên biệt một phần | `mfa_required_accounts` subset `mfa_enforced_accounts`; `password_min_length` min `policy_password_min_length` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.6 | Quản lý năng lực tài nguyên | Luồng tài liệu chung | `peak_utilization_percent` max `capacity_limit_percent`; `required_alert_ids` subset `delivered_alert_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.7 | Chống mã độc | Chuyên biệt một phần | `in_scope_endpoint_ids` subset `active_protection_endpoint_ids`; `signature_updated_at` fresh `signature_expiry_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.8 | Quản lý lỗ hổng kỹ thuật | Chuyên biệt một phần | `required_scan_period_ids` subset `completed_scan_period_ids`; `required_patch_ids` subset `verified_installed_patch_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.9 | Quản lý cấu hình | Chuyên biệt một phần | `observed_config_sha256` equal `approved_baseline_sha256`; `observed_change_ids` subset `authorized_change_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.10 | Xóa thông tin | Chuyên biệt một phần | `expired_object_ids` subset `deletion_receipt_object_ids`; `deleted_object_id` equal `retention_scope_object_id` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.11 | Che giấu dữ liệu | Luồng tài liệu chung | `required_sensitive_fields` subset `masked_fields`; `unmasked_reader_ids` subset `authorized_unmasked_reader_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.12 | Ngăn rò rỉ dữ liệu | Chuyên biệt một phần | `prohibited_transfer_ids` subset `blocked_transfer_ids`; `blocked_transfer_ids` subset `audited_transfer_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.13 | Sao lưu | Chuyên biệt một phần | `backup_content_sha256` equal `restored_content_sha256`; `backup_id` equal `restored_backup_id` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.14 | Dự phòng hệ thống xử lý | Luồng tài liệu chung | `measured_recovery_seconds` max `rto_seconds`; `before_failover_data_sha256` equal `after_failover_data_sha256` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.15 | Ghi nhật ký | Chuyên biệt một phần | `emitted_event_ids` subset `received_event_ids`; `sealed_log_sha256` equal `observed_log_sha256` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.16 | Giám sát hoạt động | Chuyên biệt một phần | `expected_detection_ids` subset `detected_event_ids`; `detected_event_ids` subset `triaged_event_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.17 | Đồng bộ đồng hồ | Chuyên biệt một phần | `absolute_clock_offset_ms` max `max_clock_offset_ms`; `configured_time_source` equal `approved_time_source` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.18 | Tiện ích đặc quyền | Luồng tài liệu chung | `observed_privileged_utilities` subset `approved_privileged_utilities`; `utility_executor_ids` subset `approved_executor_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.19 | Cài đặt phần mềm | Chuyên biệt một phần | `installed_package_versions` subset `approved_package_versions`; `installation_actor_ids` subset `approved_installer_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.20 | An ninh mạng | Chuyên biệt một phần | `observed_open_services` subset `approved_open_services`; `prohibited_flow_ids` subset `denied_flow_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.21 | An toàn dịch vụ mạng | Luồng tài liệu chung | `service_configuration_version` equal `approved_service_configuration_version`; `measured_service_recovery_seconds` max `contractual_recovery_seconds` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.22 | Phân tách mạng | Chuyên biệt một phần | `prohibited_zone_flow_ids` subset `denied_zone_flow_ids`; `required_business_flow_ids` subset `successful_business_flow_ids` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.23 | Lọc web | Luồng tài liệu chung | `prohibited_test_domain_ids` subset `blocked_test_domain_ids`; `allowed_test_domain_ids` subset `reachable_test_domain_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.24 | Sử dụng mật mã | Chuyên biệt một phần | `observed_crypto_suites` subset `approved_crypto_suites`; `key_rotated_at` fresh `key_rotation_due_at` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.25 | Vòng đời phát triển an toàn | Luồng tài liệu chung | `required_sdlc_gate_ids` subset `passed_sdlc_gate_ids`; `release_commit` equal `security_gate_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.26 | Yêu cầu an toàn ứng dụng | Luồng tài liệu chung | `required_security_requirement_ids` subset `specified_security_requirement_ids`; `specified_security_requirement_ids` subset `verified_requirement_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.27 | Kiến trúc và nguyên tắc hệ thống an toàn | Luồng tài liệu chung | `identified_threat_ids` subset `mitigated_threat_ids`; `implemented_architecture_version` equal `approved_architecture_version` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.28 | Lập trình an toàn | Luồng tài liệu chung | `unresolved_critical_sast_findings` max `max_critical_sast_findings`; `sast_commit` equal `release_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.29 | Kiểm thử an toàn khi phát triển/nghiệm thu | Luồng tài liệu chung | `required_security_test_ids` subset `executed_security_test_ids`; `tested_build_sha256` equal `accepted_build_sha256` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.30 | Phát triển thuê ngoài | Luồng tài liệu chung | `required_vendor_security_clauses` subset `signed_vendor_clause_ids`; `vendor_delivery_commit` equal `reviewed_delivery_commit` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.31 | Tách môi trường phát triển/kiểm thử/vận hành | Luồng tài liệu chung | `observed_cross_environment_grants` subset `approved_cross_environment_grants`; `prohibited_environment_flow_ids` subset `denied_environment_flow_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.32 | Quản lý thay đổi | Chuyên biệt một phần | `executed_change_sha256` equal `approved_change_sha256`; `rollback_result_sha256` equal `rollback_expected_sha256` | Có, đại diện | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.33 | Thông tin kiểm thử | Luồng tài liệu chung | `test_data_sources` subset `authorized_test_data_sources`; `unmasked_sensitive_record_count` max `max_unmasked_sensitive_records` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |
| A.8.34 | Bảo vệ hệ thống khi kiểm toán | Luồng tài liệu chung | `audit_operation_ids` subset `approved_audit_operation_ids`; `audit_write_operation_ids` subset `approved_audit_write_operation_ids` | Không | Export/đo gốc đúng tài sản, chính sách và thời điểm; phủ các tiêu chí còn lại |

## Phạm vi đã kiểm và giới hạn

- Luật đối chiếu trả từng nhãn, trường, giá trị và nguồn; dữ liệu sai hiệu lực/phạm vi, thiếu hoặc mâu thuẫn không tự thành Không đạt. Không áp dụng cần quyết định từ luồng có quyền. Không lấy trường applicable trong nguồn làm phê duyệt.
- A.6: NDA đã đọc không thay chữ ký; số không tài khoản còn lại cần tập người trong phạm vi. A.7: record_rows giữ địa điểm/tài sản/lần kiểm/người ghi/người xác nhận; phần mềm chưa xác thực việc quan sát ngoài đời.
- 16 A.8 mới nhận hồ sơ có cấu trúc về quyền repo, năng lực, masking, dự phòng, tiện ích, SLA, lọc web, SDLC, yêu cầu, kiến trúc, SAST, test/build, nhà cung cấp, môi trường, dữ liệu thử và kiểm toán. Chưa tự kết nối mọi nhà cung cấp, tự quét mã nguồn, kiểm chứng nội dung masking hoặc thực thi failover chỉ từ các trường tóm tắt.
- 18 probe cũ vẫn có giới hạn: kiểm một thư mục/ứng dụng/tệp không thành toàn firewall, phân vùng mạng hoặc mã hóa đĩa. Không chạy lại thao tác ghi/patch. Hồi quy A.8.8/A.8.19 giữ nguồn và cơ chế duyệt cũ.
- GNU Find 2/2 thuộc A.8.19 / installation_restricted trên thư mục thử, không được tính thêm thành nghiệm thu A.8.3. [Nguồn đối chứng](DOI_CHIEU_QUYEN_GHI_LINUX_1211.md).
- 26 mã MVP, 26 tiêu chí, 20 họ kịch bản và 3 chính sách vẫn được validator chấp nhận. Bốn mã A.5.9/A.5.11/A.5.16/A.5.18 ở ngoài56 giữ evaluator cũ; có hồi quy không bị registry56 chặn.

## Nghiệm thu ứng dụng và dữ liệu vận hành

DB thử giữ 56 nguồn/56 lượt đánh giá; mô hình chọn công cụ giả lập được ghi MOCK_TEST_ONLY. Ba hồ sơ A.6.2, A.7.2, A.8.28 chạy Qwen2.5:7b thật có 9 HTTP 200; kết luận hai trường do luật xác định, không phải phép đo độ đúng ngữ nghĩa của Qwen. Trace, bản nguồn và thẩm định thử cùng mã đợt. Cùng một tài khoản thẩm định thử giữ Chưa đủ bằng chứng cho cả ba hồ sơ theo tiêu chí toàn control; admin thử ghi tính áp dụng và SoA vẫn DRAFT_NOT_APPROVED.

Đợt chính không nhận dữ liệu thử: 19/56 có nguồn ngoài preset, 18/56 đọc được, 37/56 thiếu nguồn; 0 thẩm định hiện hành, 0 quyết định áp dụng. A.6.2 còn bản gốc chưa hợp lệ. zlib1g vẫn chờ xác minh, sáu tham chiếu không tự tạo kết luận. Checklist giữ11/15: AC06/AC13 một phần, AC03/AC11 bị chặn; chuyên gia AC06 0/27 và A.8.8 0/2.

## Chạy lại từ gốc repo

Kết quả cuối trên mã `2763376` cộng tài liệu bàn giao: **1.020 Python đạt**,
8 PostgreSQL bỏ qua ở lệnh mặc định nhưng đã chạy riêng **8/8**; JavaScript **28/28**,
lint/build, Ruff và mypy 38 tệp đạt. CI `2763376` đạt Ubuntu, Windows và integration,
bao gồm lệnh `records` mới. [Mở CI của mã đã kiểm](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/48922875753).
Edge kiểm đủ56 dòng báo cáo, mẫu hồ sơ trống, nguồn đúng hash, reload và SoA có
phạm vi SUPPLIED_RECORD_FIELDS_ONLY. Lượt source sạch cục bộ dùng dependency Python
đã cài; CI cài dependency mới. Cả hai không dùng DB hoặc dữ liệu work cũ làm đầu vào.

Bổ sung sau bàn giao: bộ luật không bỏ qua nguồn khác chưa được diễn giải khi cùng
lượt có hồ sơ có cấu trúc. Giữ Chưa đủ bằng chứng, chỉ mã nguồn cần thẩm định;
kiểm qua graph chính cho ba nhóm. Các lượt dương tính đã lưu trên2763376 chỉ có
nguồn protocol phù hợp nên không đổi kết quả hoặc gán SHA mới cho lượt model cũ.
Sau bổ sung này: **1.024 Python đạt**, 8 PostgreSQL skip ở lệnh mặc định; bốn ca
gate mới gồm một ca bộ luật và ba ca graph. Bộ392 và các phép đo model cũ giữ nguyên.

```powershell
.\.venv\Scripts\python.exe scripts/check_control_record_matrix.py --output work/luat-56-moi
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --output work/luong-56-moi
```

Lệnh đầu không cần DB/model, xuất HTML/JSON/CSV và manifest 392 đầu vào thử. Lệnh sau dùng Docker/Playwright, tạo và dọn PostgreSQL riêng, không cần .env hoặc work cũ. Muốn selector thật cần Ollama/model cục bộ và thêm --real-model qwen2.5:7b. Không nhận các test này làm phiếu chuyên gia. Xem README để cài phụ thuộc trước.

Những phần kỹ thuật tiếp theo cần triển khai khi có đầu vào: reader cho định dạng gốc của từng hệ thống thay tóm tắt trường, đối chiếu liên dòng nhân sự/tài sản/phiên bản, thêm phép đo endpoint phù hợp và kiểm chứng đầy đủ các tiêu chí ngoài hai phép so. Hồ sơ vận hành thật, quan sát vật lý, nguồn ISO có quyền dùng, rà chuyên gia và quyền VM vẫn không thể tạo thay người có thẩm quyền.
