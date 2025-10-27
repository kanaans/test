from __future__ import annotations

from typing import Any, Dict

from pydantic import BaseModel, Field


class FirebasePayload(BaseModel):
    key: str = Field(..., description="Document identifier")
    payload: Dict[str, Any]


class FirebaseResponse(BaseModel):
    key: str
    payload: Dict[str, Any]
