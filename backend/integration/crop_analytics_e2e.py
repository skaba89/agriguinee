import os
from decimal import Decimal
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
        p=create("producers",{"name":"Synthetic analytics"})
        f=create("farms",{"producer_id":p,"name":"Synthetic farm","locality":"Kindia","area_hectares":2})
        plot=create("plots",{"farm_id":f,"name":"Synthetic plot","geometry":{"type":"Polygon","coordinates":[[[-13,9],[-12.999,9],[-12.999,9.001],[-13,9.001],[-13,9]]]}})
        for crop,day,kg in [("Riz","2026-12-01","10.125"),("Riz","2026-12-02","20.250"),("Fonio","2026-12-03","5.500"),("Riz","2026-11-30","99")]:
            create("harvests",{"plot_id":plot,"crop":crop,"harvested_on":day,"quantity_kg":kg})
        path="/api/v1/analytics/crops?start=2026-12-01&end=2026-12-31"
        assert c.get(path).status_code==401
        result=c.get(path,headers=h)
        assert result.status_code==200,result.text
        rows=result.json()
        assert [(x["crop"],x["harvest_count"],Decimal(x["quantity_kg"])) for x in rows]==[("Riz",2,Decimal("30.375")),("Fonio",1,Decimal("5.500"))],rows
        other=str(uuid4())
        with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
            conn.execute("INSERT INTO agri.tenants VALUES (%s,%s)",(other,"Other synthetic tenant"))
            conn.execute("INSERT INTO agri.memberships(user_id,tenant_id,role) VALUES (%s,%s,'owner')",("00000000-0000-0000-0000-000000000082",other))
        second=c.post("/api/v1/auth/login",json={"email":"browser@example.test","password":"Synthetic browser password","tenant_id":other})
        assert second.status_code==200
        assert c.get(path,headers={"Authorization":"Bearer "+second.json()["access_token"]}).json()==[]
    print("Crop analytics: decimal totals, period boundaries and tenant isolation passed")
if __name__=="__main__":
    run()
