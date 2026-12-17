import os

os.environ["DATABASE_URL"] = "postgresql+psycopg://hire_sense:hire_sense_password@localhost:5433/hire_sense_test"
os.environ["REDIS_URL"] = "redis://localhost:6379/1"
os.environ["GROQ_API_KEY"] = "test_groq_key"
os.environ["SECRET_KEY"] = "test_secret_key_for_testing_only"
os.environ["ENVIRONMENT"] = "test"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
os.environ["FRONTEND_URL"] = "http://localhost:5173"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.base import Base
from app.database.session import SessionLocal, engine
from app.main import app

TEST_DATABASE_URL = "postgresql+psycopg://hire_sense:hire_sense_password@localhost:5433/hire_sense_test"

test_engine = create_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def create_test_database():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[__import__("app.database.session", fromlist=["get_db"]).get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
