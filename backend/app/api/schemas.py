"""Pydantic schemas for request/response validation."""
from typing import List, Optional

from pydantic import BaseModel, Field


# Garment schemas
class GarmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    lifecycle_state: Optional[str] = "CONCEPT"
    base_garment_id: Optional[int] = None
    category: Optional[str] = None
    gender: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None
    fit: Optional[str] = None
    length: Optional[str] = None


class GarmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    lifecycle_state: Optional[str] = None
    category: Optional[str] = None
    gender: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None
    fit: Optional[str] = None
    length: Optional[str] = None


class GarmentTransition(BaseModel):
    to_state: str


class GarmentVariationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


# Material schemas
class MaterialCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class MaterialUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


# Attribute schemas
class AttributeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class AttributeUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


# Supplier schemas
class SupplierCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None


class SupplierUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None


# Offer schemas
class SupplierOfferCreate(BaseModel):
    supplier_id: int
    price: float = Field(..., gt=0)
    currency: str = "USD"
    lead_time_days: Optional[int] = Field(None, ge=0)
    moq: Optional[int] = Field(None, ge=1)
    status: Optional[str] = "DRAFT"


class SupplierOfferUpdate(BaseModel):
    price: Optional[float] = Field(None, gt=0)
    currency: Optional[str] = None
    lead_time_days: Optional[int] = Field(None, ge=0)
    moq: Optional[int] = Field(None, ge=1)
    status: Optional[str] = None


# Progress schemas
class SupplierProgressCreate(BaseModel):
    supplier_id: int
    state: str
    reason: Optional[str] = None


class SupplierProgressTransition(BaseModel):
    to_state: str
    reason: Optional[str] = None


# List update schemas
class MaterialListUpdate(BaseModel):
    material_ids: List[int]


class AttributeListUpdate(BaseModel):
    attribute_ids: List[int]

