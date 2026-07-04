from pydantic import BaseModel, Field


class TrackingLocationPayload(BaseModel):
    latitude: float
    longitude: float
    battery_level: int | None = None
    speed_kmph: float | None = None


class TrackingStartRequest(BaseModel):
    salesperson_id: str


class TrackingStopRequest(BaseModel):
    salesperson_id: str
