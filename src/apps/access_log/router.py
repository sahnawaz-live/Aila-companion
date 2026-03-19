from typing import Optional

from fastapi import APIRouter, Query, Request

from apps.core.security import device_protected

from .schemas import AccessLogEntry, AccessLogListResponse, RecordAccessRequest
from .service import AccessLogService

router = APIRouter(tags=["Access Log"])

_service = AccessLogService()


@router.get(
    "",
    response_model=AccessLogListResponse,
)
@device_protected
def list_access_logs(
    request: Request,
    pass_id: Optional[str] = Query(None),
    medium: Optional[str] = Query(None),
    result: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return _service.list_logs(
        user_id=request.state.user_id,
        pass_id=pass_id,
        medium=medium,
        result=result,
        limit=limit,
        offset=offset,
    )


@router.post(
    "",
    response_model=AccessLogEntry,
    status_code=201,
)
@device_protected
def record_access(body: RecordAccessRequest, request: Request):
    ip = request.client.host if request.client else None
    return _service.record_access(
        user_id=request.state.user_id,
        device_id=request.state.device_id,
        request=body,
        ip_address=ip,
    )
