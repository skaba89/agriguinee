from datetime import date
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class HarvestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    plot_id: UUID
    crop: str = Field(min_length=1,max_length=100)
    harvested_on: date
    quantity_kg: Decimal = Field(gt=0,max_digits=14,decimal_places=3,allow_inf_nan=False)
