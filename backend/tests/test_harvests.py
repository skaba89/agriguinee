from datetime import date
from decimal import Decimal
from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.harvests import HarvestCreate

def test_valid_harvest():
    h=HarvestCreate(plot_id=uuid4(),crop="Riz",harvested_on=date(2026,12,1),quantity_kg="12.345")
    assert h.quantity_kg==Decimal("12.345")

@pytest.mark.parametrize("quantity",["0","-1","NaN","1.2345"])
def test_invalid_quantity(quantity):
    with pytest.raises(ValidationError):
        HarvestCreate(plot_id=uuid4(),crop="Riz",harvested_on=date(2026,12,1),quantity_kg=quantity)
