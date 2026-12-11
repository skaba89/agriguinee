import os
from uuid import uuid4
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from integration.browser_seed import run as seed

def run():
    seed()
    tid="00000000-0000-0000-0000-000000000081"
    with TestClient(app) as c:
        login=c.post("/api/v1/auth/login",json={"email":"browser@example.test","password":"Synthetic browser password","tenant_id":tid})
        assert login.status_code==200,login.text
        h={"Authorization":"Bearer "+login.json()["access_token"]}
        def create(path,body):
            r=c.post("/api/v1/"+path,json=body,headers=h)
            assert r.status_code==201,r.text
            return r.json()["id"]
        p=create("producers",{"name":"Synthetic geo producer"})
        f=create("farms",{"producer_id":p,"name":"Synthetic farm","locality":"Kindia","area_hectares":2})
        key=create("plots",{"farm_id":f,"name":"Synthetic plot","geometry":{"type":"Polygon","coordinates":[[[-13,9],[-12.999,9],[-12.999,9.001],[-13,9.001],[-13,9]]]}})
        path="/api/v1/plots/"+key+"/metrics"
        assert c.get(path).status_code==401
        result=c.get(path,headers=h)
        assert result.status_code==200,result.text
        m=result.json()
        assert 1.1<m["area_hectares"]<1.4,m
        assert 400<m["perimeter_m"]<500,m
        assert m["representative_point"]["type"]=="Point"
        assert c.get("/api/v1/plots/"+str(uuid4())+"/metrics",headers=h).status_code==404
        other=str(uuid4())
        with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
            conn.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(other,"Other synthetic tenant"))
            conn.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,'owner')",("00000000-0000-0000-0000-000000000082",other))
        second=c.post("/api/v1/auth/login",json={"email":"browser@example.test","password":"Synthetic browser password","tenant_id":other})
        assert second.status_code==200,second.text
        assert c.get(path,headers={"Authorization":"Bearer "+second.json()["access_token"]}).status_code==404
        print("Geospatial metrics:",m)
if __name__=="__main__":
    run()
