import os
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from integration.browser_seed import run as seed

def run():
    seed()
    tid="00000000-0000-0000-0000-000000000081"
    with psycopg.connect(os.environ["AGRI_ADMIN_DSN"]) as conn:
        with conn.cursor() as c:
            c.execute("INSERT INTO agri.producers(tenant_id,id,name) SELECT %s,gen_random_uuid(),'Synthetic '||i FROM generate_series(1,10000) i",(tid,))
            c.execute("ANALYZE agri.producers")
    with TestClient(app) as c:
        x=c.post("/api/v1/auth/login",json={"email":"browser@example.test","password":"Synthetic browser password","tenant_id":tid})
        assert x.status_code==200,x.text
        headers={"Authorization":"Bearer "+x.json()["access_token"]}
        assert c.get("/api/v1/indicators",headers=headers).json()["producers"]==10000
        assert len(c.get("/api/v1/producers?limit=100&offset=9900",headers=headers).json())==100
        assert c.get("/api/v1/producers?limit=100&offset=10000",headers=headers).json()==[]
        def request(i):
            start=time.perf_counter()
            result=c.get("/api/v1/indicators" if i%2 else "/api/v1/producers?limit=100&offset=9900",headers=headers)
            assert result.status_code==200,result.text
            return (time.perf_counter()-start)*1000
        start=time.perf_counter()
        with ThreadPoolExecutor(max_workers=8) as pool:
            durations=sorted(pool.map(request,range(120)))
        elapsed=time.perf_counter()-start
        p95=durations[113]
        print(f"rows=10000 requests=120 workers=8 errors=0 p95_ms={p95:.1f} throughput={120/elapsed:.1f}")
        assert p95<5000
if __name__=="__main__":
    run()
