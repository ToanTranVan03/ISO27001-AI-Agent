from collections import Counter
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from os import getenv
from pathlib import Path
from time import monotonic
from typing import Literal
from urllib.error import URLError
from uuid import UUID, uuid4, uuid5

import psycopg
from psycopg.rows import dict_row
from sqlalchemy.engine import make_url

from compliance_ai.admin import privileged_connection
from compliance_ai.assessments import CaseValue, case_result, research_catalog
from compliance_ai.catalog import Policy
from compliance_ai.provider import Prediction, ollama_predict, ollama_select_reads
from compliance_ai.rules import Status

METHODS = ("M1", "M2", "M3", "M4")
VIOLATIONS = {Status.NON_COMPLIANT, Status.PARTIAL}
Mode = Literal["mock", "llm"]


@dataclass(frozen=True)
class BenchCase:
    id: UUID
    tenant: UUID
    scenario: str
    criterion: str
    document: dict
    facts: dict[str, CaseValue]
    observed_at: datetime
    exclusion: str | None
    employees: int


def load_inputs(split: str, limit: int, max_cases: int) -> list[BenchCase]:
    with privileged_connection() as connection, connection.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            """
            WITH tenants AS (
                SELECT DISTINCT company_id FROM app_data.sim_cases
                WHERE split=%s ORDER BY company_id LIMIT %s
            ), cases AS (
                SELECT c.*, p.document
                FROM app_data.sim_cases c JOIN tenants t USING (company_id)
                JOIN app_data.policy_versions p ON (p.company_id,p.version) =
                    (c.company_id,c.policy_version) WHERE c.split=%s
            )
            SELECT id,company_id AS tenant,scenario_id AS scenario,criterion_id AS criterion,
                document,evidence AS facts,observed_at,exclusion_reason AS exclusion,
                (SELECT count(*) FROM app_data.employees e WHERE e.company_id=cases.company_id)
                    AS employees
            FROM cases ORDER BY tenant,md5(id::text),id
        """,
            (split, limit, split),
        )
        by_tenant: dict[UUID, list[BenchCase]] = {}
        for row in cursor:
            item = BenchCase(**row)
            by_tenant.setdefault(item.tenant, []).append(item)
    required = {item.id: set(item.required_evidence) for item in research_catalog().criteria}
    return [
        case for group in by_tenant.values()
        for case in evidence_sample(group, required, max_cases)
    ]


def evidence_sample(
    group: list[BenchCase], required: dict[str, set[str]], limit: int
) -> list[BenchCase]:
    """Small smoke sets include distinct evidence shapes without reading expected labels."""
    if len(group) <= limit:
        return group
    representatives: dict[str, BenchCase] = {}
    for case in group:
        representatives.setdefault(evidence_shape(case, required[case.criterion]), case)
    selected = list(representatives.values())
    seen = {case.id for case in selected}
    return (selected + [case for case in group if case.id not in seen])[:limit]


def evidence_shape(case: BenchCase, required: set[str]) -> str:
    if case.exclusion:
        return "scope_exclusion"
    if required - case.facts.keys():
        return "missing_fields"
    if any(isinstance(value, list) and len(set(value)) > 1 for value in case.facts.values()):
        return "conflicting_values"
    if any(isinstance(value, int) and value <= 0 for value in case.facts.values()):
        return "false_or_nonpositive_observation"
    return "observed"


def independent_labels(identifiers: list[UUID]) -> dict[UUID, Status]:
    url = getenv("BENCHMARK_EVALUATOR_DATABASE_URL")
    if url:
        parsed = make_url(url).set(drivername="postgresql")
        if parsed.username != "compliance_evaluator":
            raise ValueError("Benchmark evaluator must use the compliance_evaluator role")
    else:
        migration = make_url(getenv("MIGRATION_DATABASE_URL", ""))
        parsed = migration.set(
            drivername="postgresql",
            username="compliance_evaluator",
            password=getenv("EVALUATOR_DB_PASSWORD"),
        )
    with psycopg.connect(parsed.render_as_string(hide_password=False), connect_timeout=4) as db:
        records = db.execute(
            """
            SELECT target_id,expected_status FROM benchmark_private.expected_results
            WHERE target_id = ANY(%s)
        """,
            (identifiers,),
        )
        return {identifier: Status(status) for identifier, status in records}


