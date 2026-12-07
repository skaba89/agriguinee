from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.market_api import router
from app.connected_api import member
from app.authorization import Membership,Role

def test_access():
    app=FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        assert c.get("/api/v1/market/listings").status_code==401
        assert c.get("/api/v1/market/observations").status_code==401
        app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        assert c.post("/api/v1/market/listings",json={"harvest_id":str(uuid4()),"title":"Riz","quantity_kg":"10","price_gnf_per_kg":5000}).status_code==403
        assert c.post("/api/v1/market/observations",json={"country_code":"GN","currency_code":"GNF","market_name":"Test","product":"Riz","observed_on":"2026-12-07","price_per_kg":"5000","source_reference":"Synthetic fixture"}).status_code==403
