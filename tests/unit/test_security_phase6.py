from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_bcrypt_hash_and_verify():
    hashed = hash_password("StrongPass123!")
    assert hashed != "StrongPass123!"
    assert verify_password("StrongPass123!", hashed) is True
    assert verify_password("WrongPass!", hashed) is False


def test_jwt_encode_and_decode():
    token = create_access_token(user_id=42)
    assert decode_access_token(token) == 42
    assert decode_access_token("invalid.token.value") is None
