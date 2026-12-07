from datetime import datetime,timedelta,timezone
import pytest
from pydantic import ValidationError
from app.weather import WeatherObservation,is_fresh

def sample(**changes):
    values=dict(provider="Synthetic fixture",observed_at="2026-12-07T08:00:00Z",latitude=9.5,longitude=-13.6,temperature_c=28,humidity_percent=70,precipitation_mm=0)
    values.update(changes)
    return WeatherObservation(**values)

def test_freshness():
    o=sample()
    assert is_fresh(o,o.observed_at+timedelta(hours=2))
    assert not is_fresh(o,o.observed_at+timedelta(hours=4))
    assert not is_fresh(o,o.observed_at-timedelta(seconds=1))

@pytest.mark.parametrize("changes",[{"humidity_percent":101},{"latitude":91},{"precipitation_mm":-1},{"temperature_c":float("nan")}])
def test_invalid_observation(changes):
    with pytest.raises(ValidationError):
        sample(**changes)
