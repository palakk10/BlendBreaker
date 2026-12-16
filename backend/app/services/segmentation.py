
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "segmentation" / "best.pt"


def load_segmentation_model():
    """Load the trained segmentation model when weights are available."""
    if not MODEL_PATH.exists():
        print(f"Segmentation model not found: {MODEL_PATH}")
        return None

    try:
        model = YOLO(str(MODEL_PATH))
        print("Segmentation model loaded successfully.")
        return model
    except Exception as exc:
        print(f"Segmentation model loading failed: {exc}")
        return None


def segment_objects(
    model,
    image_path: str,
    confidence_threshold: float = 0.1
):
    """Run segmentation and return the prediction result."""
    if model is None:
        raise RuntimeError(
            "Segmentation model is not available. "
            "Check backend/models/segmentation/best.pt"
        )

    results = model.predict(
        source=image_path,
        conf=confidence_threshold,
        verbose=False
    )

    return results[0] if results else None


def create_binary_mask(result, image_width: int, image_height: int):
    """Create a binary mask from the first detected object's segmentation."""
    if result is None or result.masks is None or len(result.masks.data) == 0:
        return None

    mask_data = result.masks.data[0].cpu().numpy()

    resized_mask = cv2.resize(
        mask_data,
        (image_width, image_height),
        interpolation=cv2.INTER_LINEAR
    )

    binary_mask = (resized_mask > 0.5).astype(np.uint8) * 255

    return binary_mask
