import os
from uuid import uuid4
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from app.passwords import hash_password

def run():
    a,b=uuid4(),uuid4()
    owner,viewer,other=uuid4(),uuid4(),uuid4()
    password="CI fixture password 2026"
    with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE ROLE ci_auth LOGIN PASSWORD 'ci-auth-only' IN ROLE agri_auth")
            c.execute("CREATE ROLE ci_runtime LOGIN PASSWORD 'ci-runtime-only' IN ROLE agri_runtime")
            for tid in (a,b):
                c.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(tid,"Synthetic tenant"))
            for uid,tid,email,role in [(owner,a,"owner@example.test","owner"),(viewer,a,"viewer@example.test","viewer"),(other,b,"other@example.test","owner")]:
                c.execute("INSERT INTO agri.users(id,email,password_hash) VALUES (%s,%s,%s)",(uid,email,hash_password(password)))
                c.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,%s)",(uid,tid,role))
    with TestClient(app) as c:
        def login(email,tid):
            x=c.post("/api/v1/auth/login",json={"email":email,"password":password,"tenant_id":str(tid)})
            assert x.status_code==200,x.text
            return {"Authorization":"Bearer "+x.json()["access_token"]}
        assert c.get("/api/v1/farms").status_code==401
        h=login("owner@example.test",a)
        v=login("viewer@example.test",a)
        o=login("other@example.test",b)
        x=c.post("/api/v1/producers",headers=h,json={"name":"Synthetic producer"})
        assert x.status_code==201,x.text
        pid=x.json()["id"]
        payload={"producer_id":pid,"name":"Synthetic farm","locality":"Kindia","area_hectares":2}
        x=c.post("/api/v1/farms",headers=h,json=payload)
        assert x.status_code==201,x.text
        assert len(c.get("/api/v1/farms",headers=h).json())==1
        assert c.get("/api/v1/farms",headers=o).json()==[]
        assert c.post("/api/v1/farms",headers=o,json=payload).status_code==422
        assert c.post("/api/v1/producers",headers=v,json={"name":"Denied"}).status_code==403
        assert c.post("/api/v1/auth/logout",headers=h).status_code==204
        assert c.get("/api/v1/auth/me",headers=h).status_code==401
    print("Real PostgreSQL API integration passed")
if __name__=="__main__":
    run()
