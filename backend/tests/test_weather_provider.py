import httpx
import pytest
from app.weather_provider import fetch_current

def test_provider_contract():
    def handler(request):
        assert request.url.host=="api.open-meteo.com"
        return httpx.Response(200,json={"current":{"time":1796889600,"temperature_2m":28,"relative_humidity_2m":70,"precipitation":0}})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        value=fetch_current(9.5,-13.6,client)
        assert value.provider=="Open-Meteo"
        assert value.temperature_c==28
        with pytest.raises(ValueError):
            fetch_current(100,0,client)
