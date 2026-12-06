from contextlib import contextmanager
from uuid import UUID
from app.authorization import Membership, permits

@contextmanager
def tenant_transaction(connection, membership: Membership, tenant_id: UUID, *, write=False):
    """Membership must come from verified server-side authentication."""
    if not permits(membership, tenant_id, write=write):
        raise PermissionError("Tenant access denied")
    with connection.transaction():
        with connection.cursor() as cursor:
            cursor.execute("SELECT set_config('app.tenant_id', %s, true)", (str(tenant_id),))
            yield cursor
