from fastapi import APIRouter

from .schemas import (
    ExtendPassRequest,
    IssueHotelKeyRequest,
    IssueNFCTokenRequest,
    IssueQRAccessRequest,
    IssueResponse,
    IssueTransitTicketRequest,
    RevokePassRequest,
)
from .service import IntegrationService

router = APIRouter(tags=["Integration (Internal)"])

_service = IntegrationService()


@router.post(
    "/keys/issue",
    response_model=IssueResponse,
    status_code=201,
)
def issue_hotel_key(body: IssueHotelKeyRequest):
    return _service.issue_hotel_key(body)


@router.post(
    "/transit/issue",
    response_model=IssueResponse,
    status_code=201,
)
def issue_transit_ticket(body: IssueTransitTicketRequest):
    return _service.issue_transit_ticket(body)


@router.post(
    "/qr/issue",
    response_model=IssueResponse,
    status_code=201,
)
def issue_qr_access(body: IssueQRAccessRequest):
    return _service.issue_qr_access(body)


@router.post(
    "/nfc/issue",
    response_model=IssueResponse,
    status_code=201,
)
def issue_nfc_token(body: IssueNFCTokenRequest):
    return _service.issue_nfc_token(body)


@router.post(
    "/passes/revoke",
    status_code=204,
)
def revoke_pass(body: RevokePassRequest):
    _service.revoke_pass(body)


@router.post(
    "/passes/extend",
    status_code=204,
)
def extend_pass(body: ExtendPassRequest):
    _service.extend_pass(body)


@router.get(
    "/users/{user_id}/passes",
)
def get_user_passes(user_id: str):
    passes = _service.get_user_passes(user_id)
    return {"passes": passes, "total": len(passes)}
