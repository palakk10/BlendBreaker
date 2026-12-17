
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import (
    User,
    DetectionHistory,
    HistoryBackup,
)
from app.schemas import SaveHistoryRequest


router = APIRouter()


def history_to_response(item):
    return {
        "id": item.id,
        "image": item.image_data,
        "image_data": item.image_data,
        "confidence": item.confidence,
        "date": item.detected_at.isoformat() if item.detected_at else None,
        "prediction_type": item.prediction_type,
        "original_image_data": item.original_image_data,
        "result_image_data": item.result_image_data,
        "mask_data": item.mask_data,
        "bounding_box": (
            json.loads(item.bounding_box)
            if item.bounding_box else None
        ),
    }


@router.post("/save_detection")
def save_detection(
    data: SaveHistoryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result_image = (
        data.result_image_data
        or data.image_data
    )

    item = DetectionHistory(
        email=current_user.email,
        user_id=current_user.id,
        image_data=result_image,
        confidence=data.confidence,
        prediction_type=data.prediction_type,
        original_image_data=data.original_image_data,
        result_image_data=result_image,
        mask_data=data.mask_data,
        bounding_box=(
            json.dumps(data.bounding_box)
            if data.bounding_box is not None
            else None
        ),
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return {
        "success": True,
        "message": "Prediction saved successfully",
        "id": item.id,
    }


@router.get("/history")
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items = db.query(DetectionHistory).filter(
        DetectionHistory.email == current_user.email
    ).order_by(
        DetectionHistory.id.desc()
    ).all()

    return [
        history_to_response(item)
        for item in items
    ]


@router.get("/history/{item_id}")
def get_history_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(DetectionHistory).filter(
        DetectionHistory.id == item_id,
        DetectionHistory.email == current_user.email
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="History record not found"
        )

    return history_to_response(item)


@router.delete("/history/{item_id}")
def delete_history(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(DetectionHistory).filter(
        DetectionHistory.id == item_id,
        DetectionHistory.email == current_user.email
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="History record not found"
        )

    backup = HistoryBackup(
        original_history_id=item.id,
        user_id=item.user_id or current_user.id,
        deleted_by_user_id=current_user.id,
        deleted_by_role=current_user.role,
        email=item.email,
        image_data=item.image_data,
        confidence=item.confidence,
        detected_at=item.detected_at,
        backup_reason="User deleted history",
        restore_status="Archived",
        prediction_type=item.prediction_type,
        original_image_data=item.original_image_data,
        result_image_data=item.result_image_data,
        mask_data=item.mask_data,
        bounding_box=item.bounding_box,
    )

    try:
        db.add(backup)
        db.flush()

        db.delete(item)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to archive history record"
        )

    return {
        "success": True,
        "message": "History archived successfully",
        "backup_id": backup.backup_id,
    }


@router.get("/examples")
def get_examples(
    db: Session = Depends(get_db)
):
    items = db.query(DetectionHistory).order_by(
        DetectionHistory.id.desc()
    ).limit(12).all()

    return [
        {
            "id": item.id,
            "image": item.image_data,
            "confidence": item.confidence,
        }
        for item in items
    ]
