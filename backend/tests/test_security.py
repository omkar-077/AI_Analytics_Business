"""Unit tests for security utilities."""

import pytest

from app.authentication.security import (
    create_access_token,
    hash_password,
    hash_token,
    verify_password,
    decode_token,
    verify_token_type,
)


def test_hash_and_verify_password() -> None:
    """Password hashing and verification work correctly."""
    password = "SecurePass123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPass123", hashed) is False


def test_create_and_decode_access_token() -> None:
    """JWT access tokens can be created and decoded."""
    from uuid import uuid4

    user_id = uuid4()
    token = create_access_token(subject=user_id, role="viewer")
    payload = decode_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["role"] == "viewer"
    assert verify_token_type(payload, "access") is True


def test_hash_token_deterministic() -> None:
    """Token hashing is deterministic."""
    token = "test-refresh-token-value"
    assert hash_token(token) == hash_token(token)
    assert hash_token(token) != hash_token("different-token")
