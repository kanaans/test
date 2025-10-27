from __future__ import annotations

from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    prompt: str = Field(..., description="Prompt for the BitNet model")
    max_new_tokens: int = Field(64, ge=1, le=512)


class LLMResponse(BaseModel):
    output: str
