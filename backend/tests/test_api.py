import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database.base import Base
from app.main import app
from app.database.session import get_session


@pytest.fixture
async def test_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
    await engine.dispose()


@pytest.fixture
async def client(test_session):
    async def override_get_session():
        yield test_session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_supervisor(client):
    payload = {
        "name": "Test Supervisor",
        "description": "Test",
        "base_prompt": "You are a test supervisor",
        "default_wake_policy": "balanced",
        "available_tools": ["create_internal_note"],
        "llm_model": "llama-3.3-70b-versatile",
        "temperature": 0.3,
        "aggressiveness": 5,
    }
    response = await client.post("/api/supervisors", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Supervisor"


@pytest.mark.asyncio
async def test_list_supervisors(client):
    response = await client.get("/api/supervisors")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
