import uuid
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings
from app.utils.permissions import SYSTEM_ROLE_PERMISSIONS
from tests.factories import auth_headers

LOGIN_URL = "/api/v1/auth/login"
REFRESH_URL = "/api/v1/auth/refresh"
ME_URL = "/api/v1/auth/me"


def _forge_token(*, sub: str, token_type: str, exp_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": sub, "type": token_type, "iat": now, "exp": now + exp_delta, "tenant_id": None}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


async def test_login_success(client, tenant_a, admin_a):
    resp = await client.post(
        LOGIN_URL,
        json={"email": "admin@tenant-a.example.com", "password": "Password123!"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["refresh_token"]


async def test_login_invalid_password(client, tenant_a, admin_a):
    resp = await client.post(
        LOGIN_URL,
        json={"email": "admin@tenant-a.example.com", "password": "wrong-password"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 401


async def test_login_unknown_email_does_not_leak_existence(client, tenant_a):
    resp = await client.post(
        LOGIN_URL,
        json={"email": "nobody@tenant-a.example.com", "password": "whatever123"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    assert resp.status_code == 401


async def test_login_without_resolvable_tenant_is_422(client):
    resp = await client.post(LOGIN_URL, json={"email": "a@b.com", "password": "whatever123"})
    assert resp.status_code == 422


async def test_login_unknown_tenant_slug_is_404(client):
    resp = await client.post(
        LOGIN_URL,
        json={"email": "a@b.com", "password": "whatever123"},
        headers={"X-Tenant-Slug": "does-not-exist"},
    )
    assert resp.status_code == 404


async def test_refresh_token_flow(client, tenant_a, admin_a):
    login_resp = await client.post(
        LOGIN_URL,
        json={"email": "admin@tenant-a.example.com", "password": "Password123!"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    refresh_token = login_resp.json()["refresh_token"]

    refresh_resp = await client.post(REFRESH_URL, json={"refresh_token": refresh_token})
    assert refresh_resp.status_code == 200
    new_access_token = refresh_resp.json()["access_token"]
    assert new_access_token

    me_resp = await client.get(ME_URL, headers={"Authorization": f"Bearer {new_access_token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "admin@tenant-a.example.com"


async def test_refresh_rejects_an_access_token(client, tenant_a, admin_a):
    login_resp = await client.post(
        LOGIN_URL,
        json={"email": "admin@tenant-a.example.com", "password": "Password123!"},
        headers={"X-Tenant-Slug": tenant_a.slug},
    )
    access_token = login_resp.json()["access_token"]

    resp = await client.post(REFRESH_URL, json={"refresh_token": access_token})
    assert resp.status_code == 401


async def test_me_requires_authentication(client):
    resp = await client.get(ME_URL)
    assert resp.status_code == 401


async def test_expired_jwt_returns_401_not_500(client, admin_a):
    expired = _forge_token(sub=str(admin_a.id), token_type="access", exp_delta=timedelta(minutes=-1))
    resp = await client.get(ME_URL, headers={"Authorization": f"Bearer {expired}"})
    assert resp.status_code == 401


async def test_garbage_token_returns_401_not_500(client):
    resp = await client.get(ME_URL, headers={"Authorization": "Bearer not-a-real-jwt"})
    assert resp.status_code == 401


async def test_unknown_user_id_in_valid_token_returns_401(client):
    forged = _forge_token(sub=str(uuid.uuid4()), token_type="access", exp_delta=timedelta(minutes=5))
    resp = await client.get(ME_URL, headers={"Authorization": f"Bearer {forged}"})
    assert resp.status_code == 401


async def test_me_returns_expected_permissions_for_admin(client, admin_a):
    resp = await client.get(ME_URL, headers=auth_headers(admin_a))
    assert resp.status_code == 200
    body = resp.json()
    assert set(body["permissions"]) == set(SYSTEM_ROLE_PERMISSIONS["tenant_admin"])
