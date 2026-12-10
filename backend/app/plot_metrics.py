from uuid import UUID
from fastapi import HTTPException
from app.connections import connection
from app.db import tenant_transaction

def plot_metrics(m,plot_id:UUID):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            c.execute("""SELECT ST_Area(boundary::geography)/10000,
            ST_Perimeter(boundary::geography),ST_AsGeoJSON(ST_PointOnSurface(boundary))::json
            FROM agri.plots WHERE tenant_id=%s AND id=%s""",(m.tenant_id,plot_id))
            row=c.fetchone()
    if row is None:
        raise HTTPException(404,"Plot not found")
    return {"area_hectares":row[0],"perimeter_m":row[1],"representative_point":row[2]}
