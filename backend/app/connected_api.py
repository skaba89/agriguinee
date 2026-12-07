from datetime import datetime,timezone
from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException,Response,Query
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,ConfigDict,Field
from app.connections import connection
from app.login_service import authenticate
from app.login_budget import reserve_attempt
from app.session_repository import resolve_session,revoke_session
from app.db import tenant_transaction
from app.authorization import permits
from app.producer_repository import ProducerCreate,create_producer,list_producers
from app.farm_repository import create_farm,list_farms
from app.farms import FarmCreate
from psycopg.errors import ForeignKeyViolation

router=APIRouter(prefix="/api/v1")
bearer=HTTPBearer(auto_error=False)

class Login(BaseModel):
    model_config=ConfigDict(extra="forbid")
    email:str=Field(min_length=3,max_length=254)
    password:str=Field(min_length=12,max_length=128)
    tenant_id:UUID

def token(credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
    if credentials is None or not 40<=len(credentials.credentials)<=128:
        raise HTTPException(401,"Authentication required")
    return credentials.credentials

def member(value:str=Depends(token)):
    with connection("auth") as conn:
        with conn.cursor() as c:
            m=resolve_session(c,value)
    if m is None:
        raise HTTPException(401,"Authentication required")
    return m

@router.post("/auth/login")
def login(payload:Login,response:Response):
    response.headers["Cache-Control"]="no-store"
    with connection("auth") as conn:
        with conn.cursor() as c:
            allowed=reserve_attempt(c,payload.tenant_id,payload.email)
    if not allowed:
        raise HTTPException(429,"Too many login attempts",headers={"Retry-After":"600","Cache-Control":"no-store"})
    with connection("auth") as conn:
        with conn.cursor() as c:
            s=authenticate(c,payload.email,payload.password,payload.tenant_id,datetime.now(timezone.utc))
    if s is None:
        raise HTTPException(401,"Invalid credentials")
    return {"access_token":s.token,"token_type":"bearer","expires_at":s.expires_at}

@router.post("/auth/logout",status_code=204)
def logout(value:str=Depends(token),m=Depends(member)):
    with connection("auth") as conn:
        with conn.cursor() as c:
            revoke_session(c,value)
    return Response(status_code=204)

@router.get("/auth/me")
def me(m=Depends(member)):
    return {"user_id":m.user_id,"tenant_id":m.tenant_id,"role":m.role}

@router.get("/producers")
def producers(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            return [{"id":x[0],"name":x[1]} for x in list_producers(c,m.tenant_id,limit=limit,offset=offset)]

@router.post("/producers",status_code=201)
def add_producer(payload:ProducerCreate,m=Depends(member)):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
            return {"id":create_producer(c,m.tenant_id,payload)}

@router.get("/farms")
def farms(m=Depends(member),limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
    with connection("runtime") as conn:
        with tenant_transaction(conn,m,m.tenant_id) as c:
            return [dict(zip(("id","producer_id","name","locality","area_hectares"),x)) for x in list_farms(c,m.tenant_id,limit=limit,offset=offset)]

@router.post("/farms",status_code=201)
def add_farm(payload:FarmCreate,m=Depends(member)):
    if not permits(m,m.tenant_id,write=True):
        raise HTTPException(403,"Write denied")
    try:
        with connection("runtime") as conn:
            with tenant_transaction(conn,m,m.tenant_id,write=True) as c:
                return {"id":create_farm(c,m.tenant_id,payload)}
    except ForeignKeyViolation:
        raise HTTPException(422,"Invalid producer") from None
