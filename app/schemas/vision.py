from __future__ import annotations

from typing import List

from pydantic import BaseModel


class DetectionBox(BaseModel):
    xmin: float
    ymin: float
    xmax: float
    ymax: float


class Detection(BaseModel):
    class_name: str
    confidence: float
    box: DetectionBox


class VisionResponse(BaseModel):
    detections: List[Detection]
