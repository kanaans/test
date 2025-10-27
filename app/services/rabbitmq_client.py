from __future__ import annotations

import json
from typing import Any, Dict

import aio_pika

from app.core.config import get_settings
from app.core.logging_config import logger

settings = get_settings()


class RabbitMQClient:
    def __init__(self) -> None:
        self._connection = None
        self._channel = None

    async def _ensure_connection(self) -> aio_pika.RobustChannel:
        if self._channel is None:
            logger.info("Connecting to RabbitMQ at %s", settings.rabbitmq_url)
            self._connection = await aio_pika.connect_robust(settings.rabbitmq_url)
            self._channel = await self._connection.channel()
        return self._channel

    async def publish(self, queue: str, payload: Dict[str, Any]) -> None:
        if settings.stub_mode:
            logger.info("RabbitMQ stub publish to %s: %s", queue, payload)
            return
        channel = await self._ensure_connection()
        await channel.default_exchange.publish(
            aio_pika.Message(body=json.dumps(payload).encode()),
            routing_key=queue,
        )

    async def close(self) -> None:
        if self._connection:
            await self._connection.close()
            self._connection = None
            self._channel = None
