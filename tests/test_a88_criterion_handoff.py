import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile

import pytest

import prepare_a88_criterion_handoff as handoff
from agent_core.a88_criteria import CRITERIA, FAIL, MISSING


REPORT = Path(__file__).resolve().parents[1] / "docs/a8-results/a88-criterion-edge-1201.json"


@pytest.fixture
def returned(tmp_path):
    run, anchors = handoff.read_run(REPORT)
    manifest = handoff.metadata(run, anchors)
    manifest["packet_sha256"] = handoff.digest(manifest)
    scan_source, *patch_sources = manifest["sources"]
    sources = {scan_source: {"raw_probe": {"collection_errors": []}},
               **{name: {"output": "Read-only fixture"} for name in patch_sources}}
    blank = handoff.blank_form(manifest).decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(blank)))
    assert [row["criterion"] for row in rows] == list(CRITERIA)
    assert not any(row[field] for row in rows for field in handoff.ANSWER_FIELDS)
    for row, citation in zip(rows, (f"{scan_source}:$.raw_probe.collection_errors",
                                    f"{patch_sources[0]}:$.output")):
        row.update(reviewer="Fixture test only", conclusion=MISSING, seen_agent_result="no",
                   started_at="2026-12-01T09:00:00+07:00", submitted_at="2026-12-01T09:03:00+07:00",
                   rationale="Dữ liệu kiểm thử cấu trúc phiếu, không dùng làm nhãn thật.", citations=citation)
    return run, manifest, sources, tmp_path / "fixture.csv", rows


