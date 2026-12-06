from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.authorization import Membership, Role
from app.db import tenant_transaction

def test_transaction_context():
    conn=MagicMock()
    tenant=uuid4()
    member=Membership(uuid4(),tenant,Role.OWNER,True)
    with tenant_transaction(conn,member,tenant) as cursor:
        cursor.execute.assert_called_once_with("SELECT set_config('app.tenant_id', %s, true)",(str(tenant),))
    conn.transaction.assert_called_once()

def test_denied_before_database_access():
    conn=MagicMock()
    member=Membership(uuid4(),uuid4(),Role.VIEWER,True)
    with pytest.raises(PermissionError):
        with tenant_transaction(conn,member,member.tenant_id,write=True):
            pass
    conn.transaction.assert_not_called()
