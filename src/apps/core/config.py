from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
env_path = BASE_DIR / ".env"

if not env_path.exists():
    env_path = Path(__file__).resolve().parent.parent / ".env"

load_dotenv(str(env_path), override=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(env_path), case_sensitive=True, extra="allow"
    )

    LOG_LEVEL: str = "INFO"
    ENVIRONMENT: str = "development"

    # Appwrite
    APPWRITE_ENDPOINT: str = ""
    APPWRITE_PROJECT_ID: str = ""
    APPWRITE_API_KEY: str = ""
    APPWRITE_SELF_SIGNED: bool = False
    APPWRITE_DATABASE_ID: str = ""
    APPWRITE_DEVICES_TABLE_ID: str = "devices"
    APPWRITE_PASSES_TABLE_ID: str = "passes"
    APPWRITE_HOTEL_KEYS_TABLE_ID: str = "hotel_keys"
    APPWRITE_TRANSIT_TICKETS_TABLE_ID: str = "transit_tickets"
    APPWRITE_QR_ACCESS_TABLE_ID: str = "qr_access_codes"
    APPWRITE_NFC_TOKENS_TABLE_ID: str = "nfc_tokens"
    APPWRITE_BLE_SESSIONS_TABLE_ID: str = "ble_sessions"
    APPWRITE_ACCESS_LOGS_TABLE_ID: str = "access_logs"
    APPWRITE_PAIRING_SESSIONS_TABLE_ID: str = "pairing_sessions"

    # Security
    MASTER_ENCRYPTION_KEY: str = ""
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"
    DEVICE_TOKEN_EXPIRY_DAYS: int = 90

    # Service-to-service
    INTEGRATION_API_KEY: str = ""
    AILA_BACKEND_URL: str = ""

    # QR
    QR_ROTATION_INTERVAL: int = 30

    # Redis
    REDIS_URL: str = ""


settings = Settings()
