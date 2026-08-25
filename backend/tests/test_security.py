import uuid

from jose import JWTError

from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)


def test_password_hash_roundtrip():
    hashed = hash_password("password123")
    assert hashed != "password123"
    assert verify_password("password123", hashed)
    assert not verify_password("wrong", hashed)


def test_token_hash_is_sha256():
    assert len(hash_token("abc")) == 64
    assert hash_token("abc") == hash_token("abc")
    assert hash_token("abc") != hash_token("abd")


def test_access_token_payload():
    user_id = uuid.UUID("11111111-1111-1111-1111-111111111111")
    token = create_access_token(user_id)
    payload = decode_token(token)
    assert payload["type"] == "access"
    assert payload["sub"] == str(user_id)
    try:
        decode_token("not-a-token")
        raise AssertionError("expected JWTError")
    except JWTError:
        pass
