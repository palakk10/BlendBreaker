
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user, get_admin_user
from app.models import (
    User,
    HistoryBackup,
    DetectionHistory,
    HistoryRestoreRequest,
    AdminActivity,
)
from app.schemas import RestoreRequestCreate, RestoreRequestReview


router = APIRouter(prefix="/restore", tags=["Restore"])


@router.get("/my-backups")
def get_my_backups(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    records = db.query(HistoryBackup).filter(
        HistoryBackup.user_id == user.id
    ).order_by(
        HistoryBackup.backup_id.desc()
    ).all()

    return [
        {
            "backup_id": item.backup_id,
            "original_history_id": item.original_history_id,
            "image": item.image_data,
            "confidence": item.confidence,
            "prediction_type": item.prediction_type,
            "archived_at": (
                item.archived_at.isoformat()
                if item.archived_at else None
            ),
            "restore_status": item.restore_status,
        }
        for item in records
    ]


@router.post("/request")
def create_restore_request(
    data: RestoreRequestCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    backup = db.query(HistoryBackup).filter(
        HistoryBackup.backup_id == data.backup_id,
        HistoryBackup.user_id == user.id
    ).first()

    if not backup:
        raise HTTPException(
            404,
            "Archived history not found"
        )

    if backup.restore_status != "Archived":
        raise HTTPException(
            400,
            "This history is not available for restoration"
        )

    existing_request = db.query(
        HistoryRestoreRequest
    ).filter(
        HistoryRestoreRequest.backup_id == backup.backup_id,
        HistoryRestoreRequest.request_status == "Pending"
    ).first()

    if existing_request:
        raise HTTPException(
            400,
            "A restore request is already pending"
        )

    request = HistoryRestoreRequest(
        backup_id=backup.backup_id,
        user_id=user.id,
        request_status="Pending"
    )

    db.add(request)
    db.commit()
    db.refresh(request)

    return {
        "success": True,
        "message": "Restore request submitted",
        "request_id": request.request_id
    }


@router.get("/my-requests")
def get_my_requests(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    requests = db.query(
        HistoryRestoreRequest
    ).filter(
        HistoryRestoreRequest.user_id == user.id
    ).order_by(
        HistoryRestoreRequest.request_id.desc()
    ).all()

    return [
        {
            "request_id": item.request_id,
            "backup_id": item.backup_id,
            "request_status": item.request_status,
            "requested_at": (
                item.requested_at.isoformat()
                if item.requested_at else None
            ),
            "reviewed_at": (
                item.reviewed_at.isoformat()
                if item.reviewed_at else None
            ),
            "admin_remarks": item.admin_remarks,
        }
        for item in requests
    ]


@router.get("/admin/requests")
def get_all_restore_requests(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    requests = db.query(
        HistoryRestoreRequest
    ).order_by(
        HistoryRestoreRequest.request_id.desc()
    ).all()

    result = []

    for item in requests:

        user = db.query(User).filter(
            User.id == item.user_id
        ).first()

        backup = db.query(HistoryBackup).filter(
            HistoryBackup.backup_id == item.backup_id
        ).first()

        result.append({
            "request_id": item.request_id,
            "backup_id": item.backup_id,
            "user_id": item.user_id,
            "user_name": user.name if user else None,
            "email": user.email if user else None,
            "image": backup.image_data if backup else None,
            "confidence": backup.confidence if backup else None,
            "request_status": item.request_status,
            "requested_at": (
                item.requested_at.isoformat()
                if item.requested_at else None
            ),
        })

    return result


@router.patch("/admin/requests/{request_id}")
def review_restore_request(
    request_id: int,
    data: RestoreRequestReview,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    request = db.query(
        HistoryRestoreRequest
    ).filter(
        HistoryRestoreRequest.request_id == request_id
    ).first()

    if not request:
        raise HTTPException(404, "Request not found")

    if request.request_status != "Pending":
        raise HTTPException(
            400,
            "This request has already been reviewed"
        )

    backup = db.query(HistoryBackup).filter(
        HistoryBackup.backup_id == request.backup_id
    ).first()

    if not backup:
        raise HTTPException(404, "Backup not found")

    if data.action == "approve":

        if backup.restore_status != "Archived":
            raise HTTPException(
                400,
                "Backup is no longer available"
            )

        user = db.query(User).filter(
            User.id == request.user_id
        ).first()

        if not user or user.is_deleted:
            raise HTTPException(
                400,
                "User account is not active. Activate the account first."
            )

        restored_item = DetectionHistory(
            email=backup.email,
            user_id=backup.user_id,
            image_data=backup.image_data,
            confidence=backup.confidence,
            detected_at=backup.detected_at,
            prediction_type=backup.prediction_type,
            original_image_data=backup.original_image_data,
            result_image_data=backup.result_image_data,
            mask_data=backup.mask_data,
            bounding_box=backup.bounding_box,
        )

        db.add(restored_item)

        backup.restore_status = "Restored"
        request.request_status = "Approved"

        action = "APPROVE_RESTORE"

    else:

        request.request_status = "Rejected"
        action = "REJECT_RESTORE"

    request.reviewed_by = admin.id
    request.reviewed_at = datetime.utcnow()
    request.admin_remarks = data.admin_remarks

    activity = AdminActivity(
        admin_id=admin.id,
        action=action,
        target_type="restore_request",
        target_id=request.request_id,
        details=data.admin_remarks
    )

    db.add(activity)
    db.commit()

    return {
        "success": True,
        "message": f"Restore request {request.request_status.lower()}"
    }
