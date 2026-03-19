from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    NFCIncrementCounterResponse,
    NFCProvisionRequest,
    NFCProvisionResponse,
    NFCTokenResponse,
    NFCValidateRequest,
    NFCValidateResponse,
)
from .service import NFCService

router = APIRouter(tags=["NFC"])

_service = NFCService()


@router.get(
    "/{token_id}",
    response_model=NFCTokenResponse,
)
@device_protected
def get_token(token_id: str, request: Request):
    return _service.get_token(token_id)


@router.post(
    "/{token_id}/provision",
    response_model=NFCProvisionResponse,
)
@device_protected
def provision_token(token_id: str, request: Request):
    return _service.provision_token(token_id, request.state.device_id)


@router.post(
    "/validate",
    response_model=NFCValidateResponse,
)
def validate_tap(body: NFCValidateRequest):
    return _service.validate_tap(body)


@router.post(
    "/{token_id}/increment-counter",
    response_model=NFCIncrementCounterResponse,
)
@device_protected
def increment_counter(token_id: str, request: Request):
    return _service.increment_counter(token_id)
