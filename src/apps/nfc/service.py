from apps.core.crypto import decrypt_payload
from apps.core.exceptions import (
    AntiReplayError,
    BusinessRuleError,
    NotFoundError,
)
from apps.core.logger import setup_logger

from .repository import NFCRepository
from .schemas import (
    NFCIncrementCounterResponse,
    NFCProvisionResponse,
    NFCTokenResponse,
    NFCValidateRequest,
    NFCValidateResponse,
)

logger = setup_logger(__name__)


class NFCService:
    def __init__(self, repo: NFCRepository | None = None):
        self.repo = repo or NFCRepository()

    def get_token(self, token_id: str) -> NFCTokenResponse:
        doc = self.repo.get_token(token_id)
        if not doc:
            raise NotFoundError(f"NFC token {token_id} not found")
        return self._doc_to_response(doc)

    def provision_token(
        self, token_id: str, device_id: str
    ) -> NFCProvisionResponse:
        doc = self.repo.get_token(token_id)
        if not doc:
            raise NotFoundError(f"NFC token {token_id} not found")

        if doc["status"] == "revoked":
            raise BusinessRuleError("NFC token has been revoked")

        pass_id = doc["pass_id"]
        diversified_key = decrypt_payload(
            doc["diversified_key_encrypted"], device_id, pass_id
        )

        self.repo.update_token(token_id, {"status": "active"})

        logger.info(f"NFC token provisioned: {token_id} on device {device_id}")

        return NFCProvisionResponse(
            token_uid=doc["token_uid"],
            diversified_key=diversified_key,
            token_type=doc["token_type"],
            status="active",
        )

    def validate_tap(self, request: NFCValidateRequest) -> NFCValidateResponse:
        doc = self.repo.get_token_by_uid(request.token_uid)
        if not doc:
            return NFCValidateResponse(
                valid=False, message="Unknown NFC token", pass_id=None
            )

        if doc["status"] != "active":
            return NFCValidateResponse(
                valid=False,
                message=f"Token is {doc['status']}",
                pass_id=doc["pass_id"],
            )

        stored_counter = doc.get("anti_replay_counter", 0)
        if request.counter <= stored_counter:
            logger.warning(
                f"Anti-replay violation: token={request.token_uid}, "
                f"presented={request.counter}, stored={stored_counter}"
            )
            return NFCValidateResponse(
                valid=False,
                message="Anti-replay counter violation",
                pass_id=doc["pass_id"],
            )

        self.repo.update_token(
            doc["$id"], {"anti_replay_counter": request.counter}
        )

        logger.info(
            f"NFC tap validated: uid={request.token_uid}, counter={request.counter}"
        )

        return NFCValidateResponse(
            valid=True, message="Access granted", pass_id=doc["pass_id"]
        )

    def increment_counter(
        self, token_id: str
    ) -> NFCIncrementCounterResponse:
        doc = self.repo.get_token(token_id)
        if not doc:
            raise NotFoundError(f"NFC token {token_id} not found")

        new_counter = doc.get("anti_replay_counter", 0) + 1
        self.repo.update_token(token_id, {"anti_replay_counter": new_counter})

        return NFCIncrementCounterResponse(new_counter=new_counter)

    def _doc_to_response(self, doc: dict) -> NFCTokenResponse:
        return NFCTokenResponse(
            id=doc["$id"],
            pass_id=doc["pass_id"],
            token_uid=doc["token_uid"],
            token_type=doc["token_type"],
            anti_replay_counter=doc.get("anti_replay_counter", 0),
            status=doc["status"],
        )
