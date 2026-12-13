
import pytest

from app.models.clients import Client
from app.models.client_redirect_uri import ClientRedirectUri
from app.security.validation import (
    is_redirect_uri_registered,
    parse_scope,
    scopes_allowed,
)


@pytest.fixture
def sample_client():
    client = Client(
        client_id="test-client",
        client_name="Test Client",
        allowed_scopes=["openid", "profile", "email"],
    )

    client.redirect_uris = [
        ClientRedirectUri(redirect_uri="http://localhost:3000/callback"),
        ClientRedirectUri(redirect_uri="https://mytask.com/callback"),
    ]

    return client


# 1. Redirect URI validation

@pytest.mark.parametrize(
    "uri, expected",
    [
        ("http://localhost:3000/callback", True),
        ("https://mytask.com/callback", True),
        ("http://localhost:3000/callback/", False),
        ("http://localhost:4000/callback", False),
        ("http://attacker.com/callback", False),
        ("http://localhost:3000/callback/attacker", False),
        ("http://localhost:3000/CALLBACK", False),
        ("http://localhost:3000/callback?next=attacker", False),
        ("http://localhost:3000/callback#fragment", False),
        ("", False),
        (None, False),
    ],
)
def test_is_redirect_uri_registered(sample_client, uri, expected):
    assert is_redirect_uri_registered(sample_client, uri) is expected


# 2. Scope parsing

@pytest.mark.parametrize(
    "scope, expected",
    [
        ("openid profile email", {"openid", "profile", "email"}),
        ("openid  profile email", {"openid", "profile", "email"}),
        ("openid profile openid", {"openid", "profile"}),
        ("", set()),
        ("   ", set()),
    ],
)
def test_parse_scope(scope, expected):
    assert set(parse_scope(scope)) == expected


# 3. Scope authorization

@pytest.mark.parametrize(
    "requested, expected",
    [
        (["openid"], True),
        (["openid", "profile"], True),
        (["openid", "profile", "email"], True),
        (["openid", "admin"], False),
        (["admin"], False),
        ([], True),
    ],
)
def test_scopes_allowed(sample_client, requested, expected):
    assert scopes_allowed(sample_client, requested) is expected
