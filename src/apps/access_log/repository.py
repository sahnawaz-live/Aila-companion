from appwrite.client import Client
from appwrite.query import Query
from appwrite.services.databases import Databases

from apps.core.config import settings
from apps.core.exceptions import AppError
from apps.core.logger import setup_logger

logger = setup_logger(__name__)


def _get_client() -> Client | None:
    if not settings.APPWRITE_ENDPOINT:
        return None
    client = Client()
    client.set_endpoint(settings.APPWRITE_ENDPOINT)
    client.set_project(settings.APPWRITE_PROJECT_ID)
    client.set_key(settings.APPWRITE_API_KEY)
    if settings.APPWRITE_SELF_SIGNED:
        client.set_self_signed(True)
    return client


class AccessLogRepository:
    def __init__(self):
        self._client = _get_client()
        self._db = Databases(self._client) if self._client else None
        self.database_id = settings.APPWRITE_DATABASE_ID

    def _ensure_db(self) -> Databases:
        if self._db is None:
            raise AppError("Appwrite not configured — set APPWRITE_ENDPOINT in .env")
        return self._db

    def create_log(self, data: dict) -> dict:
        return self._ensure_db().create_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_ACCESS_LOGS_TABLE_ID,
            document_id="unique()",
            data=data,
        )

    def list_logs(
        self,
        user_id: str,
        pass_id: str | None = None,
        medium: str | None = None,
        result: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        queries = [Query.equal("user_id", user_id)]
        if pass_id:
            queries.append(Query.equal("pass_id", pass_id))
        if medium:
            queries.append(Query.equal("medium", medium))
        if result:
            queries.append(Query.equal("result", result))
        queries.append(Query.order_desc("$createdAt"))
        queries.append(Query.limit(limit))
        queries.append(Query.offset(offset))

        response = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_ACCESS_LOGS_TABLE_ID,
            queries=queries,
        )
        return response.get("documents", []), response.get("total", 0)
