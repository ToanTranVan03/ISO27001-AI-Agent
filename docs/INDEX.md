# Mục lục tài liệu

## Tài liệu chính

- [Trạng thái và cổng nghiệm thu](IMPLEMENTATION_STATUS.md)
- [Ma trận 56 control](MA_TRAN_56_CONTROL.md) · [định nghĩa rubric hồ sơ](CONTROL_RECORD_RULES_56.md)
- [Đối chiếu nhiều nguồn ReAct](REACT_MULTITOOL_1223.md) · [báo cáo thực nghiệm](EXPERIMENT.md)
- [Checklist AC01–AC15](ACCEPTANCE.md) · [bàn giao bảo vệ](CHOT_BAO_VE_A88_A819_A816.md)
- [CLI chấm mù](HUONG_DAN_CLI_CHAM_MU.md)
- [Đối chiếu A.8.8 cùng tài sản](DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md) · [kiểm kê A.8.19](DOI_CHIEU_KIEM_KE_DEBIAN_A819.md) · [trạng thái Lynis](DOI_CHIEU_LYNIS_LAB_A8.md)
- [Báo cáo ABC](archive/ABC_NGHIEM_THU_NGHIEP_VU_1220.md) · [bàn giao ABC](archive/ABC_BAN_GIAO_CUOI_1220.md) · [tích hợp Khoa](KHOA_TUAN9_TUAN10_TICH_HOP.md)

## Lưu trữ

Tài liệu lịch sử và biên bản đã được chuyển nguyên vẹn sang [`archive/`](archive/). Các liên kết Markdown và đường dẫn được quét trong `tests/` và `scripts/` đã được cập nhật. Tài liệu đặc tả gốc được lưu tại [CODEX_BUILD_SPEC.md](archive/CODEX_BUILD_SPEC.md); `AGENTS.md` vẫn dẫn tới vị trí lưu trữ này.

## Kiểm kê repository

- Có **14** tài liệu Markdown chính ở gốc `docs/`, **150** tài liệu lịch sử/đặc tả trong `docs/archive/`. Không có tệp `.log`, `.out` hoặc `.trace` thừa trong `docs/` tại lần rà này.
- Có **17** script Python ở gốc repo: `benchmark_enterprise_intake.py`, `generate_enterprise_dataset.py`, `import_enterprise_dataset.py`, `prepare_a8_blind_handoff.py`, `prepare_a88_criterion_handoff.py`, `prepare_ac06_handoff.py`, `receive_ac06.py`, `run_a8_candidate_comparator.py`, `run_a8_decision_check.py`, `run_a8_followup.py`, `run_a8_full_replay.py`, `run_a816_trace.py`, `run_a88_criterion_lab.py`, `run_a88_readonly_react.py`, `run_acceptance_checks.py`, `run_agent_cli.py`, `run_isolated_acceptance.py`. Giữ nguyên entry point để không làm gãy CLI. Đã rà **39 hàm** dài hơn 100 dòng; bảng dưới ghi mười hàm dài nhất. Không tách hàm trong đợt dọn tài liệu vì đây là runner/orchestrator hoặc lõi đánh giá có phụ thuộc luồng rộng:

| Dòng hàm | Tệp và hàm | Dòng nguồn |
| ---: | --- | ---: |
| 530 | `run_isolated_acceptance.py` · `main` | 520 |
| 454 | `scripts/build_multitool_handover.py` · `build` | 77 |
| 336 | `src/compliance_ai/benchmark.py` · `run_benchmark` | 203 |
| 225 | `agent_core/graph_builder.py` · `node_evaluate` | 116 |
| 214 | `agent_core/technical_sources.py` · `checks` | 70 |
| 208 | `scripts/audit_benchmark_artifacts.py` · `audit_run` | 46 |
| 199 | `scripts/compare_linux_write_access.py` · `run` | 121 |
| 193 | `scripts/multitool_trial.py` · `run` | 116 |
| 191 | `agent_core/react_trace.py` · `summarize_execution_trace` | 100 |
| 187 | `scripts/compare_collection_strategies.py` · `run` | 91 |

## Bằng chứng phản biện 26/12

- [Biên bản Lynis](DOI_CHIEU_LYNIS_LAB_A8.md)
- [Gói chấm mù A.8 mở rộng](a8-validation-artifacts/goi-cham-chuyen-gia-a8/goi-cham-chuyen-gia-a8-v2.zip) · [hướng dẫn](a8-validation-artifacts/goi-cham-chuyen-gia-a8/HUONG-DAN-CHAM.md) · [máy tính đồng thuận](a8-validation-artifacts/goi-cham-chuyen-gia-a8/tinh_dong_thuan.py)
- [Kết quả ReAct ca khó](a8-validation-artifacts/react-hard/run-003/summary.json) · [trace VERIFY → reconsider](a8-validation-artifacts/react-hard/run-003/verify-demo-trace.json)

