import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.models import AlertRule, Station, User

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        session.add_all(
            [
                User(
                    email="admin@airsense.io",
                    full_name="Test Admin",
                    hashed_password=hash_password("AdminPass123!"),
                    role="admin",
                ),
                User(
                    email="analyst@airsense.io",
                    full_name="Test Analyst",
                    hashed_password=hash_password("AnalystPass123!"),
                    role="analyst",
                ),
                Station(
                    code="AS-TEST-01",
                    name="Test Harbor Station",
                    zone="Industrial East",
                    latitude=37.7685,
                    longitude=-122.3885,
                    elevation_m=10.0,
                    sensor_model="AeroNode-Pro",
                    is_public=True,
                ),
                Station(
                    code="AS-PRIV-01",
                    name="Private Facility Sensor",
                    zone="Industrial East",
                    latitude=37.7695,
                    longitude=-122.3895,
                    elevation_m=12.0,
                    sensor_model="AeroNode-Pro",
                    is_public=False,
                ),
                AlertRule(
                    name="High AQI Alert",
                    metric="aqi",
                    threshold_value=150.0,
                    severity="high",
                    zone="*",
                ),
            ]
        )
        await session.commit()
        yield session
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


async def auth_headers(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
