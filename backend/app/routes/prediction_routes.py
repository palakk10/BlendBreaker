
import base64
import os
import tempfile

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.auth import get_current_user
from app.models import User
from app.services.detection import load_detection_model, detect_objects
from app.services.segmentation import (
    load_segmentation_model,
    segment_objects,
    create_binary_mask,
)


router = APIRouter()

# Models load honge jab prediction route ka module import hoga.
det_model = load_detection_model()
seg_model = load_segmentation_model()


@router.post("/predict")
async def predict(
    file: UploadFile = File(...),
    mode: str = Form("detection"),
    current_user: User = Depends(get_current_user),
):
    if mode not in ("detection", "segmentation"):
        raise HTTPException(
            status_code=400,
            detail="Mode must be detection or segmentation"
        )

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image file"
        )

    suffix = os.path.splitext(file.filename or "")[1].lower()
    if suffix not in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
        suffix = ".jpg"

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:
            temp_path = temp_file.name
            content = await file.read()

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty"
                )

            if len(content) > 10 * 1024 * 1024:
                raise HTTPException(
                    status_code=413,
                    detail="Image size must be 10 MB or less"
                )

            temp_file.write(content)

        original_img = cv2.imread(temp_path)

        if original_img is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid image file"
            )

        image_height, image_width = original_img.shape[:2]

        if mode == "detection":
            active_model = det_model
            result = detect_objects(active_model, temp_path)
        else:
            active_model = seg_model
            result = segment_objects(active_model, temp_path)

        confidence = 0.0
        bounding_box = None
        mask_base64 = None
        status = "No Object Detected"

        if result is not None and result.boxes is not None:
            if len(result.boxes) > 0:
                confidences = result.boxes.conf.cpu().numpy()
                best_index = int(confidences.argmax())
                confidence = float(confidences[best_index])

                box = result.boxes.xywhn[best_index].cpu().tolist()
                x, y, box_width, box_height = box

                bounding_box = {
                    "x": x - box_width / 2,
                    "y": y - box_height / 2,
                    "width": box_width,
                    "height": box_height,
                }

                status = "Camouflaged Object Detected"

                if mode == "segmentation":
                    binary_mask = create_binary_mask(
                        result,
                        image_width,
                        image_height
                    )

                    if binary_mask is not None:
                        _, encoded_mask = cv2.imencode(
                            ".png",
                            binary_mask
                        )
                        mask_base64 = base64.b64encode(
                            encoded_mask.tobytes()
                        ).decode("utf-8")

        output_img = original_img.copy()

        if mode == "segmentation" and mask_base64:
            binary_mask = create_binary_mask(
                result,
                image_width,
                image_height
            )

            if binary_mask is not None:
                overlay = output_img.copy()
                overlay[binary_mask > 0] = (0, 255, 0)
                output_img = cv2.addWeighted(
                    output_img, 0.7, overlay, 0.3, 0
                )

        if bounding_box is not None:
            x1 = int(bounding_box["x"] * image_width)
            y1 = int(bounding_box["y"] * image_height)
            x2 = int(
                (bounding_box["x"] + bounding_box["width"])
                * image_width
            )
            y2 = int(
                (bounding_box["y"] + bounding_box["height"])
                * image_height
            )

            cv2.rectangle(
                output_img,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

        _, encoded_image = cv2.imencode(".jpg", output_img)
        saved_image = base64.b64encode(
            encoded_image.tobytes()
        ).decode("utf-8")

        return {
            "status": status,
            "confidence": round(confidence * 100),
            "boundingBox": bounding_box,
            "maskBase64": (
                f"data:image/png;base64,{mask_base64}"
                if mask_base64 else None
            ),
            "saved_image_data": (
                f"data:image/jpeg;base64,{saved_image}"
            ),
        }

    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        await file.close()
