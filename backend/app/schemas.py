
import re
from pydantic import BaseModel, Field, validator


class UserSignup(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=5, max_length=254)
    gender: str = Field(..., min_length=1, max_length=30)
    password: str = Field(..., min_length=1, max_length=128)

    @validator("email")
    def validate_email(cls, value):
        value = value.strip()

        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        if not re.fullmatch(pattern, value):
            raise ValueError("Please enter a valid email address")

        return value.lower()


class SaveHistoryRequest(BaseModel):
    image_data: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0, le=100)
