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


class WalletRepository:
    def __init__(self):
        self._client = _get_client()
        self._db = Databases(self._client) if self._client else None
        self.database_id = settings.APPWRITE_DATABASE_ID

    def _ensure_db(self) -> Databases:
        if self._db is None:
            raise AppError("Appwrite not configured — set APPWRITE_ENDPOINT in .env")
        return self._db

    def create_pass(self, data: dict) -> dict:
        return self._ensure_db().create_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            document_id="unique()",
            data=data,
        )

    def get_pass(self, pass_id: str) -> dict | None:
        try:
            return self._ensure_db().get_document(
                database_id=self.database_id,
                collection_id=settings.APPWRITE_PASSES_TABLE_ID,
                document_id=pass_id,
            )
        except Exception:
            return None

    def list_passes_by_device(self, device_id: str) -> list[dict]:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            queries=[
                Query.equal("device_id", device_id),
                Query.not_equal("status", "revoked"),
            ],
        )
        return result.get("documents", [])

    def list_passes_by_user(self, user_id: str) -> list[dict]:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            queries=[Query.equal("user_id", user_id)],
        )
        return result.get("documents", [])

    def list_passes_updated_since(
        self, device_id: str, since: str
    ) -> list[dict]:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            queries=[
                Query.equal("device_id", device_id),
                Query.greater_than("$updatedAt", since),
            ],
        )
        return result.get("documents", [])

    def update_pass(self, pass_id: str, data: dict) -> dict:
        return self._ensure_db().update_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            document_id=pass_id,
            data=data,
        )

    def delete_pass(self, pass_id: str) -> None:
        self._ensure_db().delete_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PASSES_TABLE_ID,
            document_id=pass_id,
        )
