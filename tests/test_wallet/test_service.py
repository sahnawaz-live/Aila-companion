from unittest.mock import MagicMock

import pytest

from apps.core.exceptions import AuthenticationError, NotFoundError
from apps.wallet.service import WalletService


class TestWalletService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = WalletService(repo=self.mock_repo)

    def test_get_wallet_empty(self):
        self.mock_repo.list_passes_by_device.return_value = []
        result = self.service.get_wallet("device-1")
        assert result.total == 0
        assert result.passes == []

    def test_get_wallet_with_passes(self):
        self.mock_repo.list_passes_by_device.return_value = [
            {
                "$id": "p1",
                "pass_type": "hotel_key",
                "reference_id": "hk1",
                "issuer_name": "Marriott",
                "title": "Room 412",
                "status": "active",
                "user_id": "u1",
                "device_id": "d1",
            },
            {
                "$id": "p2",
                "pass_type": "transit_ticket",
                "reference_id": "tt1",
                "issuer_name": "NYC MTA",
                "title": "Day Pass",
                "status": "active",
                "user_id": "u1",
                "device_id": "d1",
            },
        ]
        result = self.service.get_wallet("device-1")
        assert result.total == 2
        assert result.passes[0].pass_type == "hotel_key"
        assert result.passes[1].pass_type == "transit_ticket"

    def test_get_pass_not_found(self):
        self.mock_repo.get_pass.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_pass("p1", "user-1")

    def test_get_pass_wrong_user(self):
        self.mock_repo.get_pass.return_value = {
            "$id": "p1",
            "user_id": "user-2",
            "pass_type": "hotel_key",
            "reference_id": "r1",
            "issuer_name": "Hotel",
            "title": "Room",
            "status": "active",
        }
        with pytest.raises(AuthenticationError):
            self.service.get_pass("p1", "user-1")

    def test_get_pass_success(self):
        self.mock_repo.get_pass.return_value = {
            "$id": "p1",
            "user_id": "user-1",
            "pass_type": "hotel_key",
            "reference_id": "r1",
            "issuer_name": "Hotel",
            "title": "Room 101",
            "status": "active",
        }
        result = self.service.get_pass("p1", "user-1")
        assert result.id == "p1"
        assert result.title == "Room 101"

    def test_remove_pass_not_found(self):
        self.mock_repo.get_pass.return_value = None
        with pytest.raises(NotFoundError):
            self.service.remove_pass("p1", "user-1")

    def test_remove_pass_wrong_user(self):
        self.mock_repo.get_pass.return_value = {
            "$id": "p1",
            "user_id": "user-2",
        }
        with pytest.raises(AuthenticationError):
            self.service.remove_pass("p1", "user-1")

    def test_remove_pass_success(self):
        self.mock_repo.get_pass.return_value = {
            "$id": "p1",
            "user_id": "user-1",
        }
        self.service.remove_pass("p1", "user-1")
        self.mock_repo.update_pass.assert_called_once_with(
            "p1", {"status": "revoked"}
        )

    def test_sync_wallet(self):
        self.mock_repo.list_passes_updated_since.return_value = [
            {
                "$id": "p1",
                "pass_type": "hotel_key",
                "reference_id": "r1",
                "issuer_name": "Hotel",
                "title": "Room",
                "status": "active",
                "user_id": "u1",
            },
            {
                "$id": "p2",
                "pass_type": "transit_ticket",
                "reference_id": "r2",
                "issuer_name": "MTA",
                "title": "Pass",
                "status": "revoked",
                "user_id": "u1",
            },
        ]
        result = self.service.sync_wallet("device-1", "2025-01-01T00:00:00Z")
        assert len(result.updated) == 1
        assert result.updated[0].id == "p1"
        assert result.removed_ids == ["p2"]
