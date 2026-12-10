import os
from uuid import uuid4
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from app.passwords import hash_password

def run():
    a,b=uuid4(),uuid4()
    password="Synthetic trace password"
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
        def create(path,body):
            x=c.post("/api/v1/"+path,json=body,headers=h)
            assert x.status_code==201,x.text
            return x.json()["id"]
        producer=create("producers",{"name":"Synthetic producer"})
        farm=create("farms",{"producer_id":producer,"name":"Synthetic farm","locality":"Kindia","area_hectares":2})
        plot=create("plots",{"farm_id":farm,"name":"Synthetic plot","geometry":{"type":"Polygon","coordinates":[[[-13,9],[-12.999,9],[-12.999,9.001],[-13,9.001],[-13,9]]]}})
        harvest=create("harvests",{"plot_id":plot,"crop":"Riz","harvested_on":"2026-12-10","quantity_kg":"120"})
        batch=create("trace/batches",{"harvest_id":harvest})
        event={"batch_id":batch,"event":"harvested","occurred_at":"2026-12-10T10:00:00Z","location":"Kindia"}
        create("trace/events",event)
        create("trace/events",{**event,"event":"stored","occurred_at":"2026-12-10T11:00:00Z"})
        path="/api/v1/trace/batches/"+batch+"/events"
        assert [x["event"] for x in c.get(path,headers=h).json()]==["harvested","stored"]
        assert c.get(path,headers=o).json()==[]
        assert c.post("/api/v1/trace/events",json=event,headers=o).status_code==422
        listing={"harvest_id":harvest,"title":"Synthetic rice","quantity_kg":"50","price_gnf_per_kg":5000}
        create("market/listings",listing)
        assert c.get("/api/v1/market/listings",headers=h).json()[0]["status"]=="draft"
        assert c.get("/api/v1/market/listings",headers=o).json()==[]
        assert c.post("/api/v1/market/listings",json=listing,headers=o).status_code==422
        kpis=c.get("/api/v1/indicators",headers=h).json()
        assert kpis["producers"]==1 and kpis["harvests"]==1
        assert c.get("/api/v1/indicators",headers=o).json()["producers"]==0
    print("Trace, private listing and indicator isolation passed")
if __name__=="__main__":
    run()
