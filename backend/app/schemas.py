from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# ---------- Auth ----------
class SignInRequest(BaseModel):
    email: EmailStr
    customer_id: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- KYC ----------
ALLOWED_DOC_TYPES = [
    "aadhar_card",
    "pan_card",
    "license",
    "passport",
    "bank_passbook",
    "voter_id",
    "ration_card",
]


class KYCSubmitRequest(BaseModel):
    customer_id: str


class KYCStatusResponse(BaseModel):
    customer_id: str
    status: str  # pending | processing | verified | rejected
    documents: list[str]
    submitted_at: Optional[datetime] = None
    verified_at: Optional[datetime] = None
