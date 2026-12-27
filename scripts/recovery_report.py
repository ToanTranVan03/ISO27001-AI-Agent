"""Publish a compact, escaped record of the measured recovery trial."""

import json
from hashlib import sha256
from html import escape
from pathlib import Path

LABELS = {
    "Compliant": "Đạt",
    "Partially Compliant": "Đạt một phần",
    "Insufficient Evidence": "Thiếu bằng chứng",
}
METHODS = {
    "FIXED_READERS_VERIFY": "Đọc một lần",
    "RULE_RETRY_VERIFY": "Quy tắc đọc lại",
    "REACT_RECOLLECT_VERIFY": "ReAct và VERIFY",
}


def export(folder, output):
    raw = (folder / "locked.json").read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != (folder / "locked.sha256").read_text().strip():
        raise ValueError("Invalid manifest")
    manifest = json.loads(raw)
    cases = {r["case_id"]: r for r in manifest["cases"]}
    rows = json.loads((folder / "results.json").read_bytes())
    keys = {(cid, method, i) for cid in cases for method in METHODS for i in range(3)}
    if len(rows) != len(keys) or keys != {(r["case_id"], r["method"], r["repeat"]) for r in rows}:
        raise ValueError("Incomplete trial")
    if any(r["expected"] != cases[r["case_id"]]["expected"] for r in rows):
        raise ValueError("Reference mismatch")
    page = [
        """<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nhóm 11 · Khôi phục dữ liệu</title>
<style>body{font:17px/1.6 system-ui;color:#16344a;background:#f4f7fa;max-width:980px;
margin:auto;padding:4vw}h1{line-height:1.16;font-size:clamp(29px,4vw,44px)}
section,details{padding:16px 20px;background:white;border:1px solid #cfdee5;
border-radius:12px;margin:12px 0;overflow:auto}summary{cursor:pointer}
summary,b{color:#08665f;font-weight:650}table{border-collapse:collapse;width:100%;
text-align:left;font-size:15px}th,td{border-bottom:1px solid #dce6ec;padding:10px}
p{max-width:80ch}small{overflow-wrap:anywhere}tr.miss{background:#fff0df}</style>
<b>NHÓM 11　 /　 A.8.13　 /　 DỮ LIỆU MÔ PHỎNG</b>
<h1>Khi tệp khôi phục chưa đến, agent làm gì?</h1>
<p>Đồ thị so số nguồn đã đọc với chỉ mục. Nếu công cụ trả thiếu tệp và đã thử hết
các nguồn khả dụng, VERIFY kiểm tra hồ sơ trước khi Qwen quyết định có đọc lại.
Đồ thị chỉ đánh giá lại khi có bằng chứng mới.</p>
<section><table><tr><th>Phương pháp</th><th>Khớp</th><th>Giây trung bình</th>
<th>Đọc sau VERIFY</th><th>Đánh giá lại</th></tr>"""
    ]
    for method, title in METHODS.items():
        group = [r for r in rows if r["method"] == method]
        correct = sum(not r["error"] and r["actual"] == r["expected"] for r in group)
        seconds = sum(r["seconds"] for r in group) / len(group)
        reads = again = 0
        for r in group:
            started = False
            for event in r["trace"]:
                if event.startswith("REACT RESUME "):
                    kind = json.loads(event.removeprefix("REACT RESUME "))["event"]
                    started |= kind == "started"
                    again += kind == "reevaluate"
                if started and event.startswith("REACT OBSERVE "):
                    reads += 1
        page.append(
            f"<tr><td>{title}</td><td>{correct}/{len(group)}</td><td>{seconds:.4f}</td>"
            f"<td>{reads}</td><td>{again}</td></tr>"
        )
    page.append(
        "</table></section><p>Mỗi hồ sơ chạy ba lần trên từng phương pháp. "
        "Nền cam đánh dấu kết quả lệch đáp án. Mở từng hồ sơ để xem các lần đọc.</p>"
    )
    for cid, case in cases.items():
        status = LABELS[case["expected"]]
        page.append(
            f"<details><summary>{escape(cid)} · Kỳ vọng {status}</summary>"
            "<table><tr><th>Lần</th><th>Cách đọc</th><th>Số tệp mới mỗi lần</th>"
            "<th>Kết quả từng lần VERIFY</th><th>Giây</th></tr>"
        )
        for r in rows:
            if r["case_id"] != cid:
                continue
            counts = " → ".join(str(len(o["evidence_ids"])) for o in r["observations"])
            checks = " → ".join(LABELS.get(v["after"], "Khác") for v in r["verifications"])
            css = "miss" if r["error"] or r["actual"] != r["expected"] else "ok"
            page.append(
                f"<tr class='{css}'><td>{r['repeat'] + 1}</td><td>{METHODS[r['method']]}</td>"
                f"<td>{counts}</td><td>{checks or 'Lỗi'}</td><td>{r['seconds']:.4f}</td></tr>"
            )
        page.append("</table></details>")
    page.append(
        f"<p>Chỉ đo trên hồ sơ thử. Một công cụ có nguồn trong mỗi ca. "
        f"Kết quả đo khả năng đọc lại, chưa đánh giá khả năng chọn giữa nhiều công cụ.</p>"
        f"<small>SHA-256 bộ đầu vào · {digest}</small></html>"
    )
    output.write_text("".join(page), encoding="utf8")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.folder, args.output)
