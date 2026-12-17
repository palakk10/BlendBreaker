
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_admin_user
from app.models import (
    User,
    DetectionHistory,
    UserBackup,
    HistoryBackup,
    AdminActivity,
    HistoryRestoreRequest,
)


router = APIRouter(prefix="/admin", tags=["Admin"])


def log_activity(
    db,
    admin,
    action,
    target_type=None,
    target_id=None,
    details=None
):
    activity = AdminActivity(
        admin_id=admin.id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )

    db.add(activity)


def archive_history_record(db, item, admin, reason):
    backup = HistoryBackup(
        original_history_id=item.id,
        user_id=item.user_id,
        deleted_by_user_id=admin.id,
        deleted_by_role="admin",
        email=item.email,
        image_data=item.image_data,
        confidence=item.confidence,
        detected_at=item.detected_at,
        backup_reason=reason,
        restore_status="Archived",
        prediction_type=item.prediction_type,
        original_image_data=item.original_image_data,
        result_image_data=item.result_image_data,
        mask_data=item.mask_data,
        bounding_box=item.bounding_box,
    )

    db.add(backup)
    db.delete(item)


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    total_users = db.query(User).filter(
        User.is_deleted == 0,
        User.role != "admin"
    ).count()

    archived_users = db.query(UserBackup).count()

    total_history = db.query(DetectionHistory).count()

    archived_history = db.query(HistoryBackup).count()

    pending_requests = db.query(
        HistoryRestoreRequest
    ).filter_by(
        request_status="Pending"
    ).count()

    return {
        "total_users": total_users,
        "archived_users": archived_users,
        "total_history": total_history,
        "archived_history": archived_history,
        "pending_restore_requests": pending_requests,
    }


# --------------------------------------------------
# ALL USERS
# Admin accounts are excluded from this list.
# --------------------------------------------------

@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    users = db.query(User).filter(
        User.role != "admin",
        User.id != admin.id
    ).order_by(
        User.id.desc()
    ).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "gender": user.gender,
            "role": user.role,
            "is_deleted": bool(user.is_deleted),
            "created_at": (
                user.created_at.isoformat()
                if user.created_at else None
            ),
        }
        for user in users
    ]


# --------------------------------------------------
# ALL ACTIVE HISTORY
# --------------------------------------------------

@router.get("/history")
def get_all_history(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    records = db.query(DetectionHistory).order_by(
        DetectionHistory.id.desc()
    ).all()

    return [
        {
            "id": item.id,
            "user_id": item.user_id,
            "name": (
                db.query(User.name)
                .filter(User.id == item.user_id)
                .scalar()
            ),
            "email": item.email,
            "image": item.image_data,
            "confidence": item.confidence,
            "prediction_type": item.prediction_type,
            "date": (
                item.detected_at.isoformat()
                if item.detected_at else None
            ),
        }
        for item in records
    ]


# --------------------------------------------------
# ARCHIVED USERS
# --------------------------------------------------

@router.get("/users/archived")
def get_archived_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    records = db.query(UserBackup).order_by(
        UserBackup.backup_id.desc()
    ).all()

    return [
        {
            "backup_id": item.backup_id,
            "original_user_id": item.original_user_id,
            "name": item.name,
            "email": item.email,
            "gender": item.gender,
            "deleted_at": (
                item.deleted_at.isoformat()
                if item.deleted_at else None
            ),
            "restore_status": item.restore_status,
            "backup_reason": item.backup_reason,
        }
        for item in records
    ]


# --------------------------------------------------
# ARCHIVED HISTORY
# --------------------------------------------------

@router.get("/history/archived")
def get_archived_history(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    records = db.query(HistoryBackup).order_by(
        HistoryBackup.backup_id.desc()
    ).all()

    return [
        {
            "backup_id": item.backup_id,
            "original_history_id": item.original_history_id,
            "user_id": item.user_id,
            "email": item.email,
            "image": item.image_data,
            "confidence": item.confidence,
            "prediction_type": item.prediction_type,
            "archived_at": (
                item.archived_at.isoformat()
                if item.archived_at else None
            ),
            "restore_status": item.restore_status,
            "backup_reason": item.backup_reason,
        }
        for item in records
    ]


# --------------------------------------------------
# DEACTIVATE USER
# --------------------------------------------------

@router.post("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(404, "User not found")

    if user.id == admin.id or user.role == "admin":
        raise HTTPException(
            400,
            "Admin accounts cannot be deactivated here"
        )

    if user.is_deleted:
        raise HTTPException(
            400,
            "User is already deactivated"
        )

    try:
        user_backup = UserBackup(
            original_user_id=user.id,
            name=user.name,
            email=user.email,
            gender=user.gender,
            created_at=user.created_at,
            deleted_at=datetime.utcnow(),
            deleted_by_user_id=admin.id,
            deleted_by_role="admin",
            backup_reason="Admin deactivated user",
            restore_status="Archived",
        )

        db.add(user_backup)

        records = db.query(DetectionHistory).filter(
            DetectionHistory.user_id == user.id
        ).all()

        for item in records:
            archive_history_record(
                db,
                item,
                admin,
                "User account deactivated"
            )

        user.is_deleted = 1
        user.deleted_at = datetime.utcnow()

        log_activity(
            db,
            admin,
            "DEACTIVATE_USER",
            "user",
            user.id,
            f"Deactivated user {user.email}"
        )

        db.commit()

        return {
            "success": True,
            "message": "User deactivated and data archived"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Unable to deactivate user"
        )


# --------------------------------------------------
# ACTIVATE USER
# --------------------------------------------------

@router.post("/users/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(404, "User not found")

    if user.role == "admin":
        raise HTTPException(
            400,
            "Admin account cannot be modified here"
        )

    if not user.is_deleted:
        raise HTTPException(
            400,
            "User is already active"
        )

    user.is_deleted = 0
    user.deleted_at = None

    backup = db.query(UserBackup).filter(
        UserBackup.original_user_id == user.id,
        UserBackup.restore_status == "Archived"
    ).order_by(
        UserBackup.backup_id.desc()
    ).first()

    if backup:
        backup.restore_status = "Restored"

    log_activity(
        db,
        admin,
        "ACTIVATE_USER",
        "user",
        user.id,
        f"Reactivated user {user.email}"
    )

    db.commit()

    return {
        "success": True,
        "message": "User account activated"
    }


# --------------------------------------------------
# ADMIN ACTIVITY LOGS
# --------------------------------------------------

@router.get("/activity")
def get_admin_activity(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    activities = db.query(AdminActivity).order_by(
        AdminActivity.activity_id.desc()
    ).limit(300).all()

    return [
        {
            "activity_id": item.activity_id,
            "admin_id": item.admin_id,
            "action": item.action,
            "target_type": item.target_type,
            "target_id": item.target_id,
            "details": item.details,
            "activity_date": (
                item.activity_date.isoformat()
                if item.activity_date else None
            ),
        }
        for item in activities
    ]
