from datetime import datetime,timezone
from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import weather_api as api
from app.authorization import Membership,Role
from app.weather import WeatherObservation

def test_weather_gate(monkeypatch):
    app=FastAPI()
    app.include_router(api.router)
    with TestClient(app) as c:
        path="/api/v1/weather/current?latitude=9.5&longitude=-13.6"
        assert c.get(path).status_code==401
        app.dependency_overrides[api.member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        monkeypatch.delenv("AGRI_ENABLE_WEATHER",raising=False)
        assert c.get(path).status_code==503
        monkeypatch.setenv("AGRI_ENABLE_WEATHER","1")
        monkeypatch.setattr(api,"fetch_current",lambda *a:WeatherObservation(provider="Synthetic fixture",observed_at=datetime.now(timezone.utc),latitude=9.5,longitude=-13.6,temperature_c=28,humidity_percent=70,precipitation_mm=0))
        assert c.get(path).json()["fresh"] is True
        assert c.get("/api/v1/weather/current?latitude=91&longitude=0").status_code==422
