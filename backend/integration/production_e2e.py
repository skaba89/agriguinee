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
        def create(path,body,headers):
            x=c.post("/api/v1/"+path,json=body,headers=headers)
            assert x.status_code==201,x.text
            return x.json()["id"]
        h,o=login("a@example.test",a),login("b@example.test",b)
        pid=create("producers",{"name":"Synthetic producer"},h)
        fid=create("farms",{"producer_id":pid,"name":"Synthetic farm","locality":"Kindia","area_hectares":2},h)
        polygon={"type":"Polygon","coordinates":[[[-13,9],[-12.999,9],[-12.999,9.001],[-13,9.001],[-13,9]]]}
        body={"farm_id":fid,"name":"Synthetic plot","geometry":polygon}
        plot=create("plots",body,h)
        assert c.get("/api/v1/plots",headers=h).json()[0]["geometry"]["type"]=="MultiPolygon"
        assert c.get("/api/v1/plots",headers=o).json()==[]
        assert c.post("/api/v1/plots",headers=o,json=body).status_code==422
        harvest={"plot_id":plot,"crop":"Riz","harvested_on":"2026-12-07","quantity_kg":"12.345"}
        create("harvests",harvest,h)
        assert len(c.get("/api/v1/harvests",headers=h).json())==1
        assert c.get("/api/v1/harvests",headers=o).json()==[]
        assert c.post("/api/v1/harvests",headers=o,json=harvest).status_code==422
    print("Production API integration passed")
if __name__=="__main__":
    run()
