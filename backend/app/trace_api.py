from uuid import UUID,uuid4
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict
from psycopg.errors import ForeignKeyViolation
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction
from app.traceability import TraceEventCreate

router=APIRouter(prefix="/api/v1")

class BatchCreate(BaseModel):
    model_config=ConfigDict(extra="forbid")
    harvest_id:UUID

def require_write(m):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")

@router.post("/trace/batches",status_code=201)
def create_batch(payload:BatchCreate,m=Depends(member)):
    require_write(m)
    key,code=uuid4(),uuid4()
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                c.execute("INSERT INTO agri.trace_batches(tenant_id,id,harvest_id,public_code) VALUES (%s,%s,%s,%s)",(m.tenant_id,key,payload.harvest_id,code))
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid harvest") from None
    return {"id":key,"harvest_id":payload.harvest_id}

@router.get("/trace/batches")
def batches(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,harvest_id FROM agri.trace_batches WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","harvest_id"),row)) for row in c.fetchall()]

@router.post("/trace/events",status_code=201)
def add_event(payload:TraceEventCreate,m=Depends(member)):
    require_write(m)
    key=uuid4()
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                c.execute("INSERT INTO agri.trace_events(tenant_id,id,batch_id,event,occurred_at,location) VALUES (%s,%s,%s,%s,%s,%s)",(m.tenant_id,key,payload.batch_id,payload.event,payload.occurred_at,payload.location))
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid batch") from None
    return {"id":key}

@router.get("/trace/batches/{batch_id}/events")
def events(batch_id:UUID,m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,event,occurred_at,location FROM agri.trace_events WHERE tenant_id=%s AND batch_id=%s ORDER BY occurred_at,id LIMIT %s OFFSET %s",(m.tenant_id,batch_id,limit,offset))
            return [dict(zip(("id","event","occurred_at","location"),row)) for row in c.fetchall()]
