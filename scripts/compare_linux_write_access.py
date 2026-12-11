"""Read-only comparison of the existing A.8.19 lab probe and GNU Find.

Runs the application graph with its supported isolated collector/rubric hook.
No DB, action adapter, package installation or filesystem write in the container.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
import subprocess
import time
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import httpx
import ollama

from agent_core import graph_builder
from agent_core.a8_assessment import catalog
from evidence_collectors.a8_live import collect_live

ASSET = "08b11382ce927bf278f4483458986278480291bb6c7f83938b41771c2f11ec03"
IMAGE = "sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db"
CRITERION = "installation_restricted"
PROFILES = ("conforming", "nonconforming")
RUBRIC = {
    "Compliant": (
        "Only installation_restricted: labworker test -w return code 1 on the "
        "measured installation directory means write access is denied."
    ),
    "Non-Compliant": (
        "Only installation_restricted: labworker test -w return code 0 on the "
        "measured installation directory means write access is allowed."
    ),
    "Partially Compliant": (
        "Not used for this single binary property. Other codes, missing stat "
        "or failed reads mean Insufficient Evidence."
    ),
}


def archive(path: Path, value: object) -> str:
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return hashlib.sha256(raw).hexdigest()


def command(*args: str) -> dict:
    started = datetime.now(UTC).isoformat()
    tick = time.monotonic()
    result = subprocess.run(args, capture_output=True, timeout=30, check=False)
    return dict(
        command=list(args),
        returncode=result.returncode,
        stdout=result.stdout.decode("utf-8"),
        stderr=result.stderr.decode("utf-8"),
        started_at=started,
        finished_at=datetime.now(UTC).isoformat(),
        elapsed_seconds=round(time.monotonic() - tick, 6),
    )


def required(*args: str) -> dict:
    result = command(*args)
    if result["returncode"]:
        raise RuntimeError(f"Read failed: {args!r}: {result['stderr']}")
    return result


def reference_status(result: dict, path: str) -> str:
    """Never turn a failed/malformed independent read into a denial."""
    if result["returncode"] or result["stderr"]:
        return "Insufficient Evidence"
    if result["stdout"] == "":
        return "Compliant"
    if result["stdout"] == path + "\n":
        return "Non-Compliant"
    return "Insufficient Evidence"


def comparable(agent: dict, reference: dict, unchanged: bool) -> bool:
    return bool(
        unchanged
        and agent.get("validated_evidence_ids")
        and agent.get("compliance_status") in ("Compliant", "Non-Compliant")
        and reference.get("decision") in ("Compliant", "Non-Compliant")
    )


def protocol() -> dict:
    return dict(
        version="a819-gnu-find-write-access-v1",
        control="A.8.19",
        criterion=CRITERION,
        asset_id=ASSET,
        actor="labworker",
        read_only=True,
        rubric=RUBRIC,
        independent_check_id="GNU_FIND_WRITABLE_MAXDEPTH0",
        check_id_origin="Local mapping ID; not a Lynis/OpenSCAP security test ID",
        paths=[f"/lab/live/{p}/install" for p in PROFILES],
        match_rule=(
            "Same asset, actor, unchanged directory stat and same criterion label; "
            "errors excluded, not passed."
        ),
        scope=(
            "Write permission on two existing lab directories, not approved software "
            "inventory, actual installation, full A.8.19 or A.8.8."
        ),
        reference_manual="https://dyn.manpages.debian.org/bookworm/findutils/find.1.en.html",
    )


def run(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=False)
    # Freeze the equivalence rule before any assessment or independent test.
    policy_hash = archive(output / "frozen-protocol.json", protocol())
    sha = required("git", "rev-parse", "HEAD")["stdout"].strip()
    info = json.loads(required("docker", "inspect", ASSET)["stdout"])[0]
    if (
        info["Id"] != ASSET
        or info["Image"] != IMAGE
        or not info["State"]["Running"]
        or info["HostConfig"]["NetworkMode"] != "none"
    ):
        raise RuntimeError("Asset/image/running/network differs from the authorized lab")
    versions = {
        "find": required("docker", "exec", ASSET, "find", "--version"),
        "shell": required("docker", "exec", ASSET, "dpkg-query", "-W", "dash"),
        "actor": required("docker", "exec", "--user", "labworker", ASSET, "id"),
        "probe_actor": required(
            "docker", "exec", ASSET, "su", "-s", "/bin/sh", "labworker", "-c", "id"
        ),
        "optional_scanners": required(
            "docker",
            "exec",
            ASSET,
            "sh",
            "-c",
            "command -v lynis || true; command -v oscap || true",
        ),
    }
    if versions["actor"]["stdout"] != versions["probe_actor"]["stdout"]:
        raise RuntimeError("Independent and Agent actors have different identities/groups")
    tags = httpx.get("http://127.0.0.1:11434/api/tags", timeout=10).json()["models"]
    model = next(row for row in tags if row["name"] == "qwen2.5:7b")
    metadata = dict(
        runtime_sha=sha,
        asset_id=ASSET,
        image_id=IMAGE,
        versions=versions,
        model={key: model[key] for key in ("name", "digest", "details")},
        protocol_sha256=policy_hash,
        synthetic_lab=True,
        implementation_sha256={
            name: hashlib.sha256(Path(name).read_bytes()).hexdigest()
            for name in (
                "scripts/compare_linux_write_access.py",
                "agent_core/graph_builder.py",
                "evidence_collectors/a8_live.py",
                "lab_a8/live_probe.sh",
            )
        },
    )
    archive(output / "environment.json", metadata)
    os.environ.update(OLLAMA_HOST="http://127.0.0.1:11434", OLLAMA_MODEL="qwen2.5:7b")
    control = next(c for c in catalog("live") if c["control_id"] == "A.8.19")
    cases = []
    real_client = ollama.Client
    for index, profile in enumerate(PROFILES, 1):
        case = f"P{index:02}"
        path = f"/lab/live/{profile}/install"
        before = required("docker", "exec", ASSET, "stat", "-c", "%F %a %u %g %d:%i %Y %Z", path)
        if not before["stdout"].startswith("directory "):
            raise RuntimeError("Expected existing non-symlink directory")
        evidence = collect_live(profile, control)
        if evidence["collection_errors"]:
            raise RuntimeError(f"Agent probe errors: {evidence['collection_errors']}")
        if evidence["asset_id"] != ASSET[:12]:
            raise RuntimeError("Agent probe hostname differs from the registered lab asset")
        fields = {a["artifact"]: a["content"] for a in evidence["artifacts"]}
        # Raw permission values only: neither the expected label nor Find's output
        # enters the model. Do not send the unrelated package inventory.
        source = dict(
            asset_id=ASSET,
            observed_at=fields["observed_at"],
            actor="labworker",
            install_access_rc=fields["install_access_rc"],
            install_stat=fields["install_stat"],
            criterion=CRITERION,
        )
        source_hash = archive(output / f"{case}-agent-source.json", source)
        source_id = "PERM-" + source_hash[:24]
        calls = []

        def record_response(response: httpx.Response) -> None:
            response.read()
            calls.append(
                dict(
                    url=str(response.request.url),
                    http_status=response.status_code,
                    request=json.loads(response.request.content),
                    response=response.json(),
                    received_at=datetime.now(UTC).isoformat(),
                )
            )

        class RecordedClient(real_client):
            def __init__(self, *args, **kwargs):
                kwargs["event_hooks"] = {"response": [record_response]}
                super().__init__(*args, **kwargs)

        def collect(state):
            state["collected_evidences"] = [dict(evidence_id=source_id, content=json.dumps(source))]
            state["audit_trail"].append(
                "COLLECT existing read-only A.8.19 live probe; " + source_id
            )
            return state

        run_id = str(uuid4())
        tick = time.monotonic()
        started = datetime.now(UTC).isoformat()
        # Instrument a real HTTP client; no fabricated response or model fallback.
        ollama.Client = RecordedClient
        try:
            result = graph_builder.build_iso_agent_graph(
                lab_collector=collect, lab_rubric=RUBRIC
            ).invoke(
                dict(
                    control_id="A.8.19",
                    control_name=CRITERION,
                    audit_trail=[],
                    collected_evidences=[],
                    evaluation_criterion=CRITERION,
                )
            )
        finally:
            ollama.Client = real_client
        agent = {
            key: result.get(key)
            for key in (
                "compliance_status",
                "rationale",
                "proposed_evidence_ids",
                "validated_evidence_ids",
                "audit_trail",
            )
        }
        agent.update(
            run_id=run_id,
            source_id=source_id,
            source_sha256=source_hash,
            started_at=started,
            finished_at=datetime.now(UTC).isoformat(),
            elapsed_seconds=round(time.monotonic() - tick, 6),
        )
        archive(output / f"{case}-ollama.json", calls)
        archive(output / f"{case}-agent.json", agent)
        ref = command(
            "docker",
            "exec",
            "--user",
            "labworker",
            ASSET,
            "find",
            path,
            "-maxdepth",
            "0",
            "-writable",
            "-print",
        )
        ref["decision"] = reference_status(ref, path)
        archive(output / f"{case}-find.json", ref)
        after = required("docker", "exec", ASSET, "stat", "-c", "%F %a %u %g %d:%i %Y %Z", path)
        unchanged = before["stdout"] == after["stdout"]
        same = comparable(agent, ref, unchanged)
        row = dict(
            case=case,
            run_id=run_id,
            asset_id=ASSET,
            path=path,
            agent=agent,
            independent=ref,
            stat_before=before,
            stat_after=after,
            unchanged=unchanged,
            comparable=same,
            match=agent["compliance_status"] == ref["decision"] if same else None,
            ollama_http_200=sum(c["http_status"] == 200 for c in calls),
        )
        cases.append(row)
    report = dict(
        **metadata,
        cases=cases,
        comparable_cases=sum(c["comparable"] for c in cases),
        matches=sum(c["match"] is True for c in cases),
        checklist_pass=11,
        expert_a88_valid_labels=0,
        expert_agreement=None,
    )
    archive(output / "comparison.json", report)
    print(
        json.dumps(
            dict(
                output=str(output),
                matches=report["matches"],
                comparable=report["comparable_cases"],
                run_ids=[c["run_id"] for c in cases],
            )
        )
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="New measurement directory or saved directory to render"
    )
    parser.add_argument(
        "--render", type=Path, help="Render existing artifacts only; no Docker/model call"
    )
    args = parser.parse_args()
    if args.render:
        render(args.output, args.render)
    else:
        run(args.output)


def render(folder: Path, output: Path) -> None:
    """Keep original bytes inside the portable page; no checkout line-ending drift."""
    names = ["comparison.json", "environment.json", "frozen-protocol.json"]
    if (folder / "measurement-runner.py").is_file():
        names.append("measurement-runner.py")
    names += [
        f"{case}-{kind}.json"
        for case in ("P01", "P02")
        for kind in ("agent-source", "agent", "find", "ollama")
    ]
    payloads = {}
    for name in names:
        raw = (folder / name).read_bytes()
        payloads[name] = dict(
            sha256=hashlib.sha256(raw).hexdigest(), base64=base64.b64encode(raw).decode()
        )
    report = json.loads((folder / "comparison.json").read_bytes())
    content = [
        '<!doctype html><html lang="vi"><meta charset="utf-8">',
        "<title>Đối chứng quyền ghi Linux · A.8.19</title>",
        "<style>body{font:18px/1.6 system-ui;max-width:1250px;margin:30px auto;padding:20px}"
        "table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:8px}"
        "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef;padding:15px}"
        "code{overflow-wrap:anywhere}a{color:#0064a8}</style>",
        '<a href="../defense/experiment-results.html">Về báo cáo thực nghiệm</a>',
        "<h1>Đối chứng quyền ghi Linux · A.8.19</h1>",
        "<p>Dữ liệu lab, chỉ đọc. Agent dùng probe hiện có, Qwen qua LangGraph chính "
        "với collector/rubric lab giới hạn một tiêu chí; không phải lượt React/ReAct tự chọn "
        "công cụ mới. GNU Find 4.9.0 là công cụ đối chiếu, không phải Lynis/OpenSCAP.</p>",
        f"<p>SHA nền: <code>{report['runtime_sha']}</code>; runner mới được nhận diện bằng "
        "hash trong environment.json. Cùng container <code>" + report["asset_id"] + "</code>, "
        "cùng labworker UID/GID 1000. Qwen2.5:7b, nhiệt độ 0.</p>",
        "<p><b>Khớp "
        + str(report["matches"])
        + "/"
        + str(report["comparable_cases"])
        + "</b> trường hợp so được của <code>installation_restricted</code>. "
        "Bộ tham chiếu khóa trước khi chạy; không có đáp án hoặc kết quả Find trong prompt. "
        "Stat (mode/owner/inode/mtime/ctime) không đổi trước–sau từng cặp phép đọc.</p>",
        "<table><tr><th>Ca / giờ Việt Nam</th><th>Quan sát</th><th>Qwen → sau VERIFY</th>"
        "<th>GNU Find</th><th>Bằng chứng</th></tr>",
    ]
    for row in report["cases"]:
        case = row["case"]
        source = json.loads((folder / f"{case}-agent-source.json").read_bytes())
        calls = json.loads((folder / f"{case}-ollama.json").read_bytes())
        proposed = json.loads(calls[0]["response"]["message"]["content"])["status"]
        labels = {
            "Compliant": "Đạt",
            "Non-Compliant": "Không đạt",
            "Insufficient Evidence": "Chưa đủ bằng chứng",
        }
        measured = (
            datetime.fromisoformat(row["agent"]["started_at"])
            .astimezone(timezone(timedelta(hours=7)))
            .strftime("%d/%m/%Y %H:%M:%S +07:00")
        )
        content.append(
            "<tr><td>"
            + case
            + "<br>"
            + measured
            + "</td><td><code>"
            + html.escape(source["install_stat"])
            + "</code>; test -w rc="
            + source["install_access_rc"]
            + "</td><td>"
            + labels.get(proposed, proposed)
            + " → "
            + labels.get(row["agent"]["compliance_status"], row["agent"]["compliance_status"])
            + "</td><td>"
            + labels.get(row["independent"]["decision"], row["independent"]["decision"])
            + '</td><td><a href="#'
            + case
            + '">Nguồn, phản hồi Qwen và phép đọc Find</a></td></tr>'
        )
    content += [
        "</table><p>Hai chương trình đọc cùng quyền filesystem do kernel quyết định. "
        "Đây là đối chiếu hai cách thu/diễn giải dữ kiện, không phải hai hệ thống kiểm toán "
        "độc lập hoặc bằng chứng cài gói thực sự. Không suy ra danh mục được phép, toàn control "
        "A.8.19, quét định kỳ hoặc vá OS trên VM. Không đổi A.8.8 0/2 nhãn chuyên gia "
        "và checklist 11/15 PASS.</p>",
        "<p>Lynis/oscap không có trên container; không cài hoặc đổi cấu hình. "
        '<a href="https://dyn.manpages.debian.org/bookworm/findutils/find.1.en.html">'
        "Debian Bookworm: GNU Find -writable</a> kiểm quyền của tài khoản thực hiện, "
        "khác với chỉ nhìn mode; không ghi thử tệp.</p>",
    ]
    for name in names:
        item = payloads[name]
        raw = base64.b64decode(item["base64"])
        value = (
            json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
            if name.endswith(".json")
            else raw.decode("utf-8")
        )
        anchor = f' id="{name[:3]}"' if name.endswith("-agent-source.json") else ""
        content.append(
            "<section"
            + anchor
            + "><h2>"
            + name
            + '</h2><a download="'
            + name
            + '" href="data:application/json;base64,'
            + item["base64"]
            + '">Tải JSON gốc</a><p>SHA-256: <code>'
            + item["sha256"]
            + "</code></p>"
            + "<details><summary>Mở nội dung gốc</summary><pre>"
            + html.escape(value)
            + "</pre></details></section>"
        )
    content.append(
        '<script type="application/json" id="archived-files">'
        + json.dumps(payloads).replace("<", "\\u003c")
        + "</script></html>"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(content), encoding="utf-8")


if __name__ == "__main__":
    main()
