from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class ListingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    harvest_id: UUID
    title: str = Field(min_length=1,max_length=150)
    quantity_kg: Decimal = Field(gt=0,max_digits=14,decimal_places=3,allow_inf_nan=False)
    price_gnf_per_kg: int = Field(strict=True,gt=0,le=1000000000)
