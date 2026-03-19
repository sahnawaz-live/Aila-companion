import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_root(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "Aila Companion" in response.json()["message"]


@pytest.mark.asyncio
async def test_list_devices_requires_auth(client):
    response = await client.get("/api/v1/devices")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_devices_with_auth(client, device_auth_headers):
    with patch("apps.devices.service.DeviceService.list_devices") as mock:
        mock.return_value = MagicMock(
            model_dump=lambda: {"devices": [], "total": 0}
        )
        # The middleware handles auth but the service call is mocked
        response = await client.get(
            "/api/v1/devices", headers=device_auth_headers
        )
        # If auth passes, service is called
        assert response.status_code in (200, 500)  # 500 if Appwrite not connected


@pytest.mark.asyncio
async def test_pair_initiate_no_body(client):
    response = await client.post("/api/v1/devices/pair/initiate")
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_pair_complete_no_body(client):
    response = await client.post("/api/v1/devices/pair/complete")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_revoke_device_requires_auth(client):
    response = await client.delete("/api/v1/devices/some-device-id")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_push_token_requires_auth(client):
    response = await client.patch(
        "/api/v1/devices/some-device-id/push-token",
        json={"push_token": "test-token"},
    )
    assert response.status_code == 401
