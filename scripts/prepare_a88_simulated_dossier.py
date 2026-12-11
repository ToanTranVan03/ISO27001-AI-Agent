"""Create schema/hash fixtures only; never apply patches or verify official actions."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evidence_collectors.a88_verification_dossier import build_os_patch_dossier  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to((ROOT / 'data').resolve()):
        parser.error('Fixture cần thư mục thử ngoài data.')
    report = build_os_patch_dossier(
        args.output, asset_id='SIM-CONTAINER-ONLY', os_family='debian-12-bookworm',
        patch_id='SIM-ZLIB', before_build='1:1.2.13.dfsg-1',
        after_build='1:1.2.13.dfsg-1+deb12u1', approval_reference='SIM-APPROVAL',
        before_observed_at='2026-12-11T00:00:00+00:00',
        approved_at='2026-12-11T00:01:00+00:00', executed_at='2026-12-11T00:02:00+00:00',
        after_observed_at='2026-12-11T00:03:00+00:00',
    )
    result = {'is_synthetic': True, 'scope': 'SCHEMA_HASH_FIXTURE_ONLY',
              'values_provided_by_script': ['versions', 'patch_present', 'approval', 'times'],
              'official_action_modified': False, 'preflight': report['preflight']}
    (args.output / 'fixture-summary.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
