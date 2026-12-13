"""H01 chronology over supplied records, not an autonomous background check."""
from agent_core.training_sources import instant


def screening_before_start(screened_at, started_at, measured_at, *, exception=None,
                           employee_id=None, screening_reference=None):
    screened, started = instant(screened_at), instant(started_at)
    if screened > measured_at:
        raise ValueError('Hồ sơ sàng lọc sau thời điểm đo')
    if screened <= started:
        return True
    if not exception:
        return False
    if not isinstance(exception, dict):
        raise ValueError('Ngoại lệ sàng lọc chưa có cấu trúc được đối chiếu')
    required = ('reference', 'approved_by', 'approved_at', 'effective_at', 'expires_at',
                'deadline', 'employee_id', 'screening_reference', 'status')
    if any(not isinstance(exception.get(k), str) or not exception[k].strip() for k in required):
        raise ValueError('Ngoại lệ sàng lọc thiếu tham chiếu/người duyệt/thời điểm/phạm vi')
    if (not employee_id or not screening_reference or exception['employee_id'] != employee_id
            or exception['screening_reference'] != screening_reference):
        raise ValueError('Ngoại lệ không liên kết đúng nhân viên/hồ sơ sàng lọc')
    if exception['status'] != 'approved':
        raise ValueError('Ngoại lệ chưa được ghi nhận phê duyệt')
    if (instant(exception['approved_at']) > min(started, measured_at)
            or not instant(exception['effective_at']) <= measured_at < instant(exception['expires_at'])):
        raise ValueError('Ngoại lệ chưa có hiệu lực/đã hết hạn hoặc duyệt sau khi bắt đầu')
    return screened <= instant(exception['deadline'])
