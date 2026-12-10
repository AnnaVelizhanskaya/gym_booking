from datetime import datetime, timedelta, timezone
from jose import jwt
from app.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.config import settings

def test_hash_password():
    hashed = hash_password("secret")
    assert hashed != "secret"
    assert len(hashed) > 20

def test_verify_password_correct():
    hashed = hash_password("secret")
    assert verify_password("secret", hashed) is True

def test_verify_password_incorrect():
    hashed = hash_password("secret")
    assert verify_password("wrong", hashed) is False

def test_verify_password_invalid_hash():
    assert verify_password("secret", "invalid_hash_string") is False

def test_create_access_token():
    token = create_access_token({"sub": "testuser"})
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == "testuser"
    assert payload["type"] == "access"

def test_create_refresh_token():
    token = create_refresh_token({"sub": "testuser"})
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == "testuser"
    assert payload["type"] == "refresh"

def test_decode_valid_token():
    token = create_access_token({"sub": "testuser"})
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "testuser"

def test_decode_invalid_token():
    assert decode_token("invalid.token.string") is None

def test_decode_expired_token():
    expire = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode({"sub": "test", "exp": expire, "type": "access"}, settings.secret_key, algorithm=settings.algorithm)
    assert decode_token(token) is None

def test_decode_wrong_signature():
    token = jwt.encode({"sub": "test", "type": "access"}, "wrong_secret", algorithm=settings.algorithm)
    assert decode_token(token) is None

def test_decode_wrong_algorithm():
    token = jwt.encode({"sub": "test"}, settings.secret_key, algorithm="HS512")
    assert decode_token(token) is None

def test_decode_missing_sub():
    token = create_access_token({"role": "admin"})
    payload = decode_token(token)
    assert payload is not None
    assert "sub" not in payload