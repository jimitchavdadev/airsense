import asyncio
from contextlib import asynccontextmanager, suppress
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import Base, get_engine, get_session_factory
from app.core.logging import configure_logging
from app.services.seed import seed_demo_data
from app.services.streaming import run_mqtt_consumer


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if settings.auto_seed_demo:
        async with get_session_factory()() as session:
            await seed_demo_data(session)

    stop_event = asyncio.Event()
    mqtt_task = asyncio.create_task(run_mqtt_consumer(stop_event))
    try:
        yield
    finally:
        stop_event.set()
        mqtt_task.cancel()
        with suppress(asyncio.CancelledError):
            await mqtt_task


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router, prefix="/api/v1")

    @application.get("/metrics", include_in_schema=False)
    async def metrics() -> Response:
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    return application


app = create_app()
