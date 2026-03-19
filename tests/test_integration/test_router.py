import pytest


@pytest.mark.asyncio
async def test_integration_requires_api_key(client):
    response = await client.post(
        "/internal/v1/keys/issue",
        json={},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_integration_wrong_api_key(client):
    response = await client.post(
        "/internal/v1/keys/issue",
        json={},
        headers={"X-API-Key": "wrong-key"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_integration_valid_key_invalid_body(client, integration_headers):
    response = await client.post(
        "/internal/v1/keys/issue",
        json={},
        headers=integration_headers,
    )
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_integration_revoke_requires_key(client):
    response = await client.post(
        "/internal/v1/passes/revoke",
        json={"pass_id": "p1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_integration_extend_requires_key(client):
    response = await client.post(
        "/internal/v1/passes/extend",
        json={"pass_id": "p1", "new_valid_until": "2026-12-31T00:00:00Z"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_integration_get_user_passes_requires_key(client):
    response = await client.get("/internal/v1/users/user-1/passes")
    assert response.status_code == 401
