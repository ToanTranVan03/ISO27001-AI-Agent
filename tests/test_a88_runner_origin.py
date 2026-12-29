"""Report a blocked setup without awarding a successful approval check."""
from unittest.mock import Mock

import pytest

from scripts.a88_action_benchmark import LabSourceBlocked, api


@pytest.mark.parametrize("status,detail,blocked", [
    (409, "Cần nguồn do công cụ lab tạo trong chính đợt này.", True),
    (409, "Thiếu phạm vi", False),
    (403, "Không có quyền", False),
])
def test_finding_setup_rejection(status, detail, blocked):
    client = Mock()
    response = client.request.return_value
    response.status_code = status
    response.json.return_value = {"detail": detail}
    with pytest.raises(ValueError) as error:
        api(client, "POST", "/api/assessments/trial/remediation/findings", status=201)
    assert isinstance(error.value, LabSourceBlocked) is blocked
    assert api(client, "POST", "/api/assessments/trial/remediation/findings", status=status) is response