def lock_reference(identifiers: list[UUID]) -> str:
    return reference_digest(identifiers, independent_labels(identifiers))


def reference_digest(identifiers: list[UUID], labels: dict[UUID, Status]) -> str:
    if set(labels) != set(identifiers):
        raise ValueError("Benchmark labels missing or outside selected snapshots")
    canonical = dumps({str(key): status for key, status in labels.items()}, sort_keys=True)
    return sha256(canonical.encode("utf-8")).hexdigest()


def score_predictions(pairs: list[tuple[Status, Status]]) -> dict[str, object]:
    tp = fp = tn = fn = 0
    matrix: Counter[str] = Counter()
    unknown = correct_missing = false_missing = 0
    applicable = reference_missing = sufficient = excluded_as_missing = 0
    for expected, predicted in pairs:
        matrix[f"{expected}/{predicted}"] += 1
        if expected == Status.NA:
            excluded_as_missing += predicted == Status.UNKNOWN
            continue
        applicable += 1
        unknown += predicted == Status.UNKNOWN
        if expected == Status.UNKNOWN:
            reference_missing += 1
            correct_missing += predicted == Status.UNKNOWN
            continue
        sufficient += 1
        false_missing += predicted == Status.UNKNOWN
        if expected in VIOLATIONS:
            tp += predicted in VIOLATIONS
            fn += predicted not in VIOLATIONS
        elif predicted in VIOLATIONS:
            fp += 1
        else:
            tn += 1

    def div(a: int, b: int) -> float | None:
        return a / b if b else None

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "confusion": dict(matrix),
        "precision": div(tp, tp + fp),
        "recall": div(tp, tp + fn),
        "f1": div(2 * tp, 2 * tp + fp + fn),
        "fpr": div(fp, fp + tn),
        "applicable": applicable,
        "unknown_predictions": unknown,
        "missing_evidence": {
            "correct": correct_missing, "reference_missing": reference_missing,
            "false": false_missing, "reference_sufficient": sufficient,
            "excluded_predicted_missing": excluded_as_missing,
        },
        "coverage": div(applicable - unknown, applicable),
        "action_metrics": None,
    }


def case_sources(case: BenchCase) -> list[dict]:
    return [
        {"id": str(uuid5(case.id, f"{key}/{index}")), "field": key, "value": value}
        for key, values in case.facts.items()
        for index, value in enumerate(values if isinstance(values, list) else [values])
    ]


def mock_prediction(index: int, case: BenchCase, sources: list[dict]) -> Prediction:
    status = (
        Status.NA if case.exclusion else
        Status.UNKNOWN if not sources else
        Status.NON_COMPLIANT if any(item["value"] is False for item in sources) else
        Status.COMPLIANT
    )
    return Prediction(index=index, status=status, evidence_ids=[item["id"] for item in sources])


