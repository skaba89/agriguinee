from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime

class OfflineOperation(BaseModel):
    model_config=ConfigDict(extra="forbid")
    operation_id: UUID
    created_at: AwareDatetime
    resource: Literal["producer","farm","harvest"]
    action: Literal["create"]
    payload: dict = Field(max_length=20)

def unique_operations(operations: list[OfflineOperation]):
    seen={}
    for operation in operations:
        previous=seen.get(operation.operation_id)
        if previous is not None and previous != operation:
            raise ValueError("Conflicting operation identifier")
        seen[operation.operation_id]=operation
    return list(seen.values())
