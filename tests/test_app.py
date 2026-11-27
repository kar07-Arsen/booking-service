from fastapi.testclient import TestClient
from sqlalchemy import select

from app.models import Room, User
from app.db.session import get_db  # не используется, но пусть
from app.main import app


def _make_admin(client: TestClient, email="adm@example.com", password="secret123"):
    client.post(
        "/auth/register",
        json={"email": email, "password": password, "full_name": "Admin"},
    )
    # поднимаем роль в тестовой БД через override
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    user = db.scalar(select(User).where(User.email == email))
    user.role = "admin"
    db.commit()
    db_gen.close()


def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_register_and_login(client: TestClient):
    r = client.post(
        "/auth/register",
        json={"email": "u1@example.com", "password": "secret123", "full_name": "User One"},
    )
    assert r.status_code == 201, r.text
    r = client.post(
        "/auth/login", data={"username": "u1@example.com", "password": "secret123"}
    )
    assert r.status_code == 200, r.text
    assert "access_token" in r.json()


def test_room_and_booking_flow(client: TestClient):
    # 1. Создаём админа и комнату от его имени
    _make_admin(client)
    r = client.post("/auth/login", data={"username": "adm@example.com", "password": "secret123"})
    admin_token = r.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    r = client.post(
        "/rooms",
        json={"name": "Room A", "capacity": 5, "description": None},
        headers=admin_headers,
    )
    assert r.status_code == 201, r.text
    room_id = r.json()["id"]

    # 2. Обычный пользователь бронирует
    client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "secret123", "full_name": "Bob"},
    )
    r = client.post("/auth/login", data={"username": "bob@example.com", "password": "secret123"})
    bob_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    r = client.post(
        "/bookings",
        json={
            "room_id": room_id,
            "start_time": "2026-12-01T10:00:00Z",
            "end_time": "2026-12-01T11:00:00Z",
        },
        headers=bob_headers,
    )
    assert r.status_code == 201, r.text

    # 3. Пересечение → 409
    r = client.post(
        "/bookings",
        json={
            "room_id": room_id,
            "start_time": "2026-12-01T10:30:00Z",
            "end_time": "2026-12-01T11:30:00Z",
        },
        headers=bob_headers,
    )
    assert r.status_code == 409, r.text