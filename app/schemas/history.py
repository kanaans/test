from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class HistoryEntry(BaseModel):
    id: int
    endpoint: str
    payload: Optional[Dict[str, Any]]
    response: Optional[Dict[str, Any]]
    created_at: datetime


class HistoryResponse(BaseModel):
    entries: list[HistoryEntry]
