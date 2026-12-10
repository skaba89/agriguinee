import os
import psycopg
from app.passwords import hash_password

def run():
    tid="00000000-0000-0000-0000-000000000081"
    uid="00000000-0000-0000-0000-000000000082"
    with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE ROLE ci_auth LOGIN PASSWORD 'ci-auth-only' IN ROLE agri_auth")
            c.execute("CREATE ROLE ci_runtime LOGIN PASSWORD 'ci-runtime-only' IN ROLE agri_runtime")
            c.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(tid,"Synthetic browser tenant"))
            c.execute("INSERT INTO agri.users(id,email,password_hash) VALUES (%s,%s,%s)",(uid,"browser@example.test",hash_password("Synthetic browser password")))
            c.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,'owner')",(uid,tid))
if __name__=="__main__":
    run()
