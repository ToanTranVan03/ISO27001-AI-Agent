"""Conservative table discovery and explicit, source-bound header annotations."""

import re
import unicodedata

ALIASES = {
    "ma_nhan_vien": "employee_id",
    "mnv": "employee_id",
    "ma_nv": "employee_id",
    "staff_id": "employee_id",
    "employee_code": "employee_id",
    "manv": "employee_id",
    "he_thong": "system_id",
    "ht": "system_id",
    "system": "system_id",
    "ky_danh_gia": "period",
    "ky": "period",
    "assessment_period": "period",
    "trang_thai": "status",
    "course_status": "status",
    "diem": "score",
    "training_score": "score",
    "hoan_thanh_luc": "completed_at",
    "completion_time": "completed_at",
    "het_han_luc": "expires_at",
    "expiry_time": "expires_at",
    "tong_so": "total",
    "so_hoan_thanh": "completed",
    "ma_tai_san": "asset_id",
    "ma_thiet_bi": "asset_id",
    "asset_code": "asset_id",
    "ngay_bat_dau_lam_viec": "employment_started_at",
    "ngay_sang_loc": "screened_at",
    "screening_date": "screened_at",
    "ma_su_kien": "event_id",
    "ma_ban_sao": "backup_id",
    "phien_ban": "version",
}
FIELDS = sorted(
    set(ALIASES.values())
    | {
        "account_id",
        "device_id",
        "zone_id",
        "effective_at",
        "measured_at",
        "finished_at",
        "department",
        "role",
        "name",
        "version",
        "approved",
        "enabled",
        "received_at",
        "reported_at",
        "event_id",
        "backup_id",
        "restored_at",
        "file_sha256",
        "result",
    }
)


def normalize(value) -> str:
    key = "".join(
        c
        for c in unicodedata.normalize("NFD", str(value).strip().lower())
        if not unicodedata.combining(c)
    ).replace("đ", "d")
    key = re.sub(r"[\s-]+", "_", key)
    return ALIASES.get(key, key)


def groups(wrapper: dict) -> dict:
    result = {}
    for entry in wrapper.get("source_locations", {}).get("entries", []):
        loc = entry["location"]
        row, col = loc.get("row", loc.get("line_end")), loc.get("column")
        if row is None or col is None:
            continue
        scope = (
            "sheet:" + str(loc["sheet"])
            if "sheet" in loc
            else ("table:" + str(loc["table"]) if "table" in loc else "csv")
        )
        result.setdefault(scope, {}).setdefault(row, {})[col] = entry
    return result


def discover(wrapper: dict) -> list[dict]:
    tables = []
    for scope, grouped in groups(wrapper).items():
        ordered = [
            r for r in sorted(grouped) if any(str(e["value"]).strip() for e in grouped[r].values())
        ]
        if not ordered:
            continue
        candidates = [
            r
            for r in ordered[:20]
            if sum(normalize(e["value"]) in FIELDS for e in grouped[r].values()) >= 2
        ]
        header = candidates[0] if candidates else ordered[0]
        repeated = [
            r
            for r in ordered
            if r > header
            and {c: normalize(e["value"]) for c, e in grouped[r].items()}
            == {c: normalize(e["value"]) for c, e in grouped[header].items()}
        ]
        tables.append(
            {
                "scope": scope,
                "header_row": header,
                "preamble_rows": [r for r in ordered if r < header],
                "recognized_header": bool(candidates),
                "repeated_header_rows": repeated,
                "blank_rows": [r for r in grouped if r not in ordered],
                "rows": [
                    {"row": r, "columns": {str(c): str(e["value"]) for c, e in grouped[r].items()}}
                    for r in ordered[:20]
                ],
                "columns": {
                    str(c): {
                        "original": str(e["value"]),
                        "suggestion": normalize(e["value"])
                        if normalize(e["value"]) in FIELDS
                        else None,
                    }
                    for c, e in grouped[header].items()
                },
                "record_rows": len([r for r in ordered if r > header and r not in repeated]),
            }
        )
    return tables


