
from sqlalchemy.orm import Session

from app.models import DetectionHistory


def save_history(
    db: Session,
    email: str,
    image_data: str,
    confidence: float
):
    entry = DetectionHistory(
        email=email,
        image_data=image_data,
        confidence=confidence
    )

    db.add(entry)
    db.commit()
    db.refresh(entry)

    return entry


def get_user_history(db: Session, email: str):
    return (
        db.query(DetectionHistory)
        .filter(DetectionHistory.email == email)
        .order_by(DetectionHistory.id.desc())
        .all()
    )


def get_recent_examples(db: Session, limit: int = 12):
    return (
        db.query(DetectionHistory)
        .order_by(DetectionHistory.id.desc())
        .limit(limit)
        .all()
    )


def delete_user_history_item(
    db: Session,
    email: str,
    item_id: int
):
    item = (
        db.query(DetectionHistory)
        .filter(
            DetectionHistory.id == item_id,
            DetectionHistory.email == email
        )
        .first()
    )

    if item:
        db.delete(item)
        db.commit()

    return item
