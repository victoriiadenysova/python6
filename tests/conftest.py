import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
import app.dependencies as deps
import app.routers.users as users_router
import app.routers.auth as auth_router

# Setup isolated SQLite in-memory database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Mock Redis Client
class MockRedis:
    def __init__(self):
        self.store = {}

    async def get(self, key: str):
        return self.store.get(key)

    async def setex(self, key: str, time: int, value: str):
        self.store[key] = value

    async def delete(self, key: str):
        self.store.pop(key, None)


@pytest.fixture(autouse=True)
def mock_redis_dependency(monkeypatch):
    mock_redis = MockRedis()
    # Monkeypatch the redis_client across dependencies and routers
    monkeypatch.setattr(deps, "redis_client", mock_redis)
    monkeypatch.setattr(users_router, "redis_client", mock_redis)
    monkeypatch.setattr(auth_router, "redis_client", mock_redis)
    return mock_redis


@pytest.fixture(autouse=True)
def setup_database():
    # Create all tables in the test db
    Base.metadata.create_all(bind=engine)
    yield
    # Drop all tables after test run
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="db_session")
def fixture_db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(name="client")
def fixture_client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def mock_cloudinary(monkeypatch):
    # Mock upload_avatar service to avoid calling real Cloudinary network API
    def mock_upload(file, user_id):
        return "http://mock-cloudinary.com/avatar.jpg"
    monkeypatch.setattr("app.routers.users.upload_avatar", mock_upload)
