from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class CooperativeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    name: str = Field(min_length=1,max_length=150)
    locality: str = Field(min_length=1,max_length=150)

class HerdCreate(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    farm_id: UUID
    species: str = Field(min_length=1,max_length=80)
    animal_count: int = Field(strict=True,ge=1,le=1000000)
