
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import DetectionHistory, User
from app.schemas import SaveHistoryRequest


router = APIRouter()


@router.post("/save_detection")
def save_detection(
    data: SaveHistoryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_entry = DetectionHistory(
        email=current_user.email,
        image_data=data.image_data,
        confidence=data.confidence
    )

    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)

    return {"message": "Saved to history successfully"}


@router.get("/history")
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history = (
        db.query(DetectionHistory)
        .filter(DetectionHistory.email == current_user.email)
        .order_by(DetectionHistory.id.desc())
        .all()
    )

    return [
        {
            "id": item.id,
            "image": item.image_data,
            "confidence": item.confidence,
            "date": item.detected_at
        }
        for item in history
    ]


@router.get("/examples")
def get_examples(db: Session = Depends(get_db)):
    history = (
        db.query(DetectionHistory)
        .order_by(DetectionHistory.id.desc())
        .limit(12)
        .all()
    )

    return [
        {
            "id": item.id,
            "image": item.image_data,
            "confidence": item.confidence
        }
        for item in history
    ]


@router.delete("/history/{item_id}")
def delete_history(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = (
        db.query(DetectionHistory)
        .filter(
            DetectionHistory.id == item_id,
            DetectionHistory.email == current_user.email
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    db.delete(item)
    db.commit()

    return {"message": "Deleted successfully"}
