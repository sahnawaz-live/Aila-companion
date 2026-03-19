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


class DeviceRepository:
    def __init__(self):
        self._client = _get_client()
        self._db = Databases(self._client) if self._client else None
        self.database_id = settings.APPWRITE_DATABASE_ID

    def _ensure_db(self) -> Databases:
        if self._db is None:
            raise AppError("Appwrite not configured — set APPWRITE_ENDPOINT in .env")
        return self._db

    def create_pairing_session(self, data: dict) -> dict:
        return self._ensure_db().create_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PAIRING_SESSIONS_TABLE_ID,
            document_id="unique()",
            data=data,
        )

    def get_pairing_session_by_code(self, pairing_code: str) -> dict | None:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PAIRING_SESSIONS_TABLE_ID,
            queries=[
                Query.equal("pairing_code", pairing_code),
                Query.equal("status", "pending"),
            ],
        )
        docs = result.get("documents", [])
        return docs[0] if docs else None

    def update_pairing_session(self, session_id: str, data: dict) -> dict:
        return self._ensure_db().update_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_PAIRING_SESSIONS_TABLE_ID,
            document_id=session_id,
            data=data,
        )

    def create_device(self, data: dict) -> dict:
        return self._ensure_db().create_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_DEVICES_TABLE_ID,
            document_id="unique()",
            data=data,
        )

    def get_device(self, device_id: str) -> dict | None:
        try:
            return self._ensure_db().get_document(
                database_id=self.database_id,
                collection_id=settings.APPWRITE_DEVICES_TABLE_ID,
                document_id=device_id,
            )
        except Exception:
            return None

    def list_devices_by_user(self, user_id: str) -> list[dict]:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_DEVICES_TABLE_ID,
            queries=[
                Query.equal("user_id", user_id),
                Query.not_equal("status", "revoked"),
            ],
        )
        return result.get("documents", [])

    def update_device(self, device_id: str, data: dict) -> dict:
        return self._ensure_db().update_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_DEVICES_TABLE_ID,
            document_id=device_id,
            data=data,
        )
