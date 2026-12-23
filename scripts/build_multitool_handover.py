"""Build a local evidence-linked handover without inventing metrics or DB records."""

import argparse
import json
import os
from datetime import datetime
from hashlib import sha256
from html import escape
from pathlib import Path

from scripts.build_experiment_report import render_markdown
from scripts.multitool_trial import METHODS

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def link(path, base):
    return os.path.relpath(Path(path).resolve(), base.resolve()).replace("\\", "/")


def table(headers, rows):
    return "\n".join(
        [
            "| " + " | ".join(headers) + " |",
            "| " + " | ".join("---" for _ in headers) + " |",
            *["| " + " | ".join(str(v).replace("|", "/") for v in row) + " |" for row in rows],
        ]
    )


def render_local_markdown(text):
    """The defense renderer adds one ../ for its own docs/defense location."""
    return render_markdown(text).replace('href="../', 'href="')


def coverage(ui_report, a828_report=None):
    original = load(ROOT / "work/ABC_Acceptance/01_Bao_cao_tong_hop/ket-qua.json")
    catalog = load(ROOT / "docs/56_controls_scope.json")
    by_id = {row["control_id"]: row for row in original["results"]}
    rows = []
    for control in catalog:
        cid = control["control_id"]
        old = by_id[cid]
        path = Path(old["report_file"])
        assert sha256(path.read_bytes()).hexdigest() == old["report_sha256"], cid
        document = load(path)
        history_count = len(document["control_record_report"]["criteria"])
        if cid == "A.6.3":
            document, path = load(ui_report), Path(ui_report)
        if cid == "A.8.28" and a828_report is not None:
            document, path = load(a828_report), Path(a828_report)
        criteria = document["control_record_report"]["criteria"]
        for index, text in enumerate(control["pass_criteria"]):
            available = index < len(criteria)
            rows.append(
                dict(
                    control_id=cid,
                    criterion_index=index + 1,
                    catalog_criterion=text,
                    report_criterion=criteria[index]["description"] if available else None,
                    covered=available,
                    old_covered=index < history_count,
                    observed=criteria[index]["conclusion"] if available else None,
                    report=str(path),
                    sha256=sha256(path.read_bytes()).hexdigest(),
                    scope="Cumulative representative record coverage across runs/versions; not one 56-control ABC v3 campaign or full ISO content",
                )
            )
    assert len(rows) == 113 and len({(r["control_id"], r["criterion_index"]) for r in rows}) == 113
    return rows


