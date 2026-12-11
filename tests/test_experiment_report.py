"""Keep the defense report bound to its source, existing decisions and portable evidence."""

import base64
import hashlib
import json
import re
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from scripts.build_experiment_report import OUTPUT, ROOT, SOURCE, build_page


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.ids = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])
        if "id" in attributes:
            self.ids.add(attributes["id"])


def test_report_html_is_the_same_source_on_windows_and_linux(tmp_path):
    saved = OUTPUT.read_text(encoding="utf8")
    assert saved == build_page()
    crlf = tmp_path / "EXPERIMENT.md"
    crlf.write_bytes(SOURCE.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert build_page(crlf) == saved
    payload = json.loads(re.search(r'id="archived-files">(.*?)</script>', saved, re.S)[1])
    raw = base64.b64decode(payload["EXPERIMENT.md"]["base64"], validate=True)
    assert raw == SOURCE.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == payload["EXPERIMENT.md"]["sha256"]


def test_report_checklist_matches_the_existing_acceptance_decisions():
    def states(text):
        return dict(
            re.findall(r"^\| (AC\d{2}) \| (PASS(?: \([^)]+\))?|BLOCKED|IN_PROGRESS) \|", text, re.M)
        )

    actual = states(SOURCE.read_text(encoding="utf8"))
    expected = states((ROOT / "docs/ACCEPTANCE.md").read_text(encoding="utf8"))
    assert actual == expected
    assert len(actual) == 15
    assert sum(state.startswith("PASS") for state in actual.values()) == 11


def test_report_links_and_evidence_fragments_exist_without_work_folder():
    links = Links(OUTPUT.read_text(encoding="utf8"))
    for href in links.links:
        target = urlsplit(href)
        if target.scheme or not target.path:
            if not target.scheme and target.fragment:
                assert unquote(target.fragment) in links.ids
            continue
        path = (OUTPUT.parent / unquote(target.path)).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), href
        assert not path.is_relative_to(ROOT / "work"), href
        if path.suffix == ".html" and target.fragment:
            assert unquote(target.fragment) in Links(path.read_text(encoding="utf8")).ids


def test_report_keeps_runtime_sha_and_handover_commit_separate():
    text = SOURCE.read_text(encoding="utf8")
    assert "d907ca31e3817b68ddf55f46f1ea52c4bfe2b94b là SHA chạy hai ca ReAct" in text
    assert "a7c3e66 là commit bàn giao minh chứng" in text
    assert "AC06 **0/27**, A.8.8 **0/2**" in text
    for name in ("m4-91211-regression.json", "m4-91216-paired.json"):
        data = json.loads((ROOT / "docs/defense" / name).read_bytes())
        for stage in ("before", "after"):
            assert f"{data[stage]['matches']}/{data[stage]['cases']}" in text


def test_existing_entry_points_route_to_the_canonical_report():
    start = Links((ROOT / "docs/defense/start.html").read_text(encoding="utf8"))
    assert "experiment-results.html" in start.links
    assert "docs/defense/experiment-results.html" in (ROOT / "README.md").read_text(encoding="utf8")
    assert "defense/experiment-results.html" in (
        ROOT / "docs/CHOT_BAO_VE_A88_A819_A816.md"
    ).read_text(encoding="utf8")
