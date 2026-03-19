from datetime import datetime, timezone

from apps.core.crypto import decrypt_payload
from apps.core.exceptions import BusinessRuleError, NotFoundError, PassExpiredError
from apps.core.logger import setup_logger

from .repository import TransitRepository
from .schemas import (
    TransitQRResponse,
    TransitTicketListResponse,
    TransitTicketResponse,
    TransitValidateResponse,
)

logger = setup_logger(__name__)


class TransitService:
    def __init__(self, repo: TransitRepository | None = None):
        self.repo = repo or TransitRepository()

    def list_tickets(self, user_id: str) -> TransitTicketListResponse:
        # This would normally filter by user_id via the pass relationship.
        # For simplicity, we'll need to cross-reference with passes.
        # In practice, the wallet service handles this aggregation.
        return TransitTicketListResponse(tickets=[], total=0)

    def get_ticket(self, ticket_id: str) -> TransitTicketResponse:
        doc = self.repo.get_ticket(ticket_id)
        if not doc:
            raise NotFoundError(f"Transit ticket {ticket_id} not found")
        return self._doc_to_response(doc)

    def validate_ride(
        self, ticket_id: str, device_id: str
    ) -> TransitValidateResponse:
        doc = self.repo.get_ticket(ticket_id)
        if not doc:
            raise NotFoundError(f"Transit ticket {ticket_id} not found")

        self._check_ticket_valid(doc)

        rides_used = doc.get("rides_used", 0) + 1
        rides_remaining = doc.get("rides_remaining")
        new_status = doc["status"]

        if rides_remaining is not None:
            rides_remaining -= 1
            if rides_remaining <= 0:
                rides_remaining = 0
                new_status = "exhausted"

        self.repo.update_ticket(
            ticket_id,
            {
                "rides_used": rides_used,
                "rides_remaining": rides_remaining,
                "status": new_status,
            },
        )

        logger.info(
            f"Transit ride validated: {ticket_id}, rides_used={rides_used}"
        )

        return TransitValidateResponse(
            success=True,
            rides_remaining=rides_remaining,
            rides_used=rides_used,
            status=new_status,
        )

    def get_qr(self, ticket_id: str, device_id: str) -> TransitQRResponse:
        doc = self.repo.get_ticket(ticket_id)
        if not doc:
            raise NotFoundError(f"Transit ticket {ticket_id} not found")

        self._check_ticket_valid(doc)

        pass_id = doc["pass_id"]
        qr_data = decrypt_payload(doc["qr_payload_encrypted"], device_id, pass_id)

        return TransitQRResponse(
            qr_data=qr_data,
            valid_until=doc.get("valid_until"),
        )

    def _check_ticket_valid(self, doc: dict) -> None:
        if doc["status"] == "exhausted":
            raise BusinessRuleError("No rides remaining")
        if doc["status"] == "expired":
            raise PassExpiredError("Transit ticket has expired")

        now = datetime.now(timezone.utc)
        valid_until = doc.get("valid_until")
        if valid_until:
            vu = datetime.fromisoformat(valid_until)
            if vu.tzinfo is None:
                vu = vu.replace(tzinfo=timezone.utc)
            if now > vu:
                raise PassExpiredError("Transit ticket has expired")

    def _doc_to_response(self, doc: dict) -> TransitTicketResponse:
        return TransitTicketResponse(
            id=doc["$id"],
            pass_id=doc["pass_id"],
            provider_name=doc["provider_name"],
            provider_id=doc.get("provider_id"),
            ticket_type=doc["ticket_type"],
            zone=doc.get("zone"),
            rides_remaining=doc.get("rides_remaining"),
            rides_used=doc.get("rides_used", 0),
            valid_from=doc.get("valid_from"),
            valid_until=doc.get("valid_until"),
            status=doc["status"],
            has_nfc=bool(doc.get("nfc_token_id")),
        )
