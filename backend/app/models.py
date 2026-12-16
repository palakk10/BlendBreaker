
# backend/app/models.py

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    gender = Column(String)
    hashed_password = Column(String)


class DetectionHistory(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    image_data = Column(String)
    confidence = Column(Float)
    detected_at = Column(DateTime, default=datetime.utcnow)
