from pydantic import BaseModel, EmailStr, Field
import uuid

class RegisterRequest(BaseModel):
    organization_name: str = Field(
        min_length=1,
        max_length=255,
    )

    organization_slug: str = Field(
        min_length=1,
        max_length=100,
    )

    full_name: str = Field(
        min_length=1,
        max_length=255,
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )
class UserResponse(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    email: EmailStr
    full_name: str
    role: str

    model_config = {
        "from_attributes": True
    }

class LoginRequest(BaseModel):
    organization_slug: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer" 
    user: UserResponse