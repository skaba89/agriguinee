from uuid import UUID,uuid4
import json

def create_plot(cursor,tenant_id:UUID,farm_id:UUID,name:str,geometry:dict):
    name=name.strip()
    if not 1<=len(name)<=150 or geometry.get("type") not in ("Polygon","MultiPolygon"):
        raise ValueError("Invalid plot")
    payload=json.dumps(geometry,allow_nan=False)
    if len(payload)>200000:
        raise ValueError("Geometry too large")
    key=uuid4()
    cursor.execute("INSERT INTO agri.plots (tenant_id,id,farm_id,name,boundary) SELECT %s,%s,%s,%s,g FROM (SELECT ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%s),4326)) AS g) q WHERE ST_IsValid(g) AND NOT ST_IsEmpty(g) AND ST_CoveredBy(g,ST_MakeEnvelope(-180,-90,180,90,4326)) AND ST_Area(g::geography)>0 RETURNING id",(tenant_id,key,farm_id,name,payload))
    row=cursor.fetchone()
    if row is None:
        raise ValueError("Invalid geometry")
    return row[0]