def run_benchmark(
    mode: Mode,
    split: str,
    limit: int,
    max_cases: int,
    model: str,
    methods: tuple[str, ...],
) -> Path:
    if split not in ("dev", "test") or not 1 <= limit <= 100 or not 1 <= max_cases <= 165:
        raise ValueError("Invalid benchmark scope")
    if mode == "llm" and max_cases > 12:
        raise ValueError("Local model mode supports at most 12 cases per tenant")
    if not methods or not set(methods) <= set(METHODS) or len(set(methods)) != len(methods):
        raise ValueError("Use unique methods M1–M4")
    cases = load_inputs(split, limit, max_cases)
    if not cases:
        raise ValueError("Generate synthetic tenants before benchmarking")
    rubric = research_catalog()
    criteria = {criterion.id: criterion for criterion in rubric.criteria}
    shapes = {
        case.id: evidence_shape(case, set(criteria[case.criterion].required_evidence))
        for case in cases
    }
    selected_ids = [case.id for case in cases]
    reference_sha256 = lock_reference(selected_ids)
    control_names = {control.id: control.title for control in rubric.controls}
    root = Path(getenv("COMPLIANCE_BENCHMARK_OUTPUT", "artifacts/benchmarks")) / str(uuid4())
    root.mkdir(parents=True, exist_ok=False)
    snapshot = dumps(
        [asdict(case) for case in cases], sort_keys=True, ensure_ascii=False, default=str
    )
    (root / "snapshot.json").write_bytes(snapshot.encode("utf-8"))
    rubric_snapshot = rubric.model_dump_json(indent=2)
    (root / "rubric.json").write_bytes(rubric_snapshot.encode("utf-8"))
    commitment = {
        "snapshot_sha256": sha256(snapshot.encode("utf-8")).hexdigest(),
        "rubric_sha256": sha256(rubric_snapshot.encode("utf-8")).hexdigest(),
        "reference_sha256": reference_sha256,
        "dataset_seed": getenv("COMPLIANCE_BENCHMARK_DATASET_SEED") or None,
        "locked_at": datetime.now(UTC).isoformat(),
    }
    (root / "input-lock.json").write_text(dumps(commitment, indent=2), encoding="utf-8")
    failures: list[dict] = []
    traces: list[dict] = []
    predictions: dict[str, dict[UUID, Status]] = {}
    decision_records: list[dict] = []
    tool_records: list[dict] = []
    measurements: dict[str, dict] = {}
    started = monotonic()
    by_tenant: dict[UUID, list[BenchCase]] = {}
    for item in cases:
        by_tenant.setdefault(item.tenant, []).append(item)

    for method in methods:
        method_start = monotonic()
        outputs = predictions[method] = {}
        cited_cases = proposed_citations = valid_citations = 0
        for tenant, group in by_tenant.items():
            proposed: dict[int, Prediction] = {}
            selected: dict[int, str] = {}
            input_sources: dict[int, list[dict]] = {}
            try:
                if method in ("M3", "M4"):
                    if mode == "llm":
                        selections, trace = ollama_select_reads(model, [
                            {"index": index, "criterion": case.criterion,
                             "scope_excluded": bool(case.exclusion)}
                            for index, case in enumerate(group)
                        ])
                        selected = {item.index: item.tool for item in selections.selections}
                        traces.append({"method": method, "tenant": str(tenant),
                                       "phase": "tool_selection", **trace})
                        failures.extend({
                            "method": method, "tenant": str(tenant), "phase": "tool_selection",
                            "case_id": str(group[item["index"]].id), "error": item["error"],
                        } for item in trace.get("case_errors", []))
                    else:
                        selected = {index: "none" if case.exclusion else "read_case_evidence"
                                    for index, case in enumerate(group)}
                for index, case in enumerate(group):
                    if method in ("M1", "M2") or selected.get(index) == "read_case_evidence":
                        input_sources[index] = case_sources(case)
                    else:
                        input_sources[index] = []
                    if method in ("M3", "M4"):
                        tool_records.append({
                            "method": method, "case_id": str(case.id),
                            "tool": selected.get(index),
                            "execution": (
                                "read_completed" if selected.get(index) == "read_case_evidence"
                                else "no_read_selected" if index in selected else "selection_failed"
                            ),
                            "source_ids": [source["id"] for source in input_sources[index]],
                            "action": None, "verification": None,
                        })
                if method != "M1" and mode == "llm":
                    payload: list[dict[str, object]] = []
                    for index, case in enumerate(group):
                        criterion = criteria[case.criterion]
                        payload.append({
                            "index": index,
                            "criteria": criterion.required_evidence,
                            "rubric_reference": {
                                ref: control_names[ref] for ref in criterion.control_ids
                            },
                            "limits": {
                                key: case.document.get(key) for key in criterion.policy_keys
                            },
                            "sources": input_sources[index], "scope_exclusion": case.exclusion,
                        })
                    model_output, trace = ollama_predict(model, payload)
                    proposed = {item.index: item for item in model_output.predictions}
                    traces.append({"method": method, "tenant": str(tenant),
                                   "phase": "classification", **trace})
                    failures.extend({
                        "method": method, "tenant": str(tenant),
                        "case_id": str(group[item["index"]].id), "error": item["error"],
                    } for item in trace.get("case_errors", []))
                elif method != "M1":
                    proposed = {
                        index: mock_prediction(index, case, input_sources[index])
                        for index, case in enumerate(group)
                    }
            except (URLError, ValueError, TimeoutError, KeyError, TypeError) as error:
                failures.append({"method": method, "tenant": str(tenant),
                                 "error": type(error).__name__, "message": str(error)[:300]})

            for index, case in enumerate(group):
                sources = input_sources.get(index, [])
                prediction = proposed.get(index)
                rule_result = None
                if method in ("M1", "M4"):
                    has_read = method == "M1" or selected.get(index) == "read_case_evidence"
                    facts = case.facts if has_read else {}
                    rule_result = case_result(
                        criteria[case.criterion], Policy.model_validate(case.document),
                        case.id, facts, case.observed_at, case.exclusion,
                    )
                possible = {source["id"] for source in sources}
                raw_ids = list(dict.fromkeys(
                    prediction.evidence_ids if prediction else
                    rule_result.evidence_ids if method == "M1" and rule_result else []
                ))
                accepted_ids = [item for item in raw_ids if item in possible]
                result = prediction.status if prediction else Status.UNKNOWN
                gate = None
                if method == "M1" and rule_result:
                    result = rule_result.status
                elif method == "M4" and rule_result:
                    if rule_result.status == Status.NA:
                        # A locked exclusion is valid independently of operational reads.
                        result, gate, accepted_ids = Status.NA, "rubric_scope_exclusion", []
                    elif (
                        prediction is not None
                        and result == Status.UNKNOWN
                        and rule_result.status == Status.NON_COMPLIANT
                        and rule_result.evidence_ids
                        and set(rule_result.evidence_ids) <= set(accepted_ids) == set(raw_ids)
                    ):
                        # Each required failing observation was read and cited by the model.
                        result, gate = Status.NON_COMPLIANT, "rubric_verified_noncompliance"
                    elif rule_result.status != result:
                        result, gate = Status.UNKNOWN, "model_rubric_disagreement"
                    elif set(accepted_ids) != set(raw_ids) or (
                        result not in (Status.UNKNOWN, Status.NA)
                        and not set(rule_result.evidence_ids) <= set(accepted_ids)
                    ):
                        result, gate = Status.UNKNOWN, "unsupported_citations"
                outputs[case.id] = result
                proposed_citations += len(raw_ids)
                valid_citations += len(accepted_ids)
                cited_cases += bool(accepted_ids)
                decision_records.append({
                    "method": method, "id": str(case.id), "prediction": result,
                    "proposed": prediction.status if prediction else None,
                    "rule_status": rule_result.status if rule_result else None,
                    "rule_rationale": rule_result.rationale if rule_result else None,
                    "proposed_evidence_ids": raw_ids, "evidence_ids": accepted_ids, "gate": gate,
                })
        measurements[method] = {
            "n_cases": len(cases), "duration_seconds": monotonic() - method_start,
            "cases_with_valid_citations": cited_cases, "proposed_citations": proposed_citations,
            "valid_citations": valid_citations,
            "citation_id_validity": (
                valid_citations / proposed_citations if proposed_citations else None
            ),
            "tools_called": sum(r["method"] == method and r["execution"] == "read_completed"
                                for r in tool_records) if method in ("M3", "M4") else None,
            "action_metrics": None, "verification_metrics": None,
        }

    labels = independent_labels(selected_ids)
    if reference_digest(selected_ids, labels) != reference_sha256:
        raise ValueError("Evaluator labels changed after locking")
    case_lookup = {str(case.id): case for case in cases}
    citation_quality: dict[str, Counter[str]] = {method: Counter() for method in methods}
    for row in decision_records:
        case = case_lookup[row["id"]]
        criterion = criteria[case.criterion]
        reference_result = case_result(
            criterion, Policy.model_validate(case.document), case.id, case.facts,
            case.observed_at, case.exclusion,
        )
        reference_sources = set(reference_result.evidence_ids)
        citations = set(row["evidence_ids"])
        cited_reference = reference_sources & citations
        quality = citation_quality[row["method"]]
        quality["relevant"] += len(cited_reference)
        quality["reference_ids"] += len(reference_sources)
        quality["cases_with_reference"] += bool(reference_sources)
        full_support = bool(reference_sources) and reference_sources <= citations
        quality["fully_supported_cases"] += full_support
        row.update(reference=labels[case.id], reference_evidence_ids=sorted(reference_sources),
                   relevant_evidence_ids=sorted(cited_reference),
                   evidence_shape=shapes[case.id])
    metrics = {
        method: score_predictions([(labels[case.id], outputs[case.id]) for case in cases])
        for method, outputs in predictions.items()
    }
    for method, outputs in predictions.items():
        metrics[method].update(measurements[method])
        metrics[method]["rubric_citation_quality"] = dict(citation_quality[method])
        metrics[method]["exact_matches"] = sum(
            labels[case.id] == outputs[case.id] for case in cases
        )
        strata: dict[str, dict[str, list[tuple[Status, Status]]]] = {
            key: {} for key in ("by_scenario", "by_policy", "by_size", "by_pillar", "by_tenant")
        }
        for case in cases:
            pair = (labels[case.id], outputs[case.id])
            for field, value in zip(
                strata,
                (
                    case.scenario,
                    f"{case.document['id']}/v{case.document['version']}",
                    str(case.employees),
                    criteria[case.criterion].primary_pillar,
                    str(case.tenant),
                ),
                strict=True,
            ):
                strata[field].setdefault(value, []).append(pair)
        metrics[method].update(
            {
                field: {value: score_predictions(group) for value, group in sorted(groups.items())}
                for field, groups in strata.items()
            }
        )

    def save_json(name: str, data: object) -> None:
        (root / name).write_text(dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def save_jsonl(name: str, data: list[dict]) -> None:
        (root / name).write_text("".join(dumps(item) + "\n" for item in data), encoding="utf-8")

    label = "MOCK_TEST_ONLY" if mode == "mock" else "OLLAMA_LOCAL_RESEARCH"
    save_json(
        "manifest.json",
        {
            "mode": label,
            "split": split,
            "methods": list(methods),
            "tenants": len(by_tenant),
            "cases": len(cases),
            **commitment,
            "evidence_shapes": dict(Counter(shapes.values())),
            "limits": {"tenants": limit, "cases_per_tenant": max_cases},
            "case_selection": "evidence shapes first, stable case-ID hash; no evaluator labels",
            "model": model if mode == "llm" else None,
            "generated_at": datetime.now(UTC).isoformat(),
            "duration_seconds": monotonic() - started,
            "provider_calls": traces,
            "failed_calls": len(failures),
            "policy_versions": sorted(
                set((case.document["id"], case.document["version"]) for case in cases)
            ),
            "scope": "synthetic detection, scoped research rubric and typed read-only tools",
            "limitations": "No licensed ISO retrieval, approved writes or action poststate",
            "model_options": {"seed": 42, "temperature": 0} if mode == "llm" else None,
            "m4_policy": (
                "preserve locked exclusions and fully cited rule-based failures when the model "
                "reports insufficient evidence; otherwise abstain on model/rule conflict"
            ),
            "generator_version": 1,
            "prompt_version": 2,
        },
    )
    save_json("metrics.json", metrics)
    columns = ("method", "precision", "recall", "f1", "fpr", "coverage")
    save_json(
        "dashboard.json",
        {
            "mode": label,
            "tenants": len(by_tenant),
            "cases": len(cases),
            "metrics": [
                {"method": method, **{field: result[field] for field in columns[1:]}}
                for method, result in metrics.items()
            ],
        },
    )
    save_jsonl(
        "cases.jsonl",
        [
            {
                "id": str(item.id),
                "tenant": str(item.tenant),
                "scenario": item.scenario,
                "criterion": item.criterion,
            }
            for item in cases
        ],
    )
    save_jsonl("predictions.jsonl", decision_records)
    save_jsonl("tools.jsonl", tool_records)
    save_jsonl("failures.jsonl", failures)
    csv_rows = [",".join(columns)] + [
        ",".join(
            str(value) if value is not None else ""
            for value in (
                method,
                *(metrics[method][column] for column in columns[1:]),
            )
        )
        for method in predictions
    ]
    (root / "metrics.csv").write_text("\n".join(csv_rows) + "\n", encoding="utf-8")
    (root / "report.md").write_text(
        f"# Benchmark {label}\n\n{len(cases)} ca trên {len(by_tenant)} doanh nghiệp mô phỏng. "
        "M1 dùng quy tắc. M2 đọc dữ liệu tĩnh. M3 và M4 tự chọn phép đọc chỉ đọc, "
        "sau đó tạo dự đoán riêng. M4 đối chiếu quy tắc và kiểm tra viện dẫn. "
        "Chỉ số thay đổi trạng thái và xác minh sau thay đổi là N/A trong bộ ca này. "
        "Căn cứ chấm là rubric nghiên cứu đã khóa.\n",
        encoding="utf-8",
    )
    return root
