
import base64
from fastapi import Request
from fastapi.responses import JSONResponse
import pytest

from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient

from app.crypto.hashing import hash_password
from app.security.client_auth import (
    parse_basic_header,
    authenticate_client
)
from app.db.session import get_db
from app.models.clients import Client, ClientType
from app.services.exceptions import OAuthError


# --------------------------------------------------
# 1. Temporary FastAPI application
# --------------------------------------------------

app = FastAPI()
@app.exception_handler(OAuthError)
async def oauth_exception_handler(request: Request, exc: OAuthError):
    headers = {
        "Cache-Control": "no-store",
        "Pragma": "no-cache"
    }

    auth_header = request.headers.get("Authorization", "")

    if auth_header.lower().startswith("basic ") and exc.status_code == 401:
        headers["WWW-Authenticate"] = "Basic"

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "error_description": exc.description
        },
        headers=headers
    )

@app.post("/test-auth")
async def auth_probe(client=Depends(authenticate_client)):
    return {"client_id": client.client_id}


@app.get("/test-error")
async def error_probe():
    raise OAuthError(
        error="invalid_client",
        description="Client authentication failed",
        status_code=401
    )


# --------------------------------------------------
# 2. Override database dependency
# --------------------------------------------------

@pytest.fixture
def test_client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test:
        yield test

    app.dependency_overrides.clear()


# --------------------------------------------------
# 3. Test client fixtures
# --------------------------------------------------

@pytest.fixture
def public_client(db):
    test_client_record = Client(
        client_id="test-public-client",
        client_name="Test Public Client",
        client_type=ClientType.PUBLIC,
        client_secret_hash=None,
        allowed_scopes=["openid", "profile"],
        allowed_grants=["authorization_code"],
        is_active=True
    )

    db.add(test_client_record)
    db.commit()
    db.refresh(test_client_record)

    return test_client_record


@pytest.fixture
def confidential_client(db):
    test_client_record = Client(
        client_id="test-confidential",
        client_name="Test Confidential Client",
        client_type=ClientType.CONFIDENTIAL,
        client_secret_hash=hash_password("my-test-secret"),
        allowed_scopes=["openid", "profile"],
        allowed_grants=["authorization_code"],
        is_active=True
    )

    db.add(test_client_record)
    db.commit()
    db.refresh(test_client_record)

    return test_client_record


# --------------------------------------------------
# 4. Basic header parsing tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "header, expected",
    [
        ("Basic Y2xpZW50OnNlY3JldA==", ("client", "secret")),
        ("Bearer abc123", None),
        ("Basic invalid-base64", None),
        ("Basic Y2xpZW50", None),
        ("Basic Og==", None),
        (None, None),
        ("", None),
    ]
)
def test_parse_basic_header(header, expected):
    assert parse_basic_header(header) == expected


# --------------------------------------------------
# 5. Public client authentication
# --------------------------------------------------

def test_public_client_authentication(test_client, public_client):
    response = test_client.post(
        "/test-auth",
        data={"client_id": "test-public-client"}
    )

    assert response.status_code == 200
    assert response.json()["client_id"] == "test-public-client"


# --------------------------------------------------
# 6. Confidential client authentication
# --------------------------------------------------

def test_confidential_client_authentication(
    test_client,
    confidential_client
):
    credentials = base64.b64encode(
        b"test-confidential:my-test-secret"
    ).decode("utf-8")

    response = test_client.post(
        "/test-auth",
        headers={
            "Authorization": f"Basic {credentials}"
        }
    )

    assert response.status_code == 200
    assert response.json()["client_id"] == "test-confidential"


# --------------------------------------------------
# 7. OAuth exception handler test
# --------------------------------------------------

def test_oauth_exception_handler(test_client):
    response = test_client.get("/test-error")

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"
    assert response.json()["error_description"] == (
        "Client authentication failed"
    )
    assert response.headers["cache-control"] == "no-store"


# --------------------------------------------------
# 8. Authentication failure tests
# --------------------------------------------------

def test_wrong_client_secret(test_client, confidential_client):
    credentials = base64.b64encode(
        b"test-confidential:wrong-secret"
    ).decode("utf-8")

    response = test_client.post(
        "/test-auth",
        headers={"Authorization": f"Basic {credentials}"}
    )

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"


def test_unknown_client(test_client):
    credentials = base64.b64encode(
        b"unknown-client:any-secret"
    ).decode("utf-8")

    response = test_client.post(
        "/test-auth",
        headers={"Authorization": f"Basic {credentials}"}
    )

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"


def test_inactive_client(test_client, confidential_client):
    confidential_client.is_active = False

    response = test_client.post(
        "/test-auth",
        data={
            "client_id": "test-confidential",
            "client_secret": "my-test-secret"
        }
    )

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"


def test_malformed_basic_header(test_client):
    response = test_client.post(
        "/test-auth",
        headers={"Authorization": "Basic invalid-base64"}
    )

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"


def test_missing_client_id(test_client):
    response = test_client.post(
        "/test-auth",
        data={}
    )

    assert response.status_code == 400
    assert response.json()["error"] == "invalid_request"


def test_secret_in_query_string_is_ignored(
    test_client,
    confidential_client
):
    response = test_client.post(
        "/test-auth?client_secret=my-test-secret",
        data={"client_id": "test-confidential"}
    )

    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"

def test_allowed_grant_type(test_client, public_client):
    response = test_client.post(
        "/test-auth",
        data={
            "client_id": "test-public-client",
            "grant_type": "authorization_code"
        }
    )

    assert response.status_code == 200
    assert response.json()["client_id"] == "test-public-client"

def test_disallowed_grant_type(test_client, public_client):
    response = test_client.post(
        "/test-auth",
        data={
            "client_id": "test-public-client",
            "grant_type": "client_credentials"
        }
    )

    assert response.status_code == 400
    assert response.json()["error"] == "unauthorized_client"