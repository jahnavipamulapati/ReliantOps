from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    environment: str = Field(min_length=1, max_length=30)
    status: str = Field(default="unknown", max_length=20)


class ServiceUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    environment: str = Field(min_length=1, max_length=30)
    status: str = Field(min_length=1, max_length=20)


class ServiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    environment: str
    status: str
    created_at: datetime
