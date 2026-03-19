from datetime import datetime, timezone

from apps.core.crypto import decrypt_payload
from apps.core.exceptions import BusinessRuleError, NotFoundError, PassExpiredError
from apps.core.logger import setup_logger

from .repository import HotelKeyRepository
from .schemas import BLEConfigResponse, HotelKeyResponse, NFCPayloadResponse

logger = setup_logger(__name__)


class HotelKeyService:
    def __init__(self, repo: HotelKeyRepository | None = None):
        self.repo = repo or HotelKeyRepository()

    def get_hotel_key(self, key_id: str) -> HotelKeyResponse:
        doc = self.repo.get_hotel_key(key_id)
        if not doc:
            raise NotFoundError(f"Hotel key {key_id} not found")
        return self._doc_to_response(doc)

    def activate_key(self, key_id: str, device_id: str) -> HotelKeyResponse:
        doc = self.repo.get_hotel_key(key_id)
        if not doc:
            raise NotFoundError(f"Hotel key {key_id} not found")

        if doc["status"] == "revoked":
            raise BusinessRuleError("Key has been revoked")

        check_in = doc.get("check_in")
        check_out = doc.get("check_out")
        now = datetime.now(timezone.utc)

        if check_out:
            co = datetime.fromisoformat(check_out)
            if co.tzinfo is None:
                co = co.replace(tzinfo=timezone.utc)
            if now > co:
                raise PassExpiredError("Hotel key has expired (past check-out)")

        self.repo.update_hotel_key(key_id, {"status": "active"})
        doc["status"] = "active"
        logger.info(f"Hotel key activated: {key_id} on device {device_id}")
        return self._doc_to_response(doc)

    def get_nfc_payload(
        self, key_id: str, device_id: str
    ) -> NFCPayloadResponse:
        doc = self.repo.get_hotel_key(key_id)
        if not doc:
            raise NotFoundError(f"Hotel key {key_id} not found")

        self._check_key_valid(doc)

        if not doc.get("nfc_token_id"):
            raise BusinessRuleError("NFC not configured for this key")

        pass_id = doc["pass_id"]
        decrypted = decrypt_payload(doc["key_data_encrypted"], device_id, pass_id)

        return NFCPayloadResponse(
            token_uid=doc["nfc_token_id"],
            payload=decrypted,
            anti_replay_counter=0,
        )

    def get_ble_config(self, key_id: str) -> BLEConfigResponse:
        doc = self.repo.get_hotel_key(key_id)
        if not doc:
            raise NotFoundError(f"Hotel key {key_id} not found")

        self._check_key_valid(doc)

        ble = doc.get("ble_config")
        if not ble:
            raise BusinessRuleError("BLE not configured for this key")

        return BLEConfigResponse(
            lock_vendor=ble.get("lock_vendor", "generic"),
            lock_id=ble.get("lock_id", ""),
            session_key=ble.get("session_key", ""),
            service_uuid=ble.get("service_uuid", ""),
            characteristic_uuid=ble.get("characteristic_uuid", ""),
        )

    def _check_key_valid(self, doc: dict) -> None:
        if doc["status"] not in ("active", "pending"):
            raise BusinessRuleError(f"Key is {doc['status']}")

        now = datetime.now(timezone.utc)
        check_out = doc.get("check_out")
        if check_out:
            co = datetime.fromisoformat(check_out)
            if co.tzinfo is None:
                co = co.replace(tzinfo=timezone.utc)
            if now > co:
                raise PassExpiredError("Hotel key has expired")

    def _doc_to_response(self, doc: dict) -> HotelKeyResponse:
        return HotelKeyResponse(
            id=doc["$id"],
            pass_id=doc["pass_id"],
            hotel_name=doc["hotel_name"],
            hotel_id=doc.get("hotel_id"),
            room_number=doc["room_number"],
            floor=doc.get("floor"),
            access_zones=doc.get("access_zones", []),
            check_in=doc.get("check_in"),
            check_out=doc.get("check_out"),
            status=doc["status"],
            nfc_token_id=doc.get("nfc_token_id"),
            has_ble=bool(doc.get("ble_config")),
        )