def save_fixture(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=handoff.FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def test_valid_fixture_keeps_return_and_comparison_denominators(returned):
    run, manifest, sources, path, rows = returned
    save_fixture(path, rows)
    before = path.read_bytes()
    accepted, issues = handoff.validate_return(path, manifest, sources)
    assert not issues and path.read_bytes() == before
    result = handoff.comparison(run, accepted)
    assert (result["valid_labels"], result["matched"], result["match_rate"]) == (2, 2, 1)
    assert result["missing_evidence"] == {
        "correct_missing": 2, "reference_missing": 2, "correct_missing_rate": 1,
        "false_missing": 0, "reference_sufficient": 0, "false_missing_rate": None,
    }
    assert result["timing"]["reviewer_elapsed_seconds"] == 180
    assert result["timing"]["agent_job_seconds"] == pytest.approx(22.961083)
    assert result["timing"]["comparable"] is False
    assert result["control_comparison"] is None
    empty = handoff.comparison(run, {})
    assert empty["match_rate"] is None
    assert empty["missing_evidence"]["correct_missing"] is None
    assert empty["missing_evidence"]["false_missing"] is None
    assert empty["timing"]["reviewer_elapsed_seconds"] is None


@pytest.mark.parametrize("field,value", [
    ("packet_sha256", "0" * 64),
    ("rubric_sha256", "0" * 64),
    ("run_id", "032917c6-262d-4d02-af28-88ed8adfa387"),
    ("seen_agent_result", "yes"),
    ("citations", "outside.json:$.output"),
    ("rationale", ""),
])
def test_wrong_return_row_is_excluded(returned, field, value):
    run, manifest, sources, path, rows = returned
    rows[0][field] = value
    save_fixture(path, rows)
    labels, issues = handoff.validate_return(path, manifest, sources)
    assert list(labels) == [CRITERIA[1]] and list(issues) == [CRITERIA[0]]
    assert handoff.comparison(run, labels)["valid_labels"] == 1


def test_difference_contains_both_bases(returned):
    run, manifest, sources, path, rows = returned
    rows[1]["conclusion"] = FAIL
    rows[0]["citations"] += ".nonexistent_field"
    save_fixture(path, rows)
    labels, issues = handoff.validate_return(path, manifest, sources)
    assert "không tồn tại" in issues[CRITERIA[0]]
    result = handoff.comparison(run, labels)
    assert (result["valid_labels"], result["matched"], result["match_rate"]) == (1, 0, 0)
    assert result["missing_evidence"] == {
        "correct_missing": 0, "reference_missing": 0, "correct_missing_rate": None,
        "false_missing": 1, "reference_sufficient": 1, "false_missing_rate": 1,
    }
    difference = result["rows"][1]
    assert difference["match"] is False and difference["reviewer_citations"] == rows[1]["citations"]
    assert difference["agent_sources"] and difference["rubric_requirement"]


def test_reviewer_wall_clock_does_not_sum_overlapping_intervals(returned):
    run, manifest, sources, path, rows = returned
    rows[1].update(started_at="2026-12-01T02:01:00+00:00",
                   submitted_at="2026-12-01T02:04:00+00:00")
    save_fixture(path, rows)
    labels, issues = handoff.validate_return(path, manifest, sources)
    assert not issues
    result = handoff.comparison(run, labels)
    assert [row["reviewer_elapsed_seconds"] for row in result["rows"]] == [180, 180]
    assert result["timing"]["reviewer_elapsed_seconds"] == 240


def test_zip_with_extra_trace_is_rejected(tmp_path):
    path = tmp_path / "leaked.zip"
    with ZipFile(path, "x") as archive:
        archive.writestr("trace.json", "{}")
    with pytest.raises(ValueError, match="Danh sách tệp"):
        handoff.open_packet(path, REPORT)


def test_trial_counts_disagreement_without_promoting_to_expert(returned):
    run,manifest,sources,path,rows=returned
    rows[1]['conclusion']=FAIL
    for row in rows:row['reviewer']='Điều phối — dữ liệu thử'
    save_fixture(path,rows);before=path.read_bytes()
    result=handoff.checked_return(run,manifest,sources,path,test_data=True)
    assert (result['structurally_valid'],result['test_labels'],result['expert_labels'])==(2,2,0)
    assert (result['comparison']['valid_labels'],result['comparison']['matched'])==(2,1)
    assert result['expert_match_rate'] is None
    assert result['reviewer_confirmed'] is False and path.read_bytes()==before
    pending=handoff.checked_return(run,manifest,sources,path)
    assert pending['comparison']['valid_labels']==0 and pending['expert_labels']==0
    with pytest.raises(ValueError,match='phiếu thử/AI'):
        handoff.checked_return(run,manifest,sources,path,confirmed=True)


def test_confirmed_human_uses_both_labels_even_when_one_differs(returned):
    run,manifest,sources,path,rows=returned
    for row in rows:row['reviewer']='Independent reviewer'
    rows[1]['conclusion']=FAIL
    save_fixture(path,rows)
    result=handoff.checked_return(run,manifest,sources,path,confirmed=True)
    assert (result['expert_labels'],result['test_labels'],result['comparison']['matched'])==(2,0,1)
    assert result['expert_match_rate']==0.5


def test_output_keeps_exact_source_bytes_and_openable_disputed_fields(returned,tmp_path):
    run,manifest,sources,path,rows=returned
    rows[1]['conclusion']=FAIL
    rows[1]['rationale']='Dữ liệu thử: <script>alert(1)</script> cần đọc nguồn.'
    save_fixture(path,rows)
    raw={name:json.dumps(value).encode() for name,value in sources.items()}
    manifest['sources']={name:handoff.sha256(value) for name,value in raw.items()}
    packet=tmp_path/'packet.zip'
    with ZipFile(packet,'w') as z:
        for name,value in raw.items():z.writestr(name,value)
        z.writestr(handoff.RUBRIC,b'Test rubric only')
    result={'packet_sha256':manifest['packet_sha256'],**handoff.checked_return(run,manifest,sources,path,test_data=True)}
    output=tmp_path/'result.json'
    handoff.write_comparison_output(output,packet,REPORT,manifest,sources,result)
    loaded=json.loads(output.read_text(encoding='utf-8'))
    assert loaded['comparison']['valid_labels']==2 and loaded['comparison']['matched']==1
    for name,value in raw.items():assert (tmp_path/loaded['source_files'][name]).read_bytes()==value
    assert (tmp_path/loaded['source_files']['agent-report.json']).read_bytes()==REPORT.read_bytes()
    page=output.with_suffix('.html').read_text(encoding='utf-8')
    assert 'DỮ LIỆU THỬ' in page and 'Bất đồng' in page and 'Mở các trường được viện dẫn' in page
    assert '<script>' not in page and '&lt;script&gt;' in page
    # Reopening the same report is safe; another return cannot overwrite it.
    handoff.write_comparison_output(output,packet,REPORT,manifest,sources,result)
    before=output.read_bytes()
    with pytest.raises(ValueError,match='chọn tên đầu ra mới'):
        handoff.write_comparison_output(output,packet,REPORT,manifest,sources,{**result,'returned_sha256':'0'*64})
    assert output.read_bytes()==before


def test_future_time_rejects_only_invalid_criterion(returned):
    _, manifest, sources, path, rows = returned
    rows[0]["submitted_at"] = "2099-01-01T00:00:00+07:00"
    save_fixture(path, rows)
    valid, errors = handoff.validate_return(path, manifest, sources)
    assert set(valid) == {rows[1]["criterion"]}
    assert "submitted_at" in errors[rows[0]["criterion"]]