def validate(spec: dict, wrapper: dict) -> list[dict]:
    if not isinstance(spec, dict) or spec.get("original_sha256") != wrapper.get("original_sha256"):
        raise ValueError("Ánh xạ không khớp SHA-256 bản gốc hiện tại.")
    tables = spec.get("tables")
    if not isinstance(tables, list) or len(tables) > 20:
        raise ValueError("Ánh xạ cần tối đa20 bảng.")
    available, seen = groups(wrapper), set()
    for item in tables:
        if not isinstance(item, dict) or set(item) != {"scope", "header_row", "columns"}:
            raise ValueError("Ánh xạ chỉ gồm scope, header_row và columns.")
        scope, header, columns = item["scope"], item["header_row"], item["columns"]
        if (
            not isinstance(scope, str)
            or scope in seen
            or scope not in available
            or type(header) is not int
            or header not in available[scope]
            or not isinstance(columns, dict)
        ):
            raise ValueError("Bảng/dòng tiêu đề không có trong bản gốc hoặc bị trùng.")
        seen.add(scope)
        if any(
            not str(c).isdigit() or int(c) not in available[scope][header] or target not in FIELDS
            for c, target in columns.items()
        ):
            raise ValueError("Cột hoặc trường đích chưa được hỗ trợ.")
        names = [
            columns.get(str(c), normalize(e["value"])) for c, e in available[scope][header].items()
        ]
        if len(set(names)) != len(names):
            raise ValueError("Hai cột không được ánh xạ vào cùng một trường.")
    return tables


def read_rows(wrapper: dict) -> list:
    if str(wrapper.get('file','')).lower().endswith('.json'):
        import json
        raw=json.loads(wrapper.get('content',''))
        prefix='/records' if isinstance(raw,dict) and isinstance(raw.get('records'),list) else ''
        records=raw['records'] if prefix else raw
        if isinstance(records,list):
            entries={e['location'].get('json_pointer'):e for e in wrapper.get('source_locations',{}).get('entries',[])}
            result=[]
            for index,row in enumerate(records):
                if not isinstance(row,dict) or any(isinstance(v,(dict,list)) for v in row.values()):
                    raise ValueError('JSON bảng chỉ nhận danh sách bản ghi phẳng có tọa độ nguồn')
                values={};locations={}
                for key,value in row.items():
                    field=normalize(key);pointer=prefix+'/'+str(index)+'/'+key.replace('~','~0').replace('/','~1')
                    if field in values:raise ValueError('JSON có tên trường trùng sau chuẩn hóa')
                    entry=entries.get(pointer)
                    if entry is None or entry['value']!=value:raise ValueError('JSON không khớp tọa độ/giá trị bản gốc')
                    values[field]=value;locations[field]=entry['location']
                result.append((values,locations))
            return result
    annotations = wrapper.get("field_mappings") or {}
    reviewed = annotations.get("tables", [])
    if reviewed:
        if not annotations.get("confirmed_by"):
            raise ValueError("Ánh xạ chưa được người nộp xác nhận cách đọc.")
        validate(
            {"tables": reviewed, "original_sha256": annotations.get("original_sha256")}, wrapper
        )
    chosen = {r["scope"]: r for r in reviewed}
    previews = {r["scope"]: r for r in discover(wrapper)}
    result = []
    for scope, grouped in groups(wrapper).items():
        if scope not in previews:
            continue
        mapping = chosen.get(scope, previews[scope])
        header = mapping["header_row"]
        names = {
            c: mapping.get("columns", {}).get(str(c), normalize(e["value"]))
            for c, e in grouped[header].items()
        }
        # Discovery columns contain descriptors, reviewed columns contain strings.
        names = {
            c: v if isinstance(v, str) else normalize(grouped[header][c]["value"])
            for c, v in names.items()
        }
        if len(set(names.values())) != len(names):
            raise ValueError("Trùng tên cột sau khi chuẩn hóa.")
        for row in sorted(r for r in grouped if r > header):
            cells = grouped[row]
            if not any(str(e["value"]).strip() for e in cells.values()):
                continue
            if {c: normalize(e["value"]) for c, e in cells.items()} == {
                c: normalize(e["value"]) for c, e in grouped[header].items()
            }:
                continue
            if any(c not in names and str(e["value"]).strip() for c, e in cells.items()):
                raise ValueError("Dòng dữ liệu có cột ngoài tiêu đề; cần xác nhận bảng.")
            result.append(
                (
                    {names[c]: e["value"] for c, e in cells.items() if c in names},
                    {names[c]: e["location"] for c, e in cells.items() if c in names},
                )
            )
    return result
