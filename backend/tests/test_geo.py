import pytest
from pydantic import ValidationError
from app.geo import GPSPoint

def test_geojson_order():
    assert GPSPoint(longitude=-13.6,latitude=9.5).geojson()["coordinates"] == [-13.6,9.5]

@pytest.mark.parametrize("lon,lat",[(181,0),(0,91),(-181,0),(0,-91),(float("nan"),0)])
def test_invalid_coordinates(lon,lat):
    with pytest.raises(ValidationError):
        GPSPoint(longitude=lon,latitude=lat)
