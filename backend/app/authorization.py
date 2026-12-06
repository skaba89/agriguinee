from dataclasses import dataclass
from enum import Enum
from uuid import UUID

class Role(str, Enum):
    OWNER = "owner"
    MANAGER = "manager"
    VIEWER = "viewer"

@dataclass(frozen=True)
class Membership:
    user_id: UUID
    tenant_id: UUID
    role: Role
    active: bool

def permits(membership: Membership, tenant_id: UUID, *, write: bool = False) -> bool:
    if not membership.active or membership.tenant_id != tenant_id:
        return False
    if write:
        return membership.role in (Role.OWNER, Role.MANAGER)
    return membership.role in (Role.OWNER, Role.MANAGER, Role.VIEWER)
