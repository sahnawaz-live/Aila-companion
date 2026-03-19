from fastapi import APIRouter, Query, Request

from apps.core.security import device_protected

from .schemas import PassResponse, WalletResponse, WalletSyncResponse
from .service import WalletService

router = APIRouter(tags=["Wallet"])

_service = WalletService()


@router.get(
    "",
    response_model=WalletResponse,
)
@device_protected
def get_wallet(request: Request):
    return _service.get_wallet(request.state.device_id)


@router.get(
    "/sync",
    response_model=WalletSyncResponse,
)
@device_protected
def sync_wallet(request: Request, since: str = Query(...)):
    return _service.sync_wallet(request.state.device_id, since)


@router.get(
    "/{pass_id}",
    response_model=PassResponse,
)
@device_protected
def get_pass(pass_id: str, request: Request):
    return _service.get_pass(pass_id, request.state.user_id)


@router.delete(
    "/{pass_id}",
    status_code=204,
)
@device_protected
def remove_pass(pass_id: str, request: Request):
    _service.remove_pass(pass_id, request.state.user_id)
