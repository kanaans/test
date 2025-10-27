from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import UploadFile

from app.services.bitnet_service import BitNetService
from app.services.firebase_service import FirebaseClient
from app.services.yolo_service import YOLOService


@pytest.mark.asyncio
async def test_yolo_stub_prediction(tmp_path: Path) -> None:
    service = YOLOService()
    dummy = UploadFile(filename="test.png", file=open(__file__, "rb"))
    detections = await service.predict(dummy)
    assert isinstance(detections, list)
    assert detections[0]["class"] == "object"


@pytest.mark.asyncio
async def test_bitnet_stub() -> None:
    service = BitNetService()
    response = await service.generate("Hello")
    assert "Stub response" in response["output"]


def test_firebase_stub(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_STUB_MODE", "1")
    client = FirebaseClient()
    stored = client.store_output("key", {"value": 1})
    assert stored["value"] == 1
    fetched = client.get_output("key")
    assert fetched == {"value": 1}
    deleted = client.delete_output("key")
    assert deleted
