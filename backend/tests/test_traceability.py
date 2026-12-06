from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.traceability import TraceEventCreate

def test_trace_event():
    assert TraceEventCreate(batch_id=uuid4(),event="stored",occurred_at="2026-12-06T12:00:00Z",location="Kindia").event=="stored"

@pytest.mark.parametrize("event,date",[("unknown","2026-12-06T12:00:00Z"),("stored","2026-12-06T12:00:00")])
def test_invalid_event(event,date):
    with pytest.raises(ValidationError):
        TraceEventCreate(batch_id=uuid4(),event=event,occurred_at=date,location="Kindia")
