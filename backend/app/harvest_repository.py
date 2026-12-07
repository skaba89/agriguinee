from uuid import UUID,uuid4
from app.harvests import HarvestCreate

def create_harvest(cursor, tenant_id: UUID, harvest: HarvestCreate):
    key=uuid4()
    cursor.execute("INSERT INTO agri.harvests (tenant_id,id,plot_id,crop,harvested_on,quantity_kg) VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",(tenant_id,key,harvest.plot_id,harvest.crop,harvest.harvested_on,harvest.quantity_kg))
    return cursor.fetchone()[0]

def list_harvests(cursor, tenant_id: UUID, *, limit=50,offset=0):
    if not 1<=limit<=100 or offset<0:
        raise ValueError("Invalid pagination")
    cursor.execute("SELECT id,plot_id,crop,harvested_on,quantity_kg FROM agri.harvests WHERE tenant_id=%s ORDER BY harvested_on DESC,id LIMIT %s OFFSET %s",(tenant_id,limit,offset))
    return cursor.fetchall()
