from app.core.security import (
    UserRole,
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
    token = create_access_token(subject="11111111-1111-1111-1111-111111111111", role=UserRole.LEARNER.value)
    payload = decode_token(token)
    assert payload is not None
    assert payload["type"] == "access"
    assert payload["role"] == "learner"
    assert decode_token("not-a-token") is None
