from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.cooperatives import CooperativeCreate,HerdCreate

def test_cooperative():
    assert CooperativeCreate(name=" Union ",locality="Labé").name=="Union"

@pytest.mark.parametrize("count",[0,-1,1.5,True])
def test_invalid_herd(count):
    with pytest.raises(ValidationError):
        HerdCreate(farm_id=uuid4(),species="Bovin",animal_count=count)
