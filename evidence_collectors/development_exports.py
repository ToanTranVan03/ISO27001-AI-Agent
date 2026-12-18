"""Read supplied Git/Actions exports, adapted from KhoaTuan9 domain readers."""
from datetime import datetime
import re


def sha(value):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',value):
        raise ValueError('Thiếu/sai commit SHA đầy đủ')
    return value


def instant(value):
    if not isinstance(value,str):raise ValueError('Thiếu thời điểm nguồn')
    parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
    if parsed.tzinfo is None:raise ValueError('Thời điểm phải có múi giờ')
    return parsed


def git_change(record):
    data=record['git_history']
    if not isinstance(data,dict):raise ValueError('Export Git sai cấu trúc')
    revision=sha(data.get('deployed_revision'))
    commits=data.get('commits')
    if not isinstance(commits,list):raise ValueError('Thiếu lịch sử commit')
    matches=[c for c in commits if isinstance(c,dict) and c.get('sha')==revision]
    if len(matches)!=1:raise ValueError('Thiếu/trùng commit đã triển khai')
    commit=matches[0]
    if not isinstance(commit.get('files'),list) or not commit['files'] or not commit.get('message'):
        raise ValueError('Thiếu tệp thay đổi hoặc mô tả commit')
    if instant(commit['committed_at'])>instant(data['applied_at']):raise ValueError('Triển khai trước commit')
    # A review or a commit does not constitute the explicit deployment approval.
    approval=data.get('approval')
    if not isinstance(approval,dict):raise ValueError('Có commit nhưng chưa có bằng chứng phê duyệt triển khai')
    if approval.get('decision')!='approved' or not approval.get('actor') or not approval.get('reference'):
        raise ValueError('Phê duyệt triển khai chưa hợp lệ')
    return dict(applied_revision=revision,applied_at=data['applied_at'],
                approved_revision=sha(approval.get('revision')),approved_at=approval['approved_at'],
                approval_reference=approval['reference'])


def actions_pipeline(record):
    data=record['github_actions']
    if not isinstance(data,dict):raise ValueError('Export Actions sai cấu trúc')
    if sha(data.get('head_sha'))!=sha(data.get('expected_revision')):raise ValueError('Workflow sai commit cần kiểm')
    if not data.get('workflow_id') or not data.get('id') or not data.get('html_url'):
        raise ValueError('Thiếu định danh workflow/run hoặc liên kết')
    if data.get('status')!='completed' or data.get('conclusion') not in {'success','failure'}:
        raise ValueError('CI chưa hoàn tất, bị hủy/bỏ qua hoặc chưa có kết luận so được')
    if not data.get('test_scope') or type(data.get('security_scan_enabled')) is not bool:
        raise ValueError('Chưa có phạm vi kiểm thử và cấu hình quét bảo mật')
    if instant(data['created_at'])>instant(data['updated_at']) or instant(data['updated_at'])>instant(record['observed_at']):
        raise ValueError('Thời điểm workflow ngoài cửa sổ đo')
    return dict(security_scan_enabled=data['security_scan_enabled'],
                last_result='passed' if data['conclusion']=='success' else 'failed',run_reference=data['html_url'])