def build(output, datasets, ui_folders):
    output.mkdir(parents=True, exist_ok=True)
    summaries, flat, selections = {}, [], []
    for name, folder in datasets:
        folder = Path(folder)
        assert (
            sha256((folder / "locked.json").read_bytes()).hexdigest()
            == (folder / "locked.sha256").read_text().strip()
        )
        summaries[name] = load(folder / "summary.json")
        for row in load(folder / "results.json"):
            decisions = [
                json.loads(e[len("REACT DECISION ") :])
                for e in row["trace"]
                if e.startswith("REACT DECISION ")
            ]
            selected = [d for d in decisions if d.get("outcome") == "selected"]
            flat.append(
                dict(
                    dataset=name,
                    case_id=row["case_id"],
                    method=row["method"],
                    expected=row["expected"],
                    actual=row["actual"],
                    matched=row["actual"] == row["expected"],
                    seconds=row["seconds"],
                    model_calls=len(row["model_calls"]),
                    sources_read=len(set(row["read_ids"])),
                    tool_reads=len(row["observations"]),
                    error=row["error"],
                    initial_options=len(decisions[0].get("allowed_tools", [])) if decisions else 0,
                    valid_selections=sum(
                        d.get("returned_tool") in d.get("allowed_tools", []) for d in selected
                    ),
                    selections=len(selected),
                    raw=str(folder / "results.json"),
                )
            )
            if (
                row["case_id"] in ("T01", "S07", "S09")
                and row["method"] == "REACT_RECOLLECT_VERIFY"
            ):
                target = output / f"{name}-{row['case_id']}-trace.html"
                # Visible decisions and observations only. No hidden model reasoning.
                target.write_text(
                    '<!doctype html><meta charset="utf-8"><title>Trace thực chạy</title><style>body{font:17px Arial;margin:30px}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>'
                    + f"<h1>{escape(name)} · {row['case_id']}</h1><p>Bản lưu thực nghiệm, không phải hồ sơ vận hành.</p>"
                    + "<pre>"
                    + escape(
                        json.dumps(
                            {
                                k: row.get(k)
                                for k in (
                                    "run_id",
                                    "started_at",
                                    "finished_at",
                                    "actual",
                                    "verifications",
                                    "observations",
                                    "trace",
                                )
                            },
                            ensure_ascii=False,
                            indent=2,
                        )
                    )
                    + "</pre>",
                    encoding="utf8",
                )
                selections.append((name, row["case_id"], target))
    ui = []
    for folder in map(Path, ui_folders):
        proof = load(folder / "record-matrix-56.json")
        events = [
            json.loads(line)
            for line in (folder / "record-matrix-ollama.jsonl")
            .read_text(encoding="utf8")
            .splitlines()
        ]
        for row in proof["results"]:
            report_path = folder / (row["case"] + "-report.json")
            report = load(report_path)
            assert (
                report["job_id"] == row["job_id"] and report["evidence_ids"] == row["evidence_ids"]
            )
            start, end = map(datetime.fromisoformat, (report["started_at"], report["finished_at"]))
            actual = [
                e
                for e in events
                if e["status_code"] == 200
                and e["control_id"] == "A.6.3"
                and start <= datetime.fromisoformat(e["recorded_at"]) <= end
            ]
            assert actual and all(e["requested_model"] == "qwen2.5:7b" for e in actual)
            row = dict(row, report=str(report_path), ollama_http_200=len(actual))
            ui.append(row)
            if row["case"] in ("complete", "attendance_only", "attendance_only-supplemented"):
                page = output / (row["case"] + "-edge.html")
                cells = table(
                    ["Nhân viên", "Đào tạo", "Nhận thức", "Kết luận"],
                    [
                        [
                            s["subject_id"],
                            *[r["conclusion"] for r in s["criterion_results"]],
                            s["conclusion"],
                        ]
                        for s in report["control_record_report"]["subjects"]
                    ],
                )
                page.write_text(
                    '<!doctype html><meta charset="utf-8"><style>body{font:17px Arial;margin:30px}td,th{border:1px solid #ccc;padding:7px}pre{white-space:pre-wrap}</style>'
                    + "<h1>Bản lưu báo cáo đã mở trên Edge</h1>"
                    + f"<p>{escape(row['case'])} · {escape(report['conclusion'])} · {row['job_id']}</p>"
                    + f'<a href="{link(report_path, output)}">JSON gốc</a> · <a href="{link(report_path.with_suffix(".pdf"), output)}">PDF</a> · <a href="{link(report_path.with_suffix(".xlsx"), output)}">Excel</a>'
                    + render_markdown(cells)
                    + "<details><summary>Trace gốc và tiêu chí</summary><pre>"
                    + escape(
                        json.dumps(
                            {
                                "audit_trail": report["audit_trail"],
                                "criteria": report["control_record_report"]["criteria"],
                            },
                            ensure_ascii=False,
                            indent=2,
                        )
                    )
                    + "</pre></details>",
                    encoding="utf8",
                )
    complete = next(r["report"] for r in ui if r["case"] == "complete")
    heldout_folder = Path(next(folder for name, folder in datasets if name == "heldout"))
    a828 = next(
        r
        for r in load(heldout_folder / "results.json")
        if r["control_id"] == "A.8.28"
        and r["case_id"] == "T14"
        and r["method"] == "REACT_RECOLLECT_VERIFY"
    )
    original_json = {}
    for source in a828["full_result"]["collected_evidences"]:
        wrapped = json.loads(source["content"])
        if wrapped.get("file", "").endswith(".json"):
            original_json[source["evidence_id"]] = json.loads(wrapped["content"])
    pointers = 0
    for subject in a828["full_result"]["control_record_report"]["subjects"]:
        for criterion in subject["criterion_results"]:
            for field in criterion.get("source_fields", []):
                if field["evidence_id"] not in original_json or "json_pointer" not in field:
                    continue
                value = original_json[field["evidence_id"]]
                for part in field["json_pointer"].split("/")[1:]:
                    part = part.replace("~1", "/").replace("~0", "~")
                    value = value[int(part)] if isinstance(value, list) else value[part]
                assert (
                    sha256(
                        json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
                    ).hexdigest()
                    == field["value_sha256"]
                )
                pointers += 1
    assert pointers > 0
    a828_path = output / "A828-current-graph.json"
    a828_path.write_text(
        json.dumps(
            dict(
                a828["full_result"],
                experimental_run_id=a828["run_id"],
                validated_json_fields=pointers,
            ),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf8",
    )
    matrix = coverage(complete, a828_path)
    metric_rows = []
    for name, summary in summaries.items():
        for method, m in summary["results"].items():
            metric_rows.append(
                [
                    name,
                    method,
                    f"{m['matched']}/{m['total']}",
                    m["errors"],
                    f"{m['macro_f1']:.3f}",
                    f"{m['missing_correct']}/{m['missing_total']}",
                    f"{m['mean_seconds']:.3f}",
                    f"{m['median_seconds']:.3f}",
                    m["model_calls"],
                    m["tool_calls"],
                    m["post_verify_reads"],
                ]
            )
    heldout = [
        r for r in flat if r["dataset"] == "heldout" and r["method"] == "REACT_RECOLLECT_VERIFY"
    ]
    multi = sum(r["initial_options"] > 1 for r in heldout)
    public = dict(
        summaries=summaries,
        ui=ui,
        coverage_old=sum(r["old_covered"] for r in matrix),
        coverage_cumulative=sum(r["covered"] for r in matrix),
        heldout_multitool_cases=multi,
        heldout_cases=len(heldout),
        checklist="11/15 PASS",
        expert_ac06="0/27",
        expert_a88="0/2",
        independent_heldout_scope="New seed/entities, same generator families; not an external dataset",
        metrics=metric_rows,
        observations=flat,
        coverage=matrix,
    )
    (output / "data.json").write_text(
        json.dumps(public, ensure_ascii=False, indent=2), encoding="utf8"
    )
    text = """# Bàn giao tuần 11: nhiều công cụ và nhận thức A.6.3

## 1. Kết luận và phạm vi

Qwen thật chọn công cụ trong LangGraph chính. Reader/rule engine đánh giá hồ sơ;
VERIFY giữ ranh giới thiếu nguồn, tính hợp lệ và viện dẫn. Đây là thực nghiệm trên
dữ liệu tổng hợp, không phải kiểm toán ISO hoặc nhãn chuyên gia.

"""
    text += f"Bộ held-out có {multi}/{len(heldout)} ca được cấp nhiều lựa chọn ban đầu. A.6.3 đã kiểm 10 tình huống/11 lượt Edge trên hai DB thử; mỗi lượt có 50 nhân viên và hai tiêu chí.\n\n"
    text += (
        "## 2. Kết quả thực chạy\n\n"
        + table(
            [
                "Bộ",
                "Cấu hình",
                "Khớp",
                "Lỗi runner",
                "Macro-F1",
                "Thiếu đúng/tổng",
                "TB giây",
                "Trung vị giây",
                "Gọi LLM",
                "Đọc tool",
                "Đọc lại sau VERIFY",
            ],
            metric_rows,
        )
        + "\n\n"
    )
    text += """**Stress S09 có lỗi nhãn thiết kế đã khóa:** dữ liệu cho thấy SDLC Đạt và
pipeline Không đạt, nên rubric tổng hợp thành Đạt một phần. Cả ba phương pháp
đều trả Đạt một phần; nhãn v1 đã khóa lại là Không đạt. Giữ nguyên 8/9 khớp v1
và trace; không quy lỗi này thành Agent sai hoặc thay nhãn để nâng điểm. Macro-F1
stress chỉ là phép tính so với v1 có lỗi, không phải ước lượng độ đúng hợp lệ.

**Không ghi nhận đọc sau VERIFY trong các lượt mới**, kể cả hai gợi ý nhẹ và
stress S07 có hướng dẫn dừng sớm. Qwen vẫn đọc các nhóm trước VERIFY. Không
chạy lặp chọn kết quả đẹp, không dựng trace thay model. Cặp ReAct lịch sử vẫn
là bằng chứng riêng, khác bộ dữ liệu/SHA; hồi quy kiểm đường quay lại không
thay được một lượt Qwen mới thực sự đi qua đường đó.

"""
    text += """## 3. Cách đọc so sánh

FIXED_READERS_VERIFY đọc cố định các nhóm có nguồn rồi dùng cùng reader/VERIFY.
REACT_ONE_PASS_VERIFY dùng Qwen chọn đọc/dừng và giữ VERIFY, không thu lại.
REACT_RECOLLECT_VERIFY dùng graph ứng dụng, có thể thu thêm khi VERIFY yêu cầu.
Không tắt cổng an toàn. Workflow tuyến tính và đọc cố định trùng phép xử lý ở bộ
này nên gộp một cấu hình, không đổi tên/ý nghĩa benchmark M1–M4 lịch sử.

Lượt đầu và phát lại dùng cùng snapshot; bản phát lại còn sửa assertion của runner
(mã T12 trùng chuỗi giờ T12:00), và câu mục tiêu được rút gọn nhẹ. Không coi đây
là ablation chỉ thay một dòng VERIFY. Giữ lỗi và phản hồi đầu tiên trong JSON.
Ba ca fault lúc đầu không đi vào reader dự kiến vì lỗi định tuyến JSON lồng nhau.
Không dùng thay đổi này để tuyên bố Qwen đã tăng độ chính xác suy luận.

Bộ held-out khóa trước, dùng seed/nhân viên/tài sản mới nhưng cùng họ bộ sinh;
không dùng nó để sửa thuật toán. Mỗi ca chạy một lần mỗi cấu hình. Máy 16 GB và
ổ D hạn chế; chưa đánh giá biến thiên bằng ba lần lặp. Các biến thể stress, nhất
là cặp đổi thứ tự cùng snapshot, không cộng vào mẫu số 20 ca độc lập.

## 4. Công thức và giới hạn số đo

Khớp = số kết luận bằng nhãn thiết kế / tổng lượt, giữ cả lỗi trong mẫu số.
Với mỗi nhãn: precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN).
Mẫu số 0 là N/A; Macro-F1 là trung bình F1 trên các nhãn có mẫu/sai số xác định.
Nhận thiếu = số dự đoán Chưa đủ bằng chứng trong các ca thiết kế thiếu / số ca đó.
Số đọc là số sự kiện OBSERVE; lỗi/rỗng vẫn tiêu ngân sách. Số nguồn là số ID
thực thu duy nhất. Số lần thu sau VERIFY lấy sự kiện reevaluate, không suy từ
việc có trace. Gọi LLM đếm cả chọn công cụ và phân loại nếu có, giữ lỗi provider.

Lựa chọn hợp lệ là tool nằm trong registry được cấp; không đồng nghĩa đã chọn
nguồn tốt nhất. Độ phủ nguồn so ID thực đọc với tập nguồn khóa trước. Bộ stress
có nguồn không liên quan nên không gọi độ phủ toàn bộ ID là chất lượng tối ưu.
Thời gian benchmark từ bắt đầu thu đến EVALUATE/VERIFY/báo cáo, gồm LLM,
không gồm upload, xuất PDF/Excel, Docker probe hoặc thao tác người dùng. Reader
là port bộ nhớ cô lập, fault được chèn có kiểm soát; không phải lỗi mạng thật.
Chi phí tiền không đo được: N/A. Token/duration Ollama nằm trong phản hồi gốc.

## 5. Lỗi đã sửa

1. Định tuyến chỉ theo evidence_type khiến nguồn khác vai trò gom một bucket.
2. Parser bảng làm mất envelope export JSON lồng nhau; giữ cấu trúc JSON khi
   không phải bảng phẳng, không dựa mã ca hoặc tên tệp.
3. Reader lỗi/thiếu vẫn bị loại ngay; cho Qwen quyền thử lại tối đa một lần,
   trong tổng 3 lần đọc/35 giây. Trace cũ thiếu status không tự thành lượt lỗi.
4. Phản hồi sau VERIFY chỉ hiểu criterion_report A.8.8; dùng thêm báo cáo hồ sơ
   chung và thông tin thiếu nguồn, không cấp đáp án hoặc công cụ đúng.
5. Điểm nhận thức thiếu/sai không được giữ nhãn Đạt đã đặt trước đó. Điểm chỉ
   được xét khi chính sách khai báo ngưỡng, có nguồn và cùng lần làm bài.
6. CI dùng locator pre quá rộng sau khi thêm panel; thu hẹp vào mục viện dẫn.
7. Runner Edge đổi hash khiến đợt mới chưa được tải; dùng full navigation.

## 6. A.6.3 và độ phủ 113 tiêu chí

Phân biệt tham dự, hoàn thành đào tạo, có bài làm và có kết quả đánh giá. Nhãn
nhận thức ở đây phản ánh hồ sơ gốc và điểm khai báo, không tự chấm ngữ nghĩa.
Ngưỡng 80 là ví dụ chính sách tenant nghiên cứu (§5.5 đặc tả), không phải ISO.
Thiếu nhân viên/phòng ban, sai kỳ, hết hạn, trùng/mâu thuẫn giữ trạng thái cần rà.
Bổ sung đúng CSV theo hash registry rồi đánh giá lại; kết quả trước vẫn được giữ.

"""
    text += f"Đã kiểm hash 56/56 báo cáo ABC gốc: {sum(r['old_covered'] for r in matrix)}/113 dòng có kết quả. Bổ sung A.6.3 mới và A.8.28 trên graph hiện tại (kiểm {pointers} trường JSON theo pointer/hash): độ phủ tích lũy {sum(r['covered'] for r in matrix)}/113 định nghĩa tiêu chí có báo cáo mẫu. **Không phải một đợt ABC v3 chạy lại đủ 56 control, không phải 113/113 Đạt ISO.** Giữ nguyên lỗi viện dẫn SARIF và kết quả lịch sử; ma trận dẫn riêng bản mới.\n\n"
    text += (
        "## 7. Các lượt Edge và bằng chứng\n\n"
        + table(
            ["Ca", "Job", "Kết luận", "HTTP 200", "JSON"],
            [
                [
                    r["case"],
                    r["job_id"],
                    r["actual"],
                    r["ollama_http_200"],
                    f"[Mở]({link(r['report'], output)})",
                ]
                for r in ui
            ],
        )
        + "\n\n"
    )
    text += (
        "## 8. Trace nên mở\n\n"
        + "\n".join(f"- [{name} · {case}]({path.name})" for name, case, path in selections)
        + "\n\n"
    )
    text += (
        "[Ảnh ba reader trên Edge]("
        + link(Path(ui_folders[0]) / "multitool-three-readers.png", output)
        + ") · [Ảnh A.6.3 sau bổ sung]("
        + link(Path(ui_folders[0]) / "attendance_only-reloaded.png", output)
        + ")\n\n"
    )
    text += r"""## 9. Giá trị AI và phần vẫn do luật

Qwen quyết định tên tool/thứ tự đọc hoặc gửi hồ sơ để VERIFY trong danh sách
server cho phép. Các tool đọc kiểm kê, chính sách và kết quả là những tập nguồn
khác nhau; một nguồn chỉ thuộc một nhóm, không nhân bản để tăng số tool.
Ngân sách, quyền, parser, đối chiếu rubric, hash, citation và giới hạn kết luận
do mã xác định. Kết quả ngang baseline không chứng minh ReAct ưu việt; cách
đọc cố định nhanh hơn trên các hồ sơ có cấu trúc này. Bỏ Qwen vẫn chạy được
workflow luật, nhưng không còn quyết định đọc/dừng từ model. Luồng phỏng vấn
ngữ nghĩa có Qwen là thực nghiệm riêng, không lấy số liệu bộ này thay thế.

## 10. Trạng thái bàn giao

Checklist giữ 11/15 PASS; chuyên gia AC06 0/27, A.8.8 0/2. AC03 còn quyền nguồn
chuẩn/rà ánh xạ; AC11 còn VM, snapshot, quyền và phép thử thật. Không thay hồ sơ
zlib1g CLOSED, SoA vận hành, các ZIP khóa hoặc benchmark lịch sử.

Source phần định tuyến, feedback và giao diện đã có hồi quy. A.6.3 qua Edge và
DB. Các kết quả lab/port giả không thành nguồn vận hành hay quyết định chuyên gia.
Nên đóng băng chức năng trong phạm vi đã kiểm, tiếp tục nhận đầu vào thật và
hoàn thiện báo cáo. Chưa tuyên bố toàn đồ án hoàn tất hoặc Agent đúng mọi nguồn.

## 11. Tái lập và video

```powershell
.\.venv\Scripts\python.exe -m scripts.multitool_trial --output work/thu-moi --seed 918472 --repeats 1
$env:ISO_PLAYWRIGHT_CHANNEL = 'msedge'
$env:ISO_AWARENESS_V3_TRIAL = '1'
.\.venv\Scripts\python.exe scripts/check_disposable.py records --headed --real-model qwen2.5:7b --output work/a63-moi
```

Thư mục phải mới, hoặc tiếp tục đúng manifest/code của lượt dở; runner lưu từng
lượt và từ chối tiếp tục khi code/manifest đổi. Cần Docker Desktop, Ollama/Qwen
đã cài và frontend build theo README. DB thử tự dọn; trang này là bản lưu mở
không cần API. Không chứa thông tin đăng nhập.

[Video nhiều công cụ](videos/01-Qwen-Nhieu-Cong-Cu.mp4) ·
[Video A.6.3](videos/02-A63-Bo-Sung-Nhan-Thuc.mp4).
Video có thẻ mở đầu và đoạn dừng hình ghi nhãn để đọc; không dùng để tính độ
trễ hoặc thời lượng diễn tập. Video cũ 7 phút 48 giây giữ nguyên. Lượt mới trên
video nhiều công cụ không có đọc sau VERIFY; không gán hành vi đó nếu chưa thấy.

## 12. Tệp kết quả và số liệu Word/PowerPoint

[Dữ liệu tổng hợp](data.json) · [Excel](outputs/week11/Ket-qua-tuan11.xlsx)
· [Ma trận 113 dòng](coverage.json). Mọi tỷ lệ nêu rõ mẫu số, dữ liệu mô phỏng và
nguồn đáp án thiết kế. Không dùng các tỷ lệ này thay mức đồng ý chuyên gia.
"""
    (output / "coverage.json").write_text(
        json.dumps(matrix, ensure_ascii=False, indent=2), encoding="utf8"
    )
    (output / "Bao-cao.md").write_text(text, encoding="utf8")
    style = "body{font:17px/1.6 Arial;max-width:1250px;margin:auto;padding:28px;color:#17212b}table{border-collapse:collapse;display:block;overflow:auto}td,th{border:1px solid #bbb;padding:8px}th{background:#eee}pre{white-space:pre-wrap;overflow-wrap:anywhere}h2{margin-top:42px}a{color:#1659a0}"
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(summaries)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    for index, method in enumerate(METHODS):
        values = [
            100
            * summaries[name]["results"][method]["matched"]
            / summaries[name]["results"][method]["total"]
            for name in names
        ]
        axes[0].bar(
            [i + (index - 1) * 0.24 for i in range(len(names))], values, width=0.24, label=method
        )
    axes[0].set_xticks(range(len(names)), names)
    axes[0].set_ylim(0, 110)
    axes[0].set_ylabel("Match to locked labels (%)")
    axes[0].set_title("Stress reference includes one known label error")
    axes[0].legend(fontsize=6, loc="lower left")
    latency = [summaries["heldout"]["results"][m]["mean_seconds"] for m in METHODS]
    axes[1].bar(
        ["Fixed", "ReAct one pass", "ReAct recollect"],
        latency,
        color=["#777", "#4b6f96", "#263b50"],
    )
    axes[1].set_ylabel("Mean seconds")
    axes[1].set_title("Held-out: collection through report only")
    fig.tight_layout()
    fig.savefig(output / "so-sanh.png", dpi=150)
    plt.close(fig)
    import re

    nav = []
    for title in re.findall(r"^## (.+)$", text, re.MULTILINE):
        anchor = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        nav.append(f'<a href="#{anchor}">{escape(title)}</a>')
    figures = f'<figure><img src="so-sanh.png" style="max-width:100%" alt="Kết quả và thời gian đo thực tế"></figure>'
    for filename in ("multitool-three-readers.png", "attendance_only-reloaded.png"):
        figures += f'<figure><img src="{link(Path(ui_folders[0]) / filename, output)}" style="max-width:100%" alt="Ảnh Edge từ lượt nghiệm thu thực tế"></figure>'
    (output / "Bao-cao.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Bàn giao tuần 11</title><style>'
        + style
        + "</style><nav>"
        + " · ".join(nav)
        + "</nav>"
        + figures
        + render_local_markdown(text),
        encoding="utf8",
    )
    return public


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--dataset", nargs=2, action="append", required=True, metavar=("NAME", "PATH"))
    p.add_argument("--ui", type=Path, action="append", required=True)
    a = p.parse_args()
    result = build(a.output, a.dataset, a.ui)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "heldout_cases",
                    "heldout_multitool_cases",
                    "coverage_old",
                    "coverage_cumulative",
                )
            },
            ensure_ascii=False,
        )
    )
