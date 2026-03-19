from fastapi import APIRouter, Request

from apps.core.security import device_protected

from .schemas import (
    BLEAuthenticateRequest,
    BLEAuthenticateResponse,
    BLESessionCreateRequest,
    BLESessionResponse,
)
from .service import BLEService

router = APIRouter(tags=["Bluetooth"])

_service = BLEService()


@router.post(
    "/sessions",
    response_model=BLESessionResponse,
)
@device_protected
def create_session(body: BLESessionCreateRequest, request: Request):
    return _service.create_session(body, request.state.device_id)


@router.get(
    "/sessions/{session_id}",
    response_model=BLESessionResponse,
)
@device_protected
def get_session(session_id: str, request: Request):
    return _service.get_session(session_id, request.state.device_id)


@router.post(
    "/sessions/{session_id}/authenticate",
    response_model=BLEAuthenticateResponse,
)
@device_protected
def authenticate_session(
    session_id: str, body: BLEAuthenticateRequest, request: Request
):
    return _service.authenticate_session(
        session_id, body.challenge_response, request.state.device_id
    )


@router.delete(
    "/sessions/{session_id}",
    status_code=204,
)
@device_protected
def close_session(session_id: str, request: Request):
    _service.close_session(session_id)
