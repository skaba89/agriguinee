from uuid import UUID, uuid4
from app.farms import FarmCreate

def create_farm(cursor, tenant_id: UUID, farm: FarmCreate):
    farm_id = uuid4()
    cursor.execute(
        "INSERT INTO agri.farms (tenant_id,id,producer_id,name,locality,area_hectares) VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
        (tenant_id,farm_id,farm.producer_id,farm.name,farm.locality,farm.area_hectares),
    )
    return cursor.fetchone()[0]

def list_farms(cursor, tenant_id: UUID, *, limit: int = 50, offset: int = 0):
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError("Invalid pagination")
    cursor.execute(
        "SELECT id,producer_id,name,locality,area_hectares FROM agri.farms WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",
        (tenant_id,limit,offset),
    )
    return cursor.fetchall()
