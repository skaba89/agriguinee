from uuid import UUID,uuid4
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from psycopg.errors import ForeignKeyViolation,UniqueViolation
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction

router=APIRouter(prefix="/api/v1")

class Cooperative(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    name:str=Field(min_length=1,max_length=150)
    locality:str=Field(min_length=1,max_length=150)

class Herd(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    farm_id:UUID
    species:str=Field(min_length=1,max_length=80)
    animal_count:int=Field(strict=True,ge=1,le=1000000)

class Affiliation(BaseModel):
    model_config=ConfigDict(extra="forbid")
    producer_id:UUID

def require_write(m):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")

@router.get("/cooperatives")
def cooperatives(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,name,locality FROM agri.cooperatives WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","name","locality"),row)) for row in c.fetchall()]

@router.post("/cooperatives",status_code=201)
def add_cooperative(payload:Cooperative,m=Depends(member)):
    require_write(m)
    key=uuid4()
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
            c.execute("INSERT INTO agri.cooperatives(tenant_id,id,name,locality) VALUES (%s,%s,%s,%s)",(m.tenant_id,key,payload.name,payload.locality))
    return {"id":key}

@router.post("/cooperatives/{cooperative_id}/members",status_code=201)
def add_member(cooperative_id:UUID,payload:Affiliation,m=Depends(member)):
    require_write(m)
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                c.execute("INSERT INTO agri.cooperative_members(tenant_id,cooperative_id,producer_id) VALUES (%s,%s,%s)",(m.tenant_id,cooperative_id,payload.producer_id))
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid cooperative or producer") from None
    except UniqueViolation:
        raise HTTPException(409,"Already affiliated") from None
    return {"cooperative_id":cooperative_id,"producer_id":payload.producer_id}

@router.get("/herds")
def herds(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,farm_id,species,animal_count FROM agri.herds WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","farm_id","species","animal_count"),row)) for row in c.fetchall()]

@router.post("/herds",status_code=201)
def add_herd(payload:Herd,m=Depends(member)):
    require_write(m)
    key=uuid4()
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                c.execute("INSERT INTO agri.herds(tenant_id,id,farm_id,species,animal_count) VALUES (%s,%s,%s,%s,%s)",(m.tenant_id,key,payload.farm_id,payload.species,payload.animal_count))
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid farm") from None
    return {"id":key}
