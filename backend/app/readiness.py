import os
from fastapi import APIRouter,HTTPException
from app.connections import connection
router=APIRouter()
@router.get("/api/ready")
def readiness():
    if os.environ.get("AGRI_ENABLE_CONNECTED_API")!="1":
        raise HTTPException(503,"Connected API disabled")
    try:
        for kind in ("auth","runtime"):
            with connection(kind) as conn:
                with conn.cursor() as c:
                    c.execute("SELECT 1")
                    if c.fetchone()[0]!=1:
                        raise RuntimeError("Probe failed")
    except Exception:
        raise HTTPException(503,"Database unavailable") from None
    return {"status":"ready"}
