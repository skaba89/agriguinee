from uuid import uuid4
import pytest
from app.offline import OfflineOperation,unique_operations

def operation():
    return OfflineOperation(operation_id=uuid4(),created_at="2026-12-07T08:00:00Z",resource="producer",action="create",payload={"name":"Test"})

def test_duplicate():
    a=operation()
    assert unique_operations([a,a])==[a]

def test_conflicting_replay():
    a=operation()
    b=a.model_copy(update={"payload":{"name":"Other"}})
    with pytest.raises(ValueError):
        unique_operations([a,b])
