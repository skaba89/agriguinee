from pydantic import BaseModel, ConfigDict, Field

class GPSPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    longitude: float = Field(ge=-180, le=180, allow_inf_nan=False)
    latitude: float = Field(ge=-90, le=90, allow_inf_nan=False)

    def geojson(self):
        return {"type": "Point", "coordinates": [self.longitude, self.latitude]}
