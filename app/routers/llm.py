from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.schemas.llm import LLMRequest, LLMResponse
from app.services.bitnet_service import BitNetService
from app.services.database import log_request
from app.services.rabbitmq_client import RabbitMQClient

router = APIRouter(prefix="/llm", tags=["llm"])
bitnet_service = BitNetService()
rabbitmq_client = RabbitMQClient()
QUEUE_NAME = "llm_postprocess"


@router.post("/generate", response_model=LLMResponse)
async def generate(
    payload: LLMRequest,
    user_id: str = Depends(get_current_user),
) -> LLMResponse:
    response_dict = await bitnet_service.generate(payload.prompt, payload.max_new_tokens)
    response = LLMResponse(**response_dict)
    log_request(
        user_id=user_id,
        endpoint="/llm/generate",
        payload=payload.dict(),
        response=response.dict(),
    )
    await rabbitmq_client.publish(
        queue=QUEUE_NAME,
        payload={"user_id": user_id, "output": response.output},
    )
    return response
