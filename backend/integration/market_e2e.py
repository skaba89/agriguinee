import os
from uuid import uuid4
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from app.passwords import hash_password

def run():
    a,b=uuid4(),uuid4()
    password="CI fixture password 2026"
    with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE ROLE ci_auth LOGIN PASSWORD 'ci-auth-only' IN ROLE agri_auth")
            c.execute("CREATE ROLE ci_runtime LOGIN PASSWORD 'ci-runtime-only' IN ROLE agri_runtime")
            for tid,email in [(a,"a@example.test"),(b,"b@example.test")]:
                uid=uuid4()
                c.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(tid,"Synthetic tenant"))
                c.execute("INSERT INTO agri.users(id,email,password_hash) VALUES (%s,%s,%s)",(uid,email,hash_password(password)))
                c.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,'owner')",(uid,tid))
    with TestClient(app) as c:
        def login(email,tid):
            x=c.post("/api/v1/auth/login",json={"email":email,"password":password,"tenant_id":str(tid)})
            assert x.status_code==200,x.text
            return {"Authorization":"Bearer "+x.json()["access_token"]}
        h,o=login("a@example.test",a),login("b@example.test",b)
        x=c.post("/api/v1/cooperatives",headers=h,json={"name":"Synthetic cooperative","locality":"Kindia"})
        assert x.status_code==201,x.text
        assert len(c.get("/api/v1/cooperatives",headers=h).json())==1
        assert c.get("/api/v1/cooperatives",headers=o).json()==[]
        p=c.post("/api/v1/producers",headers=h,json={"name":"Synthetic producer"})
        assert p.status_code==201,p.text
        path="/api/v1/cooperatives/"+x.json()["id"]+"/members"
        body={"producer_id":p.json()["id"]}
        assert c.post(path,headers=h,json=body).status_code==201
        assert c.post(path,headers=h,json=body).status_code==409
        assert c.post(path,headers=o,json=body).status_code==422
        obs={"country_code":"GN","currency_code":"GNF","market_name":"Synthetic market","product":"Riz","observed_on":"2026-12-10","price_per_kg":"5000","source_reference":"Synthetic CI fixture"}
        assert c.post("/api/v1/market/observations",headers=h,json=obs).status_code==201
        assert len(c.get("/api/v1/market/observations",headers=h).json())==1
        assert c.get("/api/v1/market/observations",headers=o).json()==[]
    print("Cooperative and market observation integration passed")
if __name__=="__main__":
    run()
