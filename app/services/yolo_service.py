from __future__ import annotations

import io
from typing import Any, Dict, List

from fastapi import UploadFile
from PIL import Image

from app.core.config import get_settings
from app.core.logging_config import logger

try:
    from ultralytics import YOLO  # type: ignore
except Exception:  # pragma: no cover - optional dependency for CI
    YOLO = None  # type: ignore


settings = get_settings()


class DetectionResult(Dict[str, Any]):
    pass


class YOLOService:
    """Wrapper around Ultralytics YOLO model with a lightweight stub fallback."""

    def __init__(self) -> None:
        self._model = None
        if not settings.stub_mode and YOLO is not None:
            try:
                logger.info("Loading YOLO model %s", settings.yolo_model_name)
                self._model = YOLO(settings.yolo_model_name)
            except Exception as exc:  # pragma: no cover
                logger.error("Failed to load YOLO model: %s", exc)
        if self._model is None:
            logger.warning("YOLO service running in stub mode")

    def _stub_predict(self) -> List[DetectionResult]:
        return [
            {
                "class": "object",
                "confidence": 0.42,
                "box": {
                    "xmin": 0,
                    "ymin": 0,
                    "xmax": 10,
                    "ymax": 10,
                },
            }
        ]

    async def predict(self, file: UploadFile) -> List[DetectionResult]:
        content = await file.read()
        if self._model is None:
            return self._stub_predict()
        image = Image.open(io.BytesIO(content))
        results = self._model(image)
        output: List[DetectionResult] = []
        for box in results[0].boxes:  # type: ignore[attr-defined]
            output.append(
                {
                    "class": self._model.names[int(box.cls)],  # type: ignore[index]
                    "confidence": float(box.conf),
                    "box": {
                        "xmin": float(box.xyxy[0][0]),
                        "ymin": float(box.xyxy[0][1]),
                        "xmax": float(box.xyxy[0][2]),
                        "ymax": float(box.xyxy[0][3]),
                    },
                }
            )
        return output
