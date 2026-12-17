
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
import re


class UserSignup(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=5, max_length=254)
    gender: str = Field(..., min_length=1, max_length=30)
    password: str = Field(..., min_length=1, max_length=128)

    @validator("email")
    def validate_email(cls, value):
        value = value.strip().lower()

        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, value):
            raise ValueError("Invalid email address")

        return value

    @validator("name", "gender")
    def clean_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty")

        return value


class SaveHistoryRequest(BaseModel):
    image_data: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0, le=100)

    prediction_type: Optional[str] = None
    original_image_data: Optional[str] = None
    result_image_data: Optional[str] = None
    mask_data: Optional[str] = None
    bounding_box: Optional[Dict[str, Any]] = None


class ProfileUpdateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

    @validator("name")
    def clean_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value


class PasswordUpdateRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class RestoreRequestCreate(BaseModel):
    backup_id: int = Field(..., gt=0)


class RestoreRequestReview(BaseModel):
    action: str
    admin_remarks: Optional[str] = None

    @validator("action")
    def validate_action(cls, value):
        value = value.strip().lower()

        if value not in ["approve", "reject"]:
            raise ValueError("Action must be approve or reject")

        return value
