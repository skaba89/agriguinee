import hashlib
import hmac
import secrets
import struct
import base64

def generate_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii")

def code_at(secret:str,counter:int):
    if not 0<=counter<2**64:
        raise ValueError("Invalid counter")
    key=base64.b32decode(secret,casefold=False)
    if len(key)<20:
        raise ValueError("Secret too short")
    digest=hmac.new(key,struct.pack(">Q",counter),hashlib.sha1).digest()
    offset=digest[-1]&15
    value=struct.unpack(">I",digest[offset:offset+4])[0]&0x7fffffff
    return f"{value%1000000:06d}"

def verify(secret:str,code:str,unix_seconds:int,last_counter:int=-1):
    if len(code)!=6 or not code.isascii() or not code.isdecimal() or unix_seconds<0:
        return None
    current=unix_seconds//30
    matches=[]
    for counter in (current-1,current,current+1):
        if counter>=0 and counter>last_counter and hmac.compare_digest(code_at(secret,counter),code):
            matches.append(counter)
    return max(matches) if matches else None
