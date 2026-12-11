from datetime import date
from fastapi import APIRouter,Depends,HTTPException
from app.connected_api import member
from app.connections import connection
from app.db import tenant_transaction
router=APIRouter(prefix="/api/v1")

@router.get("/analytics/crops")
def crops(start:date,end:date,m=Depends(member)):
    if start>end or (end-start).days>366:
        raise HTTPException(422,"Invalid reporting period")
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("""SELECT crop,count(*),sum(quantity_kg) FROM agri.harvests
            WHERE tenant_id=%s AND harvested_on BETWEEN %s AND %s
            GROUP BY crop ORDER BY sum(quantity_kg) DESC,crop LIMIT 100""",(m.tenant_id,start,end))
            return [{"crop":row[0],"harvest_count":row[1],"quantity_kg":str(row[2])} for row in c.fetchall()]
