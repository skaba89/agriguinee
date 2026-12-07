from datetime import date
from decimal import Decimal
from uuid import uuid4
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from psycopg.errors import ForeignKeyViolation
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction
from app.marketplace import ListingCreate

router=APIRouter(prefix="/api/v1")

class Observation(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    country_code:str=Field(pattern="^[A-Z]{2}$")
    currency_code:str=Field(pattern="^[A-Z]{3}$")
    market_name:str=Field(min_length=1,max_length=150)
    product:str=Field(min_length=1,max_length=100)
    observed_on:date
    price_per_kg:Decimal=Field(gt=0,max_digits=18,decimal_places=4,allow_inf_nan=False)
    source_reference:str=Field(min_length=1,max_length=500)

def require_write(m):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")

@router.get("/market/listings")
def listings(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,harvest_id,title,quantity_kg,price_gnf_per_kg,status FROM agri.market_listings WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","harvest_id","title","quantity_kg","price_gnf_per_kg","status"),row)) for row in c.fetchall()]

@router.post("/market/listings",status_code=201)
def add_listing(payload:ListingCreate,m=Depends(member)):
    require_write(m)
    key=uuid4()
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                c.execute("INSERT INTO agri.market_listings(tenant_id,id,harvest_id,title,quantity_kg,price_gnf_per_kg) VALUES (%s,%s,%s,%s,%s,%s)",(m.tenant_id,key,payload.harvest_id,payload.title,payload.quantity_kg,payload.price_gnf_per_kg))
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid harvest") from None
    return {"id":key,"status":"draft"}

@router.get("/market/observations")
def observations(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,country_code,currency_code,market_name,product,observed_on,price_per_kg,source_reference FROM agri.market_observations WHERE tenant_id=%s ORDER BY observed_on DESC,id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","country_code","currency_code","market_name","product","observed_on","price_per_kg","source_reference"),row)) for row in c.fetchall()]

@router.post("/market/observations",status_code=201)
def add_observation(payload:Observation,m=Depends(member)):
    require_write(m)
    key=uuid4()
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
            c.execute("INSERT INTO agri.market_observations(tenant_id,id,country_code,currency_code,market_name,product,observed_on,price_per_kg,source_reference) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",(m.tenant_id,key,payload.country_code,payload.currency_code,payload.market_name,payload.product,payload.observed_on,payload.price_per_kg,payload.source_reference))
    return {"id":key}
