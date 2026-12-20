import pytest


@pytest.mark.asyncio
async def test_login_register_and_me_workflow(client):
    bad = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@airsense.io", "password": "wrong-password"},
    )
    assert bad.status_code == 401

    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@airsense.io",
            "full_name": "New Analyst",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["role"] == "analyst"

    dup = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@airsense.io",
            "full_name": "New Analyst",
            "password": "StrongPassword123!",
        },
    )
    assert dup.status_code == 409

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "newuser@airsense.io", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "newuser@airsense.io"
