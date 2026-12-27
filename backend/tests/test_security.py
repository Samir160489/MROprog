import pytest

from app.security import create_access_token, decode_access_token, hash_password, verify_password
from app.settings import settings


def test_password_hash_verifies() -> None:
    encoded = hash_password("a-long-test-password")
    assert encoded != "a-long-test-password"
    assert verify_password("a-long-test-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_password_policy_rejects_short_password() -> None:
    with pytest.raises(ValueError):
        hash_password("short")


def test_access_token_round_trip(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "jwt_secret_key", "test-secret-key-with-at-least-32-characters")
    token = create_access_token("42")
    assert decode_access_token(token) == "42"
