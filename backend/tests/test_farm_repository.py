from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.farms import FarmCreate
from app.farm_repository import create_farm,list_farms

def test_create_parameters():
    cursor=MagicMock()
    tenant,producer,fid=uuid4(),uuid4(),uuid4()
    cursor.fetchone.return_value=(fid,)
    farm=FarmCreate(producer_id=producer,name="Ferme",locality="Kindia",area_hectares=2)
    assert create_farm(cursor,tenant,farm)==fid
    sql,params=cursor.execute.call_args.args
    assert "RETURNING id" in sql
    assert params[0]==tenant and params[2]==producer and params[3]=="Ferme"

def test_list_scoped():
    cursor=MagicMock()
    tenant=uuid4()
    list_farms(cursor,tenant,limit=10,offset=20)
    assert cursor.execute.call_args.args[1]==(tenant,10,20)

@pytest.mark.parametrize("limit,offset",[(0,0),(101,0),(10,-1)])
def test_bad_pagination(limit,offset):
    cursor=MagicMock()
    with pytest.raises(ValueError):
        list_farms(cursor,uuid4(),limit=limit,offset=offset)
    cursor.execute.assert_not_called()
