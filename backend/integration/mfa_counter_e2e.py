import os
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID
import psycopg
from app.connections import connection
from app.mfa_state import consume_counter
from integration.browser_seed import run as seed

def run():
    seed()
    uid=UUID("00000000-0000-0000-0000-000000000082")
    with connection("auth") as conn:
        with conn.cursor() as c:
            c.execute("INSERT INTO agri.mfa_totp_state(user_id,encrypted_secret,key_version) VALUES (%s,%s,1)",(uid,b"synthetic fixture only"+b"0"*28))
    def attempt(_):
        with connection("auth") as conn:
            with conn.cursor() as c:
                return consume_counter(c,uid,100)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(attempt,range(16)))
    assert sum(results)==1,results
    with connection("auth") as conn:
        with conn.cursor() as c:
            assert not consume_counter(c,uid,99)
            assert consume_counter(c,uid,101)
    with connection("runtime") as conn:
        with conn.cursor() as c:
            c.execute("SELECT has_table_privilege(current_user,'agri.mfa_totp_state','SELECT')")
            assert c.fetchone()[0] is False
    print("MFA counter: 16 concurrent attempts, exactly one accepted")
if __name__=="__main__":
    run()
