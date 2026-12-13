"""Resolve supplied return records; never confirm physical possession or authenticity."""
from collections import defaultdict

from agent_core.training_sources import instant


def resolve_returns(rows, required, at):
    records = {}
    for row in rows:
        identifier = str(row.get('receipt_id', '')).strip()
        asset = str(row.get('asset_id', '')).strip()
        if not identifier or asset not in required:
            raise ValueError('Biên nhận thiếu mã hoặc sai tài sản phải bàn giao')
        if row.get('return_status') not in ('returned', 'not_returned'):
            raise ValueError('Chưa rõ trạng thái bàn giao')
        observed = instant(row.get('observed_at') or row.get('returned_at') or row.get('received_at'))
        if observed > at:
            raise ValueError('Biên nhận bàn giao sau thời điểm đánh giá')
        if identifier in records and records[identifier] != row:
            raise ValueError('Cùng mã biên nhận có nội dung khác nhau; cần thẩm định')
        records[identifier] = row
    superseded = set()
    replacements = defaultdict(list)
    for identifier, row in records.items():
        previous = str(row.get('supersedes_receipt_id', '')).strip()
        if not previous:
            continue
        old = records.get(previous)
        if (old is None or previous == identifier or old['asset_id'] != row['asset_id']
                or old.get('employee_id') != row.get('employee_id')
                or not row.get('supersession_reference') or not row.get('supersession_approved_by')):
            raise ValueError('Chưa có liên kết thay thế biên nhận cùng người/tài sản và căn cứ duyệt')
        clock = lambda r: instant(r.get('observed_at') or r.get('returned_at') or r.get('received_at'))
        if clock(old) >= clock(row):
            raise ValueError('Thứ tự thời gian thay thế biên nhận không hợp lệ')
        replacements[previous].append(identifier)
        superseded.add(previous)
    if any(len(identifiers) != 1 for identifiers in replacements.values()):
        raise ValueError('Một biên nhận có nhiều bản thay thế; cần thẩm định')
    active = defaultdict(list)
    for identifier, row in records.items():
        if identifier in superseded:
            continue
        if row.get('effective_at') and at < instant(row['effective_at']):
            continue
        if row.get('expires_at') and at >= instant(row['expires_at']):
            continue
        active[row['asset_id']].append(row)
    decisions = []
    for asset in sorted(required):
        values = active[asset]
        if not values:
            raise ValueError('Thiếu biên nhận còn hiệu lực cho tài sản ' + asset)
        statuses = {r['return_status'] for r in values}
        if len(statuses) != 1:
            raise ValueError('Biên nhận returned/not_returned mâu thuẫn cho ' + asset + '; cần người thẩm định phân xử')
        decisions.append({'asset_id': asset, 'status': next(iter(statuses)),
                          'receipt_ids': sorted(r['receipt_id'] for r in values)})
    return all(d['status'] == 'returned' for d in decisions), decisions
