import os
from contextlib import contextmanager
import psycopg

@contextmanager
def connection(kind):
    if kind not in ("auth","runtime"):
        raise ValueError("Invalid database role")
    dsn=os.environ.get("AGRI_"+kind.upper()+"_DSN")
    if not dsn:
        raise RuntimeError("Database connection not configured")
    with psycopg.connect(dsn,connect_timeout=5) as conn:
        with conn.cursor() as c:
            c.execute("SELECT current_user, rolsuper, rolbypassrls, pg_has_role(current_user,%s,'MEMBER'), pg_has_role(current_user,%s,'MEMBER') FROM pg_roles WHERE rolname=current_user",("agri_"+kind,"agri_runtime" if kind=="auth" else "agri_auth"))
            _,superuser,bypass,allowed,other=c.fetchone()
            if superuser or bypass or not allowed or other:
                raise RuntimeError("Unsafe database principal")
        conn.rollback()
        yield conn
