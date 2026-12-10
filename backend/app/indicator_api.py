from fastapi import APIRouter,Depends
from app.connected_api import member
from app.connections import connection
from app.db import tenant_transaction

router=APIRouter(prefix="/api/v1")

@router.get("/indicators")
def indicators(m=Depends(member)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("""SELECT
              (SELECT count(*) FROM agri.producers WHERE tenant_id=%s),
              (SELECT count(*) FROM agri.farms WHERE tenant_id=%s),
              (SELECT count(*) FROM agri.plots WHERE tenant_id=%s),
              (SELECT count(*) FROM agri.harvests WHERE tenant_id=%s),
              (SELECT count(*) FROM agri.cooperatives WHERE tenant_id=%s),
              (SELECT coalesce(sum(area_hectares),0) FROM agri.farms WHERE tenant_id=%s),
              (SELECT coalesce(sum(quantity_kg),0) FROM agri.harvests WHERE tenant_id=%s)""",(m.tenant_id,)*7)
            row=c.fetchone()
    keys=("producers","farms","plots","harvests","cooperatives","declared_area_hectares","recorded_harvest_kg")
    result=dict(zip(keys,row))
    for key in keys[-2:]:
        result[key]=str(result[key])
    return result
