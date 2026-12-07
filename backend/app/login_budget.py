import hashlib
from uuid import UUID

def account_key(tenant_id:UUID,email:str):
    return hashlib.sha256((str(tenant_id)+":"+email.strip().lower()).encode()).hexdigest()

def reserve_attempt(cursor,tenant_id:UUID,email:str):
    cursor.execute("""INSERT INTO agri.login_budget(account_key,window_start,attempts)
      VALUES (%s,now(),1)
      ON CONFLICT(account_key) DO UPDATE SET
      window_start=CASE WHEN agri.login_budget.window_start<=now()-interval '10 minutes' THEN now() ELSE agri.login_budget.window_start END,
      attempts=CASE WHEN agri.login_budget.window_start<=now()-interval '10 minutes' THEN 1 ELSE least(6,agri.login_budget.attempts+1) END
      RETURNING attempts""",(account_key(tenant_id,email),))
    return cursor.fetchone()[0]<=5
