from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from app.core.config import get_settings
from app.core.logging_config import logger

try:
    import firebase_admin
    from firebase_admin import credentials, firestore, auth
except Exception:  # pragma: no cover
    firebase_admin = None  # type: ignore
    credentials = None  # type: ignore
    firestore = None  # type: ignore
    auth = None  # type: ignore


settings = get_settings()


class FirebaseClient:
    """Wrapper around Firebase with graceful fallbacks for local development."""

    def __init__(self) -> None:
        self._app = None
        self._db = None
        if firebase_admin and not settings.stub_mode and settings.firebase_credentials:
            cred_path = Path(settings.firebase_credentials)
            if cred_path.exists():
                try:
                    cred = credentials.Certificate(str(cred_path))  # type: ignore[arg-type]
                    self._app = firebase_admin.initialize_app(cred, {'projectId': settings.firebase_project_id})
                    self._db = firestore.client()
                    logger.info("Firebase client initialised")
                except Exception as exc:  # pragma: no cover
                    logger.error("Failed to initialize Firebase: %s", exc)
        if self._app is None:
            logger.warning("Firebase client running in stub mode")
            self._storage_path = Path("data/firebase_stub.json")
            self._storage_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._storage_path.exists():
                self._storage_path.write_text(json.dumps({}))

    def _load_stub(self) -> Dict[str, Any]:
        return json.loads(self._storage_path.read_text())

    def _write_stub(self, data: Dict[str, Any]) -> None:
        self._storage_path.write_text(json.dumps(data, indent=2))

    def store_output(self, key: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self._db:
            self._db.collection("outputs").document(key).set(payload)
            return payload
        data = self._load_stub()
        data[key] = payload
        self._write_stub(data)
        return payload

    def get_output(self, key: str) -> Optional[Dict[str, Any]]:
        if self._db:
            document = self._db.collection("outputs").document(key).get()
            return document.to_dict() if document.exists else None
        return self._load_stub().get(key)

    def delete_output(self, key: str) -> bool:
        if self._db:
            self._db.collection("outputs").document(key).delete()
            return True
        data = self._load_stub()
        existed = key in data
        if existed:
            data.pop(key)
            self._write_stub(data)
        return existed

    def verify_token(self, token: str) -> Optional[str]:
        if auth and self._app is not None:
            decoded = auth.verify_id_token(token)
            return decoded.get("uid")
        if token == "test-token":
            return "test-user"
        return None


firebase_client = FirebaseClient()
