from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime

class TraceEventCreate(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    batch_id: UUID
    event: Literal["harvested","stored","dispatched","received"]
    occurred_at: AwareDatetime
    location: str = Field(min_length=1,max_length=150)
