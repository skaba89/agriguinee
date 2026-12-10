import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from app.passwords import hash_password

def run():
    tid,uid=uuid4(),uuid4()
    password="CI fixture password 2026"
    with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE ROLE ci_auth LOGIN PASSWORD 'ci-auth-only' IN ROLE agri_auth")
            c.execute("CREATE ROLE ci_runtime LOGIN PASSWORD 'ci-runtime-only' IN ROLE agri_runtime")
            c.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(tid,"Synthetic tenant"))
            c.execute("INSERT INTO agri.users(id,email,password_hash) VALUES (%s,%s,%s)",(uid,"offline@example.test",hash_password(password)))
            c.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,'owner')",(uid,tid))
    with TestClient(app) as c:
        login=c.post("/api/v1/auth/login",json={"email":"offline@example.test","password":password,"tenant_id":str(tid)})
        assert login.status_code==200,login.text
        headers={"Authorization":"Bearer "+login.json()["access_token"]}
        body={"operation_id":str(uuid4()),"created_at":"2026-12-10T06:00:00Z","resource":"producer","action":"create","payload":{"name":"Offline synthetic producer"}}
        assert c.post("/api/v1/offline/operations",json=body).status_code==401
        def submit(_):
            with TestClient(app) as client:
                response=client.post("/api/v1/offline/operations",headers=headers,json=body)
                assert response.status_code==200,response.text
                return response.json()["producer_id"]
        with ThreadPoolExecutor(max_workers=4) as pool:
            keys=list(pool.map(submit,range(8)))
        assert len(set(keys))==1
        assert len(c.get("/api/v1/producers",headers=headers).json())==1
        changed={**body,"payload":{"name":"Changed"}}
        assert c.post("/api/v1/offline/operations",headers=headers,json=changed).status_code==409
    print("Offline concurrent replay passed")
if __name__=="__main__":
    run()
