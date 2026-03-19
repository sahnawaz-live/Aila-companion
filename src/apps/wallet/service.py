from datetime import datetime, timezone

from apps.core.exceptions import AuthenticationError, NotFoundError
from apps.core.logger import setup_logger

from .repository import WalletRepository
from .schemas import PassResponse, WalletResponse, WalletSyncResponse

logger = setup_logger(__name__)


class WalletService:
    def __init__(self, repo: WalletRepository | None = None):
        self.repo = repo or WalletRepository()

    def get_wallet(self, device_id: str) -> WalletResponse:
        docs = self.repo.list_passes_by_device(device_id)
        passes = [self._doc_to_response(d) for d in docs]
        return WalletResponse(passes=passes, total=len(passes))

    def sync_wallet(
        self, device_id: str, since: str
    ) -> WalletSyncResponse:
        docs = self.repo.list_passes_updated_since(device_id, since)
        updated = []
        removed_ids = []
        for d in docs:
            if d.get("status") == "revoked":
                removed_ids.append(d["$id"])
            else:
                updated.append(self._doc_to_response(d))

        return WalletSyncResponse(
            updated=updated,
            removed_ids=removed_ids,
            sync_timestamp=datetime.now(timezone.utc),
        )

    def get_pass(self, pass_id: str, user_id: str) -> PassResponse:
        doc = self.repo.get_pass(pass_id)
        if not doc:
            raise NotFoundError(f"Pass {pass_id} not found")
        if doc["user_id"] != user_id:
            raise AuthenticationError("Pass does not belong to this user")
        return self._doc_to_response(doc)

    def remove_pass(self, pass_id: str, user_id: str) -> None:
        doc = self.repo.get_pass(pass_id)
        if not doc:
            raise NotFoundError(f"Pass {pass_id} not found")
        if doc["user_id"] != user_id:
            raise AuthenticationError("Pass does not belong to this user")
        self.repo.update_pass(pass_id, {"status": "revoked"})
        logger.info(f"Pass revoked: {pass_id}")

    def create_pass(self, data: dict) -> PassResponse:
        doc = self.repo.create_pass(data)
        return self._doc_to_response(doc)

    def _doc_to_response(self, doc: dict) -> PassResponse:
        return PassResponse(
            id=doc["$id"],
            pass_type=doc["pass_type"],
            reference_id=doc["reference_id"],
            issuer_name=doc["issuer_name"],
            issuer_id=doc.get("issuer_id"),
            title=doc["title"],
            subtitle=doc.get("subtitle"),
            status=doc["status"],
            valid_from=doc.get("valid_from"),
            valid_until=doc.get("valid_until"),
            metadata=doc.get("metadata"),
        )
