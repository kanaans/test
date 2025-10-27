from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.schemas.history import HistoryEntry, HistoryResponse
from app.services.database import RequestLog, get_session

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/", response_model=HistoryResponse)
def list_history(user_id: str = Depends(get_current_user)) -> HistoryResponse:
    with get_session() as session:
        entries = (
            session.query(RequestLog)
            .filter(RequestLog.user_id == user_id)
            .order_by(RequestLog.created_at.desc())
            .all()
        )
        payload = [
            HistoryEntry(
                id=entry.id,
                endpoint=entry.endpoint,
                payload=entry.payload,
                response=entry.response,
                created_at=entry.created_at,
            )
            for entry in entries
        ]
    return HistoryResponse(entries=payload)
