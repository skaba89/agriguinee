from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from psycopg.errors import ForeignKeyViolation,DataError,InternalError
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction
from app.plot_repository import create_plot

router=APIRouter(prefix="/api/v1")

class PlotCreate(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    farm_id:UUID
    name:str=Field(min_length=1,max_length=150)
    geometry:dict

@router.get("/plots")
def plots(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("SELECT id,farm_id,name,ST_AsGeoJSON(boundary)::json FROM agri.plots WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(m.tenant_id,limit,offset))
            return [dict(zip(("id","farm_id","name","geometry"),row)) for row in c.fetchall()]

@router.post("/plots",status_code=201)
def add_plot(payload:PlotCreate,m=Depends(member)):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                return {"id":create_plot(c,m.tenant_id,payload.farm_id,payload.name,payload.geometry)}
    except (ValueError,ForeignKeyViolation,DataError,InternalError):
        raise HTTPException(422,"Invalid plot or geometry") from None

from app.plot_metrics import plot_metrics
@router.get("/plots/{plot_id}/metrics")
def metrics(plot_id:UUID,m=Depends(member)):
    return plot_metrics(m,plot_id)
