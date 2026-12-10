import os
from datetime import datetime,timezone
import httpx
from fastapi import APIRouter,Depends,HTTPException,Query
from app.connected_api import member
from app.weather_provider import fetch_current
from app.weather import is_fresh

router=APIRouter(prefix="/api/v1")
@router.get("/weather/current")
def current(latitude:float=Query(ge=-90,le=90),longitude:float=Query(ge=-180,le=180),m=Depends(member)):
    if os.environ.get("AGRI_ENABLE_WEATHER")!="1":
        raise HTTPException(503,"Weather provider disabled")
    try:
        with httpx.Client() as client:
            observation=fetch_current(latitude,longitude,client)
        if not is_fresh(observation,datetime.now(timezone.utc)):
            raise HTTPException(503,"Weather observation stale")
    except (httpx.HTTPError,ValueError,TypeError,KeyError,OverflowError,OSError):
        raise HTTPException(503,"Weather provider unavailable") from None
    return {"observation":observation.model_dump(mode="json"),"source_type":"model_based","fresh":True}
