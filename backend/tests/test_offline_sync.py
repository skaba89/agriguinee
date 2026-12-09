from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.authorization import Membership,Role
from app.offline import OfflineOperation
from app.offline_sync import sync_producer,ReplayConflict

def sample():
    return Membership(uuid4(),uuid4(),Role.OWNER,True),OfflineOperation(operation_id=uuid4(),created_at="2026-12-09T10:00:00Z",resource="producer",action="create",payload={"name":"Test"})

def test_first_and_replay():
    m,op=sample()
    c=MagicMock()
    c.fetchone.return_value=(uuid4(),)
    key=sync_producer(c,m,op)
    digest=c.execute.call_args_list[0].args[1][3]
    assert c.execute.call_count==2
    c.reset_mock()
    c.fetchone.side_effect=[None,(digest,key)]
    assert sync_producer(c,m,op)==key
    assert c.execute.call_count==2

def test_conflict():
    m,op=sample()
    c=MagicMock()
    c.fetchone.side_effect=[None,("different",uuid4())]
    with pytest.raises(ReplayConflict):
        sync_producer(c,m,op)

def test_viewer():
    m,op=sample()
    c=MagicMock()
    with pytest.raises(PermissionError):
        sync_producer(c,Membership(m.user_id,m.tenant_id,Role.VIEWER,True),op)
    c.execute.assert_not_called()
