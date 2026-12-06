from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.marketplace import ListingCreate

def test_listing():
    assert ListingCreate(harvest_id=uuid4(),title=" Riz ",quantity_kg="12.500",price_gnf_per_kg=5000).title=="Riz"

@pytest.mark.parametrize("price",[0,-1,True,1.5])
def test_invalid_price(price):
    with pytest.raises(ValidationError):
        ListingCreate(harvest_id=uuid4(),title="Riz",quantity_kg="1",price_gnf_per_kg=price)
