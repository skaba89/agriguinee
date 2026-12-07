from uuid import uuid4
from unittest.mock import MagicMock
import pytest
from pydantic import ValidationError
from app.producer_repository import ProducerCreate,create_producer,list_producers

def test_create():
    c=MagicMock()
    tenant,key=uuid4(),uuid4()
    c.fetchone.return_value=(key,)
    assert create_producer(c,tenant,ProducerCreate(name=" Union "))==key
    assert c.execute.call_args.args[1][0]==tenant
    assert c.execute.call_args.args[1][2]=="Union"

def test_list():
    c=MagicMock()
    tenant=uuid4()
    list_producers(c,tenant,limit=20,offset=10)
    assert c.execute.call_args.args[1]==(tenant,20,10)

def test_invalid():
    with pytest.raises(ValidationError):
        ProducerCreate(name=" ")
    with pytest.raises(ValidationError):
        ProducerCreate(name="A",tenant_id=uuid4())
    with pytest.raises(ValueError):
        list_producers(MagicMock(),uuid4(),limit=0)
