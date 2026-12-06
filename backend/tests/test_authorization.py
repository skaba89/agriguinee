from uuid import uuid4
import pytest
from app.authorization import Membership, Role, permits

@pytest.mark.parametrize("role,write,expected", [(Role.OWNER,True,True),(Role.MANAGER,True,True),(Role.VIEWER,True,False),(Role.VIEWER,False,True)])
def test_roles(role,write,expected):
    tenant=uuid4()
    member=Membership(uuid4(),tenant,role,True)
    assert permits(member,tenant,write=write) is expected
    assert not permits(member,uuid4(),write=write)

def test_inactive():
    tenant=uuid4()
    assert not permits(Membership(uuid4(),tenant,Role.OWNER,False),tenant)
