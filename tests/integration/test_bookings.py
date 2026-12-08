import pytest
from datetime import datetime, timezone, timedelta

@pytest.fixture()
def active_training(client, admin_headers):
    hall = client.post("/api/halls", headers=admin_headers, json={"name": "Book Hall", "capacity": 10}).json()
    now = datetime.now(timezone.utc) + timedelta(days=1)
    res = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Book Me", "hall_id": hall["id"], "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 2, "price": 500, "training_type": "group"
    })
    return res.json()["id"]

def test_create_booking_success(client, auth_headers, active_training):
    resp = client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training})
    assert resp.status_code == 201
    assert resp.json()["status"] == "active"

def test_create_booking_already_booked(client, auth_headers, active_training):
    client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training})
    resp = client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training})
    assert resp.status_code == 400

def test_create_booking_no_seats(client, admin_headers, active_training):
    # active_training имеет max_participants=2
    for i in range(2):
        client.post("/api/auth/register", json={"username": f"user{i}", "email": f"user{i}@t.com", "password": "pass123"})
        token = client.post("/api/auth/login", json={"username": f"user{i}", "password": "pass123"}).json()["access_token"]
        client.post("/api/bookings", headers={"Authorization": f"Bearer {token}"}, json={"training_id": active_training})
    
    # Третьему пользователю не хватит места
    client.post("/api/auth/register", json={"username": "user3", "email": "user3@t.com", "password": "pass123"})
    token3 = client.post("/api/auth/login", json={"username": "user3", "password": "pass123"}).json()["access_token"]
    resp = client.post("/api/bookings", headers={"Authorization": f"Bearer {token3}"}, json={"training_id": active_training})
    
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Мест нет"

def test_create_booking_too_late(client, admin_headers, auth_headers):
    hall = client.post("/api/halls", headers=admin_headers, json={"name": "Late Hall", "capacity": 10}).json()
    now = datetime.now(timezone.utc) + timedelta(minutes=30)
    t_id = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Late", "hall_id": hall["id"], "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 0, "training_type": "group"
    }).json()["id"]
    resp = client.post("/api/bookings", headers=auth_headers, json={"training_id": t_id})
    assert resp.status_code == 400
    assert "менее 1 часа" in resp.json()["detail"]

def test_get_my_bookings(client, auth_headers, active_training):
    client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training})
    resp = client.get("/api/bookings/my", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

def test_cancel_booking(client, auth_headers, active_training):
    b_id = client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training}).json()["id"]
    resp = client.delete(f"/api/bookings/{b_id}", headers=auth_headers)
    assert resp.status_code == 204

def test_cancel_booking_already_cancelled(client, auth_headers, active_training):
    b_id = client.post("/api/bookings", headers=auth_headers, json={"training_id": active_training}).json()["id"]
    client.delete(f"/api/bookings/{b_id}", headers=auth_headers)
    resp = client.delete(f"/api/bookings/{b_id}", headers=auth_headers)
    assert resp.status_code == 400

def test_cancel_booking_forbidden(client, admin_headers, active_training):
    # Админ создает бронь, клиент пытается отменить
    b_id = client.post("/api/bookings", headers=admin_headers, json={"training_id": active_training}).json()["id"]
    
    client.post("/api/auth/register", json={"username": "client2", "email": "c2@t.com", "password": "pass123"})
    token = client.post("/api/auth/login", json={"username": "client2", "password": "pass123"}).json()["access_token"]
    
    resp = client.delete(f"/api/bookings/{b_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403

def test_cancel_booking_not_found(client, auth_headers):
    resp = client.delete("/api/bookings/999", headers=auth_headers)
    assert resp.status_code == 404