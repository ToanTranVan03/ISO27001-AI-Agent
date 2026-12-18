"""Read supplied SARIF reports. Inspired by KhoaTuan9 domain_readers.

Require explicit asset binding and successful execution before interpreting results.
No scanner execution or implicit ISO compliance conclusion.
"""
from hashlib import sha256
import json


def read_sarif(document: dict, asset_id: str) -> dict:
    raw = document.get('sarif')
    if not isinstance(raw, dict) or raw.get('version') != '2.1.0':
        raise ValueError('Thiếu báo cáo SARIF 2.1.0')
    if document.get('asset_id') != asset_id:
        raise ValueError('SARIF sai tài sản')
    runs = raw.get('runs')
    if not isinstance(runs, list) or not runs:
        raise ValueError('SARIF không có lượt quét')
    issues = []
    for index, run in enumerate(runs):
        tool=run.get('tool') if isinstance(run,dict) else None
        driver=tool.get('driver') if isinstance(tool,dict) else None
        if not isinstance(driver,dict) or not driver.get('name'):
            raise ValueError('SARIF thiếu định danh công cụ')
        invocations = run.get('invocations')
        if not isinstance(invocations, list) or not invocations or any(
            not isinstance(i, dict) or i.get('executionSuccessful') is not True
            for i in invocations
        ):
            raise ValueError('SARIF chưa chứng minh lần quét hoàn tất')
        results = run.get('results')
        if not isinstance(results, list):
            raise ValueError('SARIF thiếu danh sách kết quả')
        for offset, result in enumerate(results):
            if not isinstance(result, dict):
                raise ValueError('Kết quả SARIF sai định dạng')
            properties = result.get('properties') or {}
            if not isinstance(properties,dict):raise ValueError('Thuộc tính SARIF sai cấu trúc')
            severity = properties.get('severity')
            score = properties.get('security-severity')
            if score is not None:
                try:
                    numeric = float(score)
                except (ValueError, TypeError) as exc:
                    raise ValueError('Điểm SARIF không hợp lệ') from exc
                if not 0 <= numeric <= 10:
                    raise ValueError('Điểm SARIF ngoài phạm vi')
                severity = 'critical' if numeric >= 9 else 'high' if numeric >= 7 else 'medium'
            if severity is None:
                severity = {'error': 'high', 'warning': 'medium', 'note': 'low', 'none': 'low'}.get(result.get('level'))
            if severity not in {'critical', 'high', 'medium', 'low'}:
                raise ValueError('SARIF thiếu mức độ rõ ràng; cần thẩm định')
            issues.append(dict(severity=severity, rule_id=result.get('ruleId'),
                               json_pointer=f'/sarif/runs/{index}/results/{offset}'))
    return dict(status='completed', issues=issues,
                sarif_sha256=sha256(json.dumps(raw, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
                hash_scope='canonical SARIF JSON; original upload hash retained separately')
