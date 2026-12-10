import os
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import median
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
        headers={"Authorization":"Bearer "+login.json()["access_token"]}
        def request(i):
            start=time.perf_counter()
            response=c.get(("/api/v1/indicators","/api/v1/farms","/api/v1/producers")[i%3],headers=headers)
            assert response.status_code==200,response.text
            return (time.perf_counter()-start)*1000
        start=time.perf_counter()
        with ThreadPoolExecutor(max_workers=8) as pool:
            durations=sorted(pool.map(request,range(120)))
        elapsed=time.perf_counter()-start
        p95=durations[113]
        print(f"requests=120 workers=8 errors=0 p50_ms={median(durations):.1f} p95_ms={p95:.1f} throughput={120/elapsed:.1f}")
        assert p95<5000,"CI regression ceiling exceeded"
if __name__=="__main__":
    run()
