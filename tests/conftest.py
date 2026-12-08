import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from app.models import User, GymHall
from app.security import hash_password

@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture()
def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture()
def admin_user(db_session):
    user = User(username="admin", email="admin@test.com", password_hash=hash_password("admin123"), role="admin")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture()
def trainer_user(db_session):
    user = User(username="trainer", email="trainer@test.com", password_hash=hash_password("trainer123"), role="trainer")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture()
def client_token(client):
    client.post("/api/auth/register", json={"username": "client", "email": "client@test.com", "password": "pass123"})
    resp = client.post("/api/auth/login", json={"username": "client", "password": "pass123"})
    return resp.json()["access_token"]

@pytest.fixture()
def admin_token(client, admin_user):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    return resp.json()["access_token"]

@pytest.fixture()
def trainer_token(client, trainer_user):
    resp = client.post("/api/auth/login", json={"username": "trainer", "password": "trainer123"})
    return resp.json()["access_token"]

@pytest.fixture()
def auth_headers(client_token):
    return {"Authorization": f"Bearer {client_token}"}

@pytest.fixture()
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}

@pytest.fixture()
def trainer_headers(trainer_token):
    return {"Authorization": f"Bearer {trainer_token}"}