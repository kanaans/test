from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.schemas.firebase import FirebasePayload, FirebaseResponse
from app.services.firebase_service import firebase_client

router = APIRouter(prefix="/firebase", tags=["firebase"])


@router.post("/store", response_model=FirebaseResponse)
def store(payload: FirebasePayload, user_id: str = Depends(get_current_user)) -> FirebaseResponse:
    stored = firebase_client.store_output(payload.key, payload.payload)
    return FirebaseResponse(key=payload.key, payload=stored)


@router.get("/{key}", response_model=FirebaseResponse)
def get_item(key: str, user_id: str = Depends(get_current_user)) -> FirebaseResponse:
    stored = firebase_client.get_output(key)
    if stored is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return FirebaseResponse(key=key, payload=stored)


@router.delete("/{key}")
def delete_item(key: str, user_id: str = Depends(get_current_user)) -> dict:
    deleted = firebase_client.delete_output(key)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return {"deleted": True}
