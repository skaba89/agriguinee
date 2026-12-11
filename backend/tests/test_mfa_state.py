from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.mfa_state import consume_counter

def test_counter():
    c=MagicMock()
    u=uuid4()
    c.fetchone.side_effect=[(u,),None]
    assert consume_counter(c,u,123)
    assert not consume_counter(c,u,123)
    assert c.execute.call_args.args[1]==(123,u,123)
    with pytest.raises(ValueError):
        consume_counter(c,u,-1)
