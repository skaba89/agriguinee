import hashlib
import hmac
import secrets

ITERATIONS = 600_000

def hash_password(password: str) -> str:
    if not 12 <= len(password) <= 128:
        raise ValueError("Password length must be 12–128 characters")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"

def verify_password(password: str, encoded: str) -> bool:
    if not 12 <= len(password) <= 128:
        return False
    try:
        algorithm, rounds, salt, digest = encoded.split("$")
        if algorithm != "pbkdf2_sha256" or int(rounds) != ITERATIONS:
            return False
        raw_salt, expected = bytes.fromhex(salt), bytes.fromhex(digest)
        if len(raw_salt) != 16 or len(expected) != 32:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), raw_salt, ITERATIONS)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, AttributeError):
        return False
