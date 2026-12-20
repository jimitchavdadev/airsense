"""Kafka producer and MQTT subscriber bridge with resilient local fallback."""

import asyncio
import json
import logging
from contextlib import suppress
from typing import Any
from app.core.config import get_settings

logger = logging.getLogger("airsense.streaming")


async def publish_telemetry_event(event: dict[str, Any]) -> None:
    settings = get_settings()
    if not settings.kafka_enabled:
        return
    try:
        from aiokafka import AIOKafkaProducer

        producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers)
        await producer.start()
        try:
            payload = json.dumps(event).encode("utf-8")
            await producer.send_and_wait(settings.kafka_topic, payload)
        finally:
            await producer.stop()
    except Exception as exc:  # pragma: no cover - external broker resilience
        logger.warning("Kafka publish skipped: %s", exc)


async def run_mqtt_consumer(stop_event: asyncio.Event) -> None:
    settings = get_settings()
    if not settings.mqtt_enabled:
        return
    try:
        import aiomqtt
        from app.core.database import get_session_factory
        from app.schemas.telemetry import TelemetryIngest
        from app.services.ingestion import ingest_reading
    except Exception as exc:  # pragma: no cover
        logger.warning("MQTT consumer unavailable: %s", exc)
        return

    while not stop_event.is_set():
        try:
            async with aiomqtt.Client(settings.mqtt_host, port=settings.mqtt_port) as client:
                await client.subscribe(settings.mqtt_topic)
                async for message in client.messages:
                    if stop_event.is_set():
                        break
                    with suppress(Exception):
                        data = json.loads(message.payload.decode("utf-8"))
                        data["source_protocol"] = "mqtt"
                        payload = TelemetryIngest(**data)
                        async with get_session_factory()() as session:
                            await ingest_reading(session, payload)
        except Exception as exc:  # pragma: no cover
            logger.warning("MQTT loop reconnecting: %s", exc)
            await asyncio.sleep(3)
