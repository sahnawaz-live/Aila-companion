import os

import pyotp

from apps.core.crypto import encrypt_payload
from apps.core.exceptions import NotFoundError
from apps.core.logger import setup_logger
from apps.hotel_keys.repository import HotelKeyRepository
from apps.nfc.repository import NFCRepository
from apps.qr_access.repository import QRAccessRepository
from apps.transit.repository import TransitRepository
from apps.wallet.repository import WalletRepository
from apps.wallet.schemas import PassResponse

from .schemas import (
    ExtendPassRequest,
    IssueHotelKeyRequest,
    IssueNFCTokenRequest,
    IssueQRAccessRequest,
    IssueResponse,
    IssueTransitTicketRequest,
    RevokePassRequest,
)

logger = setup_logger(__name__)


class IntegrationService:
    def __init__(self):
        self.wallet_repo = WalletRepository()
        self.hotel_key_repo = HotelKeyRepository()
        self.transit_repo = TransitRepository()
        self.qr_repo = QRAccessRepository()
        self.nfc_repo = NFCRepository()

    def issue_hotel_key(self, request: IssueHotelKeyRequest) -> IssueResponse:
        pass_doc = self.wallet_repo.create_pass(
            {
                "user_id": request.user_id,
                "device_id": request.device_id,
                "pass_type": "hotel_key",
                "reference_id": "pending",
                "issuer_name": request.hotel_name,
                "issuer_id": request.hotel_id,
                "title": f"Room {request.room_number}",
                "subtitle": request.hotel_name,
                "status": "active",
                "valid_from": request.check_in.isoformat(),
                "valid_until": request.check_out.isoformat(),
            }
        )
        pass_id = pass_doc["$id"]

        encrypted_key = encrypt_payload(
            request.key_data, request.device_id, pass_id
        )

        nfc_token_id = None
        if request.nfc_enabled:
            nfc_doc = self._create_nfc_token_for_key(
                pass_id, request.device_id, request.nfc_token_type
            )
            nfc_token_id = nfc_doc["$id"]

        key_doc = self.hotel_key_repo.create_hotel_key(
            {
                "pass_id": pass_id,
                "hotel_name": request.hotel_name,
                "hotel_id": request.hotel_id,
                "room_number": request.room_number,
                "floor": request.floor,
                "access_zones": request.access_zones,
                "key_data_encrypted": encrypted_key,
                "nfc_token_id": nfc_token_id,
                "ble_config": request.ble_config,
                "check_in": request.check_in.isoformat(),
                "check_out": request.check_out.isoformat(),
                "status": "active",
            }
        )

        self.wallet_repo.update_pass(
            pass_id, {"reference_id": key_doc["$id"]}
        )

        logger.info(
            f"Hotel key issued: pass={pass_id}, key={key_doc['$id']}, "
            f"room={request.room_number}"
        )

        return IssueResponse(
            pass_id=pass_id,
            reference_id=key_doc["$id"],
            status="active",
        )

    def issue_transit_ticket(
        self, request: IssueTransitTicketRequest
    ) -> IssueResponse:
        pass_doc = self.wallet_repo.create_pass(
            {
                "user_id": request.user_id,
                "device_id": request.device_id,
                "pass_type": "transit_ticket",
                "reference_id": "pending",
                "issuer_name": request.provider_name,
                "issuer_id": request.provider_id,
                "title": f"{request.ticket_type.replace('_', ' ').title()}",
                "subtitle": request.provider_name,
                "status": "active",
                "valid_from": request.valid_from.isoformat(),
                "valid_until": request.valid_until.isoformat(),
            }
        )
        pass_id = pass_doc["$id"]

        encrypted_qr = encrypt_payload(
            request.qr_data, request.device_id, pass_id
        )

        ticket_doc = self.transit_repo.create_ticket(
            {
                "pass_id": pass_id,
                "provider_name": request.provider_name,
                "provider_id": request.provider_id,
                "ticket_type": request.ticket_type,
                "zone": request.zone,
                "rides_remaining": request.rides_total,
                "rides_used": 0,
                "qr_payload_encrypted": encrypted_qr,
                "valid_from": request.valid_from.isoformat(),
                "valid_until": request.valid_until.isoformat(),
                "status": "active",
            }
        )

        self.wallet_repo.update_pass(
            pass_id, {"reference_id": ticket_doc["$id"]}
        )

        logger.info(
            f"Transit ticket issued: pass={pass_id}, ticket={ticket_doc['$id']}"
        )

        return IssueResponse(
            pass_id=pass_id,
            reference_id=ticket_doc["$id"],
            status="active",
        )

    def issue_qr_access(self, request: IssueQRAccessRequest) -> IssueResponse:
        pass_doc = self.wallet_repo.create_pass(
            {
                "user_id": request.user_id,
                "device_id": request.device_id,
                "pass_type": "qr_access",
                "reference_id": "pending",
                "issuer_name": request.issuer_name,
                "title": request.title,
                "status": "active",
                "valid_from": request.valid_from.isoformat(),
                "valid_until": request.valid_until.isoformat(),
            }
        )
        pass_id = pass_doc["$id"]

        secret = pyotp.random_base32()
        encrypted_secret = encrypt_payload(
            secret, request.device_id, pass_id
        )

        qr_doc = self.qr_repo.create_qr_access(
            {
                "pass_id": pass_id,
                "secret_seed": encrypted_secret,
                "rotation_interval": request.rotation_interval,
                "purpose": request.purpose,
                "scope": request.scope,
                "max_uses": request.max_uses,
                "use_count": 0,
                "valid_from": request.valid_from.isoformat(),
                "valid_until": request.valid_until.isoformat(),
            }
        )

        self.wallet_repo.update_pass(
            pass_id, {"reference_id": qr_doc["$id"]}
        )

        logger.info(f"QR access issued: pass={pass_id}, qr={qr_doc['$id']}")

        return IssueResponse(
            pass_id=pass_id,
            reference_id=qr_doc["$id"],
            status="active",
        )

    def issue_nfc_token(self, request: IssueNFCTokenRequest) -> IssueResponse:
        token_uid = os.urandom(7).hex()
        encrypted_key = encrypt_payload(
            request.diversified_key, request.device_id, request.pass_id
        )

        nfc_doc = self.nfc_repo.create_token(
            {
                "pass_id": request.pass_id,
                "token_uid": token_uid,
                "master_key_id": request.master_key_id,
                "diversified_key_encrypted": encrypted_key,
                "anti_replay_counter": 0,
                "token_type": request.token_type,
                "status": "provisioned",
            }
        )

        logger.info(
            f"NFC token issued: {nfc_doc['$id']}, uid={token_uid}"
        )

        return IssueResponse(
            pass_id=request.pass_id,
            reference_id=nfc_doc["$id"],
            status="provisioned",
        )

    def revoke_pass(self, request: RevokePassRequest) -> None:
        doc = self.wallet_repo.get_pass(request.pass_id)
        if not doc:
            raise NotFoundError(f"Pass {request.pass_id} not found")

        self.wallet_repo.update_pass(request.pass_id, {"status": "revoked"})
        logger.info(
            f"Pass revoked: {request.pass_id}, reason={request.reason}"
        )

    def extend_pass(self, request: ExtendPassRequest) -> None:
        doc = self.wallet_repo.get_pass(request.pass_id)
        if not doc:
            raise NotFoundError(f"Pass {request.pass_id} not found")

        self.wallet_repo.update_pass(
            request.pass_id,
            {"valid_until": request.new_valid_until.isoformat()},
        )
        logger.info(
            f"Pass extended: {request.pass_id} until {request.new_valid_until}"
        )

    def get_user_passes(self, user_id: str) -> list[dict]:
        return self.wallet_repo.list_passes_by_user(user_id)

    def _create_nfc_token_for_key(
        self, pass_id: str, device_id: str, token_type: str
    ) -> dict:
        token_uid = os.urandom(7).hex()
        dummy_key = os.urandom(16).hex()
        encrypted_key = encrypt_payload(dummy_key, device_id, pass_id)

        return self.nfc_repo.create_token(
            {
                "pass_id": pass_id,
                "token_uid": token_uid,
                "master_key_id": "hotel_master",
                "diversified_key_encrypted": encrypted_key,
                "anti_replay_counter": 0,
                "token_type": token_type,
                "status": "provisioned",
            }
        )
