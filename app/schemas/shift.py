from pydantic import BaseModel, Field, ConfigDict


class ShiftCreate(BaseModel):
    salesperson_id: str
    start_time: str = Field(pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    end_time: str = Field(pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")


class ShiftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    salesperson_id: str
    start_time: str
    end_time: str
    status: str
    is_active: bool
