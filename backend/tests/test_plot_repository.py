from unittest.mock import MagicMock
from uuid import uuid4
import pytest
from app.plot_repository import create_plot

def test_invalid_type():
    c=MagicMock()
    with pytest.raises(ValueError):
        create_plot(c,uuid4(),uuid4(),"Test",{"type":"Point"})
    c.execute.assert_not_called()

def test_parameters():
    c=MagicMock()
    tid,fid,key=uuid4(),uuid4(),uuid4()
    c.fetchone.return_value=(key,)
    g={"type":"Polygon","coordinates":[[[-13,9],[-12.99,9],[-12.99,9.01],[-13,9]]]}
    assert create_plot(c,tid,fid,"Test",g)==key
    assert c.execute.call_args.args[1][0]==tid
