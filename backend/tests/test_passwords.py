import pytest
from app.passwords import hash_password, verify_password

def test_roundtrip_and_unique_salt():
    p = "test password 123"
    a, b = hash_password(p), hash_password(p)
    assert a != b
    assert verify_password(p, a)
    assert not verify_password("wrong password 123", a)

@pytest.mark.parametrize("value", ["", "invalid", "pbkdf2_sha256$999999999$00$00"])
def test_invalid_hash(value):
    assert not verify_password("test password 123", value)

def test_short_password():
    with pytest.raises(ValueError):
        hash_password("short")
