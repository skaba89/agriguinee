from uuid import UUID,uuid4
from pydantic import BaseModel,ConfigDict,Field

class ProducerCreate(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    name: str=Field(min_length=1,max_length=150)

def create_producer(cursor,tenant_id:UUID,producer:ProducerCreate):
    key=uuid4()
    cursor.execute("INSERT INTO agri.producers (tenant_id,id,name) VALUES (%s,%s,%s) RETURNING id",(tenant_id,key,producer.name))
    return cursor.fetchone()[0]

def list_producers(cursor,tenant_id:UUID,*,limit=50,offset=0):
    if not 1<=limit<=100 or offset<0:
        raise ValueError("Invalid pagination")
    cursor.execute("SELECT id,name FROM agri.producers WHERE tenant_id=%s ORDER BY id LIMIT %s OFFSET %s",(tenant_id,limit,offset))
    return cursor.fetchall()
