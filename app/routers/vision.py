from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, File, UploadFile

from app.dependencies import get_current_user
from app.schemas.vision import Detection, DetectionBox, VisionResponse
from app.services.database import log_request
from app.services.yolo_service import YOLOService

router = APIRouter(prefix="/vision", tags=["vision"])
yolo_service = YOLOService()


@router.post("/predict", response_model=VisionResponse)
async def predict(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user),
) -> VisionResponse:
    detections_raw = await yolo_service.predict(file)
    detections: List[Detection] = [
        Detection(
            class_name=item.get("class", "unknown"),
            confidence=float(item.get("confidence", 0.0)),
            box=DetectionBox(**item.get("box", {})),
        )
        for item in detections_raw
    ]
    response = VisionResponse(detections=detections)
    log_request(
        user_id=user_id,
        endpoint="/vision/predict",
        payload={"filename": file.filename},
        response=response.dict(),
    )
    return response
