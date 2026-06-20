from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Any, Dict
from datetime import datetime, date

# Standard API response wrap
class APIResponse(BaseModel):
    status: str
    data: Any
    meta: Optional[Dict[str, Any]] = None
    generated_at: str

# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    email: str
    full_name: Optional[str] = None

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

class LoginCredentials(BaseModel):
    email: EmailStr
    password: str

# User Response
class UserResponse(BaseModel):
    user_id: int
    email: EmailStr
    full_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Ingestion Log Schema
class IngestionLogResponse(BaseModel):
    batch_id: str
    filename: str
    source_type: str
    uploaded_by: Optional[str] = None
    ingested_at: datetime
    row_count_raw: int
    row_count_cleaned: int
    row_count_rejected: int
    status: str
    error_details: List[Any]

    class Config:
        from_attributes = True

# Salesman Mapping
class SalesmanMappingResponse(BaseModel):
    mapping_id: int
    raw_name: str
    normalized_name: str

    class Config:
        from_attributes = True

class SalesmanMappingCreate(BaseModel):
    raw_name: str
    normalized_name: str

class SalesmanMappingUpdate(BaseModel):
    normalized_name: str

# Dimension schemas
class ServiceResponse(BaseModel):
    service_id: int
    service_code: str
    service_name_fr: str
    service_category: str
    is_active: bool

    class Config:
        from_attributes = True

class SectorResponse(BaseModel):
    sector_id: int
    sector_code: str
    sector_name_fr: str
    is_active: bool

    class Config:
        from_attributes = True

# Prospect schemas
class ProspectSourceResponse(BaseModel):
    channel_code: str
    channel_name_fr: str
    lead_date: datetime
    service_name_fr: Optional[str] = None
    salesman_name: Optional[str] = None

class ProspectResponse(BaseModel):
    prospect_id: str
    email: str
    email_valid: bool
    full_name: Optional[str] = None
    phone_normalized: Optional[str] = None
    phone_raw: Optional[str] = None
    first_seen_at: datetime
    first_source: Optional[str] = None
    multi_channel: bool
    is_duplicate: bool

    class Config:
        from_attributes = True

class ProspectDetailResponse(ProspectResponse):
    sources: List[ProspectSourceResponse] = []

# KPI Summaries
class KPISummaryResponse(BaseModel):
    total_leads: int
    leads_this_month: int
    multichannel_count: int
    multichannel_pct: float
    top_channel_name: Optional[str] = None
    unassigned_count: int
    data_quality_score: float

# File upload response
class IngestUploadResponse(BaseModel):
    batch_id: str
    status: str
    row_count_raw: int
    row_count_cleaned: int
    row_count_rejected: int
    errors: List[Dict[str, Any]]
