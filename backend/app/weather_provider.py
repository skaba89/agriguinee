from datetime import datetime,timezone
import math
import httpx
from app.weather import WeatherObservation,is_fresh

URL="https://api.open-meteo.com/v1/forecast"

def fetch_current(latitude:float,longitude:float,client:httpx.Client):
    if not math.isfinite(latitude) or not math.isfinite(longitude) or not -90<=latitude<=90 or not -180<=longitude<=180:
        raise ValueError("Invalid coordinates")
    r=client.get(URL,params={"latitude":latitude,"longitude":longitude,"current":"temperature_2m,relative_humidity_2m,precipitation","timezone":"UTC","timeformat":"unixtime"},timeout=8,follow_redirects=False)
    r.raise_for_status()
    data=r.json()["current"]
    observation=WeatherObservation(provider="Open-Meteo",observed_at=datetime.fromtimestamp(data["time"],timezone.utc),latitude=latitude,longitude=longitude,temperature_c=data["temperature_2m"],humidity_percent=data["relative_humidity_2m"],precipitation_mm=data["precipitation"])
    return observation
