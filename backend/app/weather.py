from datetime import datetime,timedelta
from pydantic import BaseModel,ConfigDict,Field,AwareDatetime

class WeatherObservation(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    provider:str=Field(min_length=1,max_length=100)
    observed_at:AwareDatetime
    latitude:float=Field(ge=-90,le=90,allow_inf_nan=False)
    longitude:float=Field(ge=-180,le=180,allow_inf_nan=False)
    temperature_c:float=Field(ge=-90,le=65,allow_inf_nan=False)
    humidity_percent:float=Field(ge=0,le=100,allow_inf_nan=False)
    precipitation_mm:float=Field(ge=0,allow_inf_nan=False)

def is_fresh(observation:WeatherObservation,now:datetime,*,max_age:timedelta=timedelta(hours=3)):
    if now.utcoffset() is None or max_age<=timedelta(0):
        raise ValueError("Invalid freshness parameters")
    age=now-observation.observed_at
    return timedelta(0)<=age<=max_age
