from __future__ import annotations

import asyncio
import json
from pathlib import Path

import aio_pika

RABBITMQ_URL = "amqp://guest:guest@rabbitmq//"
QUEUE_NAME = "llm_postprocess"
LOG_PATH = Path("/data/postprocess.log")
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


async def process_message(message: aio_pika.IncomingMessage) -> None:
    async with message.process():
        payload = json.loads(message.body.decode())
        LOG_PATH.write_text(json.dumps(payload, indent=2))


async def main() -> None:
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)
    await queue.consume(process_message)
    print(" [*] Post-process service waiting for messages")
    await asyncio.Future()


if __name__ == "__main__":  # pragma: no cover
    asyncio.run(main())
