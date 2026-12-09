import hashlib
import json
from uuid import uuid4
from app.offline import OfflineOperation
from app.producer_repository import ProducerCreate
from app.authorization import permits

class ReplayConflict(ValueError):
    pass

def sync_producer(cursor,membership,operation:OfflineOperation):
    """Call within one tenant_transaction; commit receipt and producer together."""
    if not permits(membership,membership.tenant_id,write=True):
        raise PermissionError("Write denied")
    if operation.resource!="producer" or operation.action!="create":
        raise ValueError("Unsupported operation")
    producer=ProducerCreate.model_validate(operation.payload)
    canonical=json.dumps({"resource":"producer","action":"create","payload":producer.model_dump(mode="json")},sort_keys=True,separators=(",",":"),ensure_ascii=False)
    digest=hashlib.sha256(canonical.encode()).hexdigest()
    key=uuid4()
    scope=(membership.tenant_id,membership.user_id,operation.operation_id)
    cursor.execute("INSERT INTO agri.offline_receipts(tenant_id,user_id,operation_id,request_hash,producer_id) VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING producer_id",(*scope,digest,key))
    if cursor.fetchone() is not None:
        cursor.execute("INSERT INTO agri.producers(tenant_id,id,name) VALUES (%s,%s,%s)",(membership.tenant_id,key,producer.name))
        return key
    cursor.execute("SELECT request_hash,producer_id FROM agri.offline_receipts WHERE tenant_id=%s AND user_id=%s AND operation_id=%s",scope)
    row=cursor.fetchone()
    if row is None or row[0]!=digest:
        raise ReplayConflict("Operation identifier already used")
    return row[1]
