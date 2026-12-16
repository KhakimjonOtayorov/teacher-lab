import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models import MembershipStatus, OrganizationType, UserRole

class RegisterIn(BaseModel):
    full_name: str = Field(min_length=3, max_length=180)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: uuid.UUID
    full_name: str
    email: EmailStr
    phone: str | None
    is_email_verified: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class OrganizationCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=240)
    organization_type: OrganizationType
    region: str | None = None
    district: str | None = None

class OrganizationOut(BaseModel):
    id: uuid.UUID
    name: str
    organization_type: OrganizationType
    region: str | None
    district: str | None
    model_config = ConfigDict(from_attributes=True)

class JoinRequestIn(BaseModel):
    organization_id: uuid.UUID

class MembershipOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    role: UserRole
    status: MembershipStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
