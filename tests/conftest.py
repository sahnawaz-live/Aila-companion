import os
import sys
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

# Ensure src is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# Set required env vars before importing app
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-testing-only")
os.environ.setdefault("MASTER_ENCRYPTION_KEY", "test-master-key-32bytes!!")
os.environ.setdefault("INTEGRATION_API_KEY", "test-integration-key")
os.environ.setdefault("APPWRITE_ENDPOINT", "https://test.appwrite.io/v1")
os.environ.setdefault("APPWRITE_PROJECT_ID", "test-project")
os.environ.setdefault("APPWRITE_API_KEY", "test-api-key")
os.environ.setdefault("APPWRITE_DATABASE_ID", "test-db")

from apps.core.security import create_device_token
from apps.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
def device_token():
    return create_device_token(device_id="test-device-001", user_id="test-user-001")


@pytest.fixture
def device_auth_headers(device_token):
    return {"Authorization": f"Bearer {device_token}"}


@pytest.fixture
def integration_headers():
    return {"X-API-Key": "test-integration-key"}


@pytest.fixture
def mock_appwrite_db():
    """Provides a mock Appwrite Databases instance."""
    with patch("appwrite.services.databases.Databases") as mock_cls:
        mock_db = MagicMock()
        mock_cls.return_value = mock_db
        yield mock_db
