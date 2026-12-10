import base64
from app.totp import code_at,verify,generate_secret

SECRET=base64.b32encode(b"12345678901234567890").decode()
def test_rfc_vector_and_replay():
    assert code_at(SECRET,1)=="287082"
    assert verify(SECRET,"287082",59)==1
    assert verify(SECRET,"287082",59,last_counter=1) is None
    assert verify(SECRET,"abcdef",59) is None
    assert verify(SECRET,"287082",180) is None

def test_secret():
    assert len(base64.b32decode(generate_secret()))==20
