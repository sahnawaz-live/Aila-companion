from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    ActivateKeyRequest,
    BLEConfigResponse,
    HotelKeyResponse,
    NFCPayloadResponse,
)
from .service import HotelKeyService

router = APIRouter(tags=["Hotel Keys"])

_service = HotelKeyService()


@router.get(
    "/{key_id}",
    response_model=HotelKeyResponse,
)
@device_protected
def get_hotel_key(key_id: str, request: Request):
    return _service.get_hotel_key(key_id)


@router.post(
    "/{key_id}/activate",
    response_model=HotelKeyResponse,
)
@device_protected
def activate_key(key_id: str, request: Request):
    return _service.activate_key(key_id, request.state.device_id)


@router.get(
    "/{key_id}/nfc-payload",
    response_model=NFCPayloadResponse,
)
@device_protected
def get_nfc_payload(key_id: str, request: Request):
    return _service.get_nfc_payload(key_id, request.state.device_id)


@router.get(
    "/{key_id}/ble-config",
    response_model=BLEConfigResponse,
)
@device_protected
def get_ble_config(key_id: str, request: Request):
    return _service.get_ble_config(key_id)
