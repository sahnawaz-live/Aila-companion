from apps.core.logger import setup_logger

from .repository import AccessLogRepository
from .schemas import (
    AccessLogEntry,
    AccessLogListResponse,
    RecordAccessRequest,
)

logger = setup_logger(__name__)


class AccessLogService:
    def __init__(self, repo: AccessLogRepository | None = None):
        self.repo = repo or AccessLogRepository()

    def record_access(
        self,
        user_id: str,
        device_id: str,
        request: RecordAccessRequest,
        ip_address: str | None = None,
    ) -> AccessLogEntry:
        doc = self.repo.create_log(
            {
                "user_id": user_id,
                "device_id": device_id,
                "pass_id": request.pass_id,
                "action": request.action,
                "medium": request.medium,
                "result": request.result,
                "location": request.location,
                "ip_address": ip_address,
                "device_info": request.device_info,
                "failure_reason": request.failure_reason,
            }
        )

        logger.info(
            f"Access logged: {request.action} via {request.medium} "
            f"-> {request.result} (pass={request.pass_id})"
        )

        return self._doc_to_entry(doc)

    def list_logs(
        self,
        user_id: str,
        pass_id: str | None = None,
        medium: str | None = None,
        result: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> AccessLogListResponse:
        docs, total = self.repo.list_logs(
            user_id=user_id,
            pass_id=pass_id,
            medium=medium,
            result=result,
            limit=limit,
            offset=offset,
        )
        return AccessLogListResponse(
            logs=[self._doc_to_entry(d) for d in docs],
            total=total,
        )

    def _doc_to_entry(self, doc: dict) -> AccessLogEntry:
        return AccessLogEntry(
            id=doc["$id"],
            user_id=doc["user_id"],
            device_id=doc["device_id"],
            pass_id=doc["pass_id"],
            action=doc["action"],
            medium=doc["medium"],
            result=doc["result"],
            location=doc.get("location"),
            failure_reason=doc.get("failure_reason"),
            created_at=doc.get("$createdAt"),
        )
