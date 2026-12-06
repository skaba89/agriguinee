from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.farms import FarmCreate

def test_valid_farm():
    f=FarmCreate(name=" Ferme ",locality="Kindia",producer_id=uuid4(),area_hectares=2.5)
    assert f.name=="Ferme"

@pytest.mark.parametrize("area",[0,-1,float("inf"),float("nan")])
def test_invalid_area(area):
    with pytest.raises(ValidationError):
        FarmCreate(name="Ferme",locality="Kindia",producer_id=uuid4(),area_hectares=area)

def test_tenant_injection_rejected():
    with pytest.raises(ValidationError):
        FarmCreate(name="Ferme",locality="Kindia",producer_id=uuid4(),area_hectares=1,tenant_id=uuid4())
