from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    DeviceListResponse,
    DeviceResponse,
    PairCompleteRequest,
    PairCompleteResponse,
    PairInitiateRequest,
    PairInitiateResponse,
    UpdatePushTokenRequest,
)
from .service import DeviceService

router = APIRouter(tags=["Devices"])

_service = DeviceService()


@router.post(
    "/pair/initiate",
    response_model=PairInitiateResponse,
)
def pair_initiate(request: PairInitiateRequest):
    return _service.initiate_pairing(request)


@router.post(
    "/pair/complete",
    response_model=PairCompleteResponse,
)
def pair_complete(request: PairCompleteRequest):
    return _service.complete_pairing(request)


@router.get(
    "",
    response_model=DeviceListResponse,
)
@device_protected
def list_devices(request: Request):
    return _service.list_devices(request.state.user_id)


@router.get(
    "/{device_id}",
    response_model=DeviceResponse,
)
@device_protected
def get_device(device_id: str, request: Request):
    return _service.get_device(device_id)


@router.delete(
    "/{device_id}",
    status_code=204,
)
@device_protected
def revoke_device(device_id: str, request: Request):
    _service.revoke_device(device_id, request.state.user_id)


@router.patch(
    "/{device_id}/push-token",
    status_code=204,
)
@device_protected
def update_push_token(
    device_id: str, body: UpdatePushTokenRequest, request: Request
):
    _service.update_push_token(device_id, request.state.user_id, body.push_token)
