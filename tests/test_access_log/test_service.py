from unittest.mock import MagicMock

from apps.access_log.schemas import RecordAccessRequest
from apps.access_log.service import AccessLogService


class TestAccessLogService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = AccessLogService(repo=self.mock_repo)

    def test_record_access(self):
        self.mock_repo.create_log.return_value = {
            "$id": "log1",
            "user_id": "u1",
            "device_id": "d1",
            "pass_id": "p1",
            "action": "unlock",
            "medium": "nfc",
            "result": "granted",
            "$createdAt": "2025-01-01T00:00:00Z",
        }

        result = self.service.record_access(
            user_id="u1",
            device_id="d1",
            request=RecordAccessRequest(
                pass_id="p1",
                action="unlock",
                medium="nfc",
                result="granted",
                location="Room 412 door",
            ),
            ip_address="192.168.1.1",
        )

        assert result.id == "log1"
        assert result.action == "unlock"
        assert result.result == "granted"
        self.mock_repo.create_log.assert_called_once()

    def test_list_logs_empty(self):
        self.mock_repo.list_logs.return_value = ([], 0)
        result = self.service.list_logs(user_id="u1")
        assert result.total == 0
        assert result.logs == []

    def test_list_logs_with_filters(self):
        self.mock_repo.list_logs.return_value = (
            [
                {
                    "$id": "log1",
                    "user_id": "u1",
                    "device_id": "d1",
                    "pass_id": "p1",
                    "action": "tap",
                    "medium": "nfc",
                    "result": "granted",
                    "$createdAt": "2025-01-01T00:00:00Z",
                }
            ],
            1,
        )
        result = self.service.list_logs(
            user_id="u1", medium="nfc", result="granted"
        )
        assert result.total == 1
        assert result.logs[0].medium == "nfc"

    def test_record_denied_access(self):
        self.mock_repo.create_log.return_value = {
            "$id": "log2",
            "user_id": "u1",
            "device_id": "d1",
            "pass_id": "p1",
            "action": "unlock",
            "medium": "ble",
            "result": "denied",
            "failure_reason": "Session expired",
            "$createdAt": "2025-01-01T00:00:00Z",
        }

        result = self.service.record_access(
            user_id="u1",
            device_id="d1",
            request=RecordAccessRequest(
                pass_id="p1",
                action="unlock",
                medium="ble",
                result="denied",
                failure_reason="Session expired",
            ),
        )

        assert result.result == "denied"
        assert result.failure_reason == "Session expired"
