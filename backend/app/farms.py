from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID

class FarmCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1,max_length=150)
    locality: str = Field(min_length=1,max_length=150)
    producer_id: UUID
    area_hectares: float = Field(gt=0,allow_inf_nan=False)
