from fastapi.testclient import TestClient
from app.main import app
from integration.browser_seed import run as seed
import os

def run():
    seed()
    with TestClient(app) as c:
        assert c.get("/api/ready").json()=={"status":"ready"}
        original=os.environ["AGRI_RUNTIME_DSN"]
        try:
            os.environ["AGRI_RUNTIME_DSN"]=os.environ["AGRI_AUTH_DSN"]
            response=c.get("/api/ready")
            assert response.status_code==503,response.text
            assert response.json()=={"detail":"Database unavailable"}
            assert c.get("/api/health").status_code==200
        finally:
            os.environ["AGRI_RUNTIME_DSN"]=original
        assert c.get("/api/ready").status_code==200
if __name__=="__main__":
    run()
