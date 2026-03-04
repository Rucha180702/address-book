from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    """Shared fields used in both request and response schemas."""

    name: Optional[str] = Field(None, max_length=100, examples=["Home"])
    street: str = Field(..., min_length=1, max_length=255, examples=["123 Main St"])
    city: str = Field(..., min_length=1, max_length=100, examples=["Manila"])
    state: Optional[str] = Field(None, max_length=100, examples=["Metro Manila"])
    country: str = Field(..., min_length=1, max_length=100, examples=["Philippines"])
    postal_code: Optional[str] = Field(None, max_length=20, examples=["1634"])

    # Coordinates are required — they are the core of the distance search feature
    latitude: float = Field(
        ...,
        ge=-90.0,
        le=90.0,
        description="Latitude in decimal degrees (-90 to 90)",
        examples=[14.5547],
    )
    longitude: float = Field(
        ...,
        ge=-180.0,
        le=180.0,
        description="Longitude in decimal degrees (-180 to 180)",
        examples=[121.0244],
    )


class AddressCreate(AddressBase):
    """Schema for creating a new address. All base fields apply."""
    pass


class AddressUpdate(BaseModel):
    """
    Schema for partially updating an address.
    All fields are optional — only provided fields will be updated.
    """

    name: Optional[str] = Field(None, max_length=100)
    street: Optional[str] = Field(None, min_length=1, max_length=255)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)


class AddressResponse(AddressBase):
    """Schema for address responses, including server-generated fields."""

    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
