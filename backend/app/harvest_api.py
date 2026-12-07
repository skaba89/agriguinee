from fastapi import APIRouter,Depends,HTTPException,Query
from psycopg.errors import ForeignKeyViolation
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction
from app.harvests import HarvestCreate
from app.harvest_repository import create_harvest,list_harvests

router=APIRouter(prefix="/api/v1")

@router.get("/harvests")
def harvests(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            return [dict(zip(("id","plot_id","crop","harvested_on","quantity_kg"),x)) for x in list_harvests(c,m.tenant_id,limit=limit,offset=offset)]

@router.post("/harvests",status_code=201)
def add_harvest(payload:HarvestCreate,m=Depends(member)):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                return {"id":create_harvest(c,m.tenant_id,payload)}
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid plot") from None
