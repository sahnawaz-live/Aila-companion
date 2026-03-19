from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    TransitQRResponse,
    TransitTicketListResponse,
    TransitTicketResponse,
    TransitValidateResponse,
)
from .service import TransitService

router = APIRouter(tags=["Transit"])

_service = TransitService()


@router.get(
    "",
    response_model=TransitTicketListResponse,
)
@device_protected
def list_tickets(request: Request):
    return _service.list_tickets(request.state.user_id)


@router.get(
    "/{ticket_id}",
    response_model=TransitTicketResponse,
)
@device_protected
def get_ticket(ticket_id: str, request: Request):
    return _service.get_ticket(ticket_id)


@router.post(
    "/{ticket_id}/validate",
    response_model=TransitValidateResponse,
)
@device_protected
def validate_ride(ticket_id: str, request: Request):
    return _service.validate_ride(ticket_id, request.state.device_id)


@router.get(
    "/{ticket_id}/qr",
    response_model=TransitQRResponse,
)
@device_protected
def get_ticket_qr(ticket_id: str, request: Request):
    return _service.get_qr(ticket_id, request.state.device_id)
