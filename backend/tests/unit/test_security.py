"""Unit tests: password hashing and JWT helpers."""

import pytest
import jwt

from backend.app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


@pytest.mark.unit
@pytest.mark.backend
def test_hash_and_verify_password() -> None:
    hashed = hash_password("password123")
    assert hashed != "password123"
    assert verify_password("password123", hashed) is True
    assert verify_password("wrong", hashed) is False


@pytest.mark.unit
@pytest.mark.backend
def test_jwt_roundtrip() -> None:
    token = create_access_token("alice", extra={"role": "user"})
    payload = decode_access_token(token)
    assert payload["sub"] == "alice"
    assert payload["role"] == "user"


@pytest.mark.unit
@pytest.mark.backend
def test_jwt_rejects_tampered_token() -> None:
    token = create_access_token("alice")
    bad = token[:-4] + "xxxx"
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(bad)
