from pydantic import BaseModel, Field, ConfigDict


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2)


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    status: str
