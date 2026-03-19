from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    QRAccessResponse,
    QRCurrentResponse,
    QRValidateRequest,
    QRValidateResponse,
)
from .service import QRAccessService

router = APIRouter(tags=["QR Access"])

_service = QRAccessService()


@router.get(
    "/{code_id}",
    response_model=QRAccessResponse,
)
@device_protected
def get_qr_access(code_id: str, request: Request):
    return _service.get_qr_access(code_id)


@router.get(
    "/{code_id}/current",
    response_model=QRCurrentResponse,
)
@device_protected
def get_current_qr(code_id: str, request: Request):
    return _service.get_current_qr(code_id, request.state.device_id)


@router.post(
    "/validate",
    response_model=QRValidateResponse,
)
def validate_qr(body: QRValidateRequest):
    return _service.validate_qr(body)
