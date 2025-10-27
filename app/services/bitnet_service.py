from __future__ import annotations

import asyncio
from typing import Dict

from app.core.config import get_settings
from app.core.logging_config import logger

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
except Exception:  # pragma: no cover
    AutoModelForCausalLM = None  # type: ignore
    AutoTokenizer = None  # type: ignore
    torch = None  # type: ignore


settings = get_settings()


class BitNetService:
    """BitNet text generation service with a local lightweight fallback."""

    def __init__(self) -> None:
        self._model = None
        self._tokenizer = None
        if settings.bitnet_enabled and AutoModelForCausalLM and AutoTokenizer:
            try:
                logger.info("Loading BitNet model %s", settings.bitnet_model_name)
                self._tokenizer = AutoTokenizer.from_pretrained(settings.bitnet_model_name)
                self._model = AutoModelForCausalLM.from_pretrained(settings.bitnet_model_name)
            except Exception as exc:  # pragma: no cover
                logger.error("Failed to load BitNet model: %s", exc)
        if self._model is None:
            logger.warning("BitNet service running in stub mode")

    async def generate(self, prompt: str, max_new_tokens: int = 64) -> Dict[str, str]:
        if self._model is None or self._tokenizer is None or torch is None:
            return {"output": f"Stub response to: {prompt[:50]}"}

        loop = asyncio.get_running_loop()
        inputs = self._tokenizer(prompt, return_tensors="pt")
        outputs = await loop.run_in_executor(
            None,
            lambda: self._model.generate(**inputs, max_new_tokens=max_new_tokens),
        )
        text = self._tokenizer.decode(outputs[0], skip_special_tokens=True)
        return {"output": text}
