from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.harvests import HarvestCreate
from app.harvest_repository import create_harvest,list_harvests

def test_insert_decimal():
    c=MagicMock()
    tenant,plot,key=uuid4(),uuid4(),uuid4()
    c.fetchone.return_value=(key,)
    h=HarvestCreate(plot_id=plot,crop='Riz',harvested_on=date(2026,12,1),quantity_kg='12.345')
    assert create_harvest(c,tenant,h)==key
    params=c.execute.call_args.args[1]
    assert params[0]==tenant and params[2]==plot and params[-1]==Decimal('12.345')

def test_scoped_list():
    c=MagicMock()
    tenant=uuid4()
    list_harvests(c,tenant,limit=20,offset=40)
    assert c.execute.call_args.args[1]==(tenant,20,40)

@pytest.mark.parametrize('limit,offset',[(0,0),(101,0),(1,-1)])
def test_bad_page(limit,offset):
    c=MagicMock()
    with pytest.raises(ValueError):
        list_harvests(c,uuid4(),limit=limit,offset=offset)
    c.execute.assert_not_called()
