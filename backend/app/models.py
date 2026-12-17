
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Text,
)
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    gender = Column(String)
    hashed_password = Column(String)

    role = Column(String, default="user", nullable=False)
    is_deleted = Column(Integer, default=0, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DetectionHistory(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)

    # Existing result field. Keep it for compatibility.
    image_data = Column(Text)

    confidence = Column(Float)
    detected_at = Column(DateTime, default=datetime.utcnow)

    # Existing database already has this relationship.
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    # Additional prediction information.
    prediction_type = Column(String, nullable=True)
    original_image_data = Column(Text, nullable=True)
    result_image_data = Column(Text, nullable=True)
    mask_data = Column(Text, nullable=True)
    bounding_box = Column(Text, nullable=True)


class UserBackup(Base):
    __tablename__ = "user_backup"

    backup_id = Column(Integer, primary_key=True, index=True)
    original_user_id = Column(Integer, nullable=False)

    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    gender = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=True)

    deleted_at = Column(DateTime, nullable=False)
    deleted_by_user_id = Column(Integer, nullable=True)
    deleted_by_role = Column(String, nullable=True)

    backup_reason = Column(String, nullable=True)
    restore_status = Column(String, default="Archived")


class HistoryBackup(Base):
    __tablename__ = "history_backup"

    backup_id = Column(Integer, primary_key=True, index=True)
    original_history_id = Column(Integer, nullable=False)

    user_id = Column(Integer, nullable=True)
    deleted_by_user_id = Column(Integer, nullable=True)
    deleted_by_role = Column(String, nullable=True)

    email = Column(String, nullable=True)
    image_data = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    detected_at = Column(DateTime, nullable=True)

    archived_at = Column(DateTime, default=datetime.utcnow)
    backup_reason = Column(String, nullable=True)
    restore_status = Column(String, default="Archived")

    # Preserve full prediction details when available.
    prediction_type = Column(String, nullable=True)
    original_image_data = Column(Text, nullable=True)
    result_image_data = Column(Text, nullable=True)
    mask_data = Column(Text, nullable=True)
    bounding_box = Column(Text, nullable=True)


class AdminActivity(Base):
    __tablename__ = "admin_activity"

    activity_id = Column(Integer, primary_key=True, index=True)

    admin_id = Column(Integer, nullable=False)
    action = Column(String, nullable=False)

    target_type = Column(String, nullable=True)
    target_id = Column(Integer, nullable=True)

    activity_date = Column(DateTime, default=datetime.utcnow)
    details = Column(Text, nullable=True)


class HistoryRestoreRequest(Base):
    __tablename__ = "history_restore_requests"

    request_id = Column(Integer, primary_key=True, index=True)

    backup_id = Column(
        Integer,
        ForeignKey("history_backup.backup_id"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    request_status = Column(
        String,
        default="Pending",
        nullable=False
    )

    requested_at = Column(DateTime, default=datetime.utcnow)

    reviewed_by = Column(Integer, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    admin_remarks = Column(Text, nullable=True)
