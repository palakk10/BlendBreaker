
from pathlib import Path

from ultralytics import YOLO


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "detection" / "best.pt"


def load_detection_model():
    """Load the trained detection model when weights are available."""
    if not MODEL_PATH.exists():
        print(f"Detection model not found: {MODEL_PATH}")
        return None

    try:
        model = YOLO(str(MODEL_PATH))
        print("Detection model loaded successfully.")
        return model
    except Exception as exc:
        print(f"Detection model loading failed: {exc}")
        return None


def detect_objects(model, image_path: str, confidence_threshold: float = 0.1):
    """Run object detection and return results."""
    if model is None:
        raise RuntimeError(
            "Detection model is not available. "
            "Check backend/models/detection/best.pt"
        )

    results = model.predict(
        source=image_path,
        conf=confidence_threshold,
        verbose=False
    )

    return results[0] if results else None
