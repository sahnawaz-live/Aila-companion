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


class HotelKeyRepository:
    def __init__(self):
        self._client = _get_client()
        self._db = Databases(self._client) if self._client else None
        self.database_id = settings.APPWRITE_DATABASE_ID

    def _ensure_db(self) -> Databases:
        if self._db is None:
            raise AppError("Appwrite not configured — set APPWRITE_ENDPOINT in .env")
        return self._db

    def create_hotel_key(self, data: dict) -> dict:
        return self._ensure_db().create_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_HOTEL_KEYS_TABLE_ID,
            document_id="unique()",
            data=data,
        )

    def get_hotel_key(self, key_id: str) -> dict | None:
        try:
            return self._ensure_db().get_document(
                database_id=self.database_id,
                collection_id=settings.APPWRITE_HOTEL_KEYS_TABLE_ID,
                document_id=key_id,
            )
        except Exception:
            return None

    def get_hotel_key_by_pass(self, pass_id: str) -> dict | None:
        result = self._ensure_db().list_documents(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_HOTEL_KEYS_TABLE_ID,
            queries=[Query.equal("pass_id", pass_id)],
        )
        docs = result.get("documents", [])
        return docs[0] if docs else None

    def update_hotel_key(self, key_id: str, data: dict) -> dict:
        return self._ensure_db().update_document(
            database_id=self.database_id,
            collection_id=settings.APPWRITE_HOTEL_KEYS_TABLE_ID,
            document_id=key_id,
            data=data,
        )
