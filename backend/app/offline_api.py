from fastapi import APIRouter,Depends,HTTPException
from pydantic import ValidationError
from app.connected_api import member
from app.authorization import permits
from app.connections import connection
from app.db import tenant_transaction
from app.offline import OfflineOperation
from app.offline_sync import sync_producer,ReplayConflict

router=APIRouter(prefix="/api/v1")
@router.post("/offline/operations")
def replay(operation:OfflineOperation,m=Depends(member)):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                key=sync_producer(c,m,operation)
    except ReplayConflict:
        raise HTTPException(409,"Operation identifier already used") from None
    except (ValidationError,ValueError):
        raise HTTPException(422,"Unsupported or invalid operation") from None
    return {"operation_id":operation.operation_id,"producer_id":key}
