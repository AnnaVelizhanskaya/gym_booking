import pytest
from datetime import datetime, timezone, timedelta

@pytest.fixture()
def sample_hall(client, admin_headers):
    res = client.post("/api/halls", headers=admin_headers, json={"name": "Training Hall", "capacity": 20})
    return res.json()["id"]

def test_create_training_admin(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc) + timedelta(days=1)
    resp = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    assert resp.status_code == 201
    assert resp.json()["free_seats"] == 10

def test_create_training_invalid_dates(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc)
    resp = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now - timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    assert resp.status_code == 400

def test_create_training_client_forbidden(client, auth_headers, sample_hall):
    now = datetime.now(timezone.utc)
    resp = client.post("/api/trainings", headers=auth_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    assert resp.status_code == 403

def test_get_trainings_list(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc) + timedelta(days=1)
    client.post("/api/trainings", headers=admin_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    resp = client.get("/api/trainings")
    assert resp.status_code == 200
    assert len(resp.json()) > 0

def test_update_training_admin(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc) + timedelta(days=1)
    res = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    t_id = res.json()["id"]
    resp = client.put(f"/api/trainings/{t_id}", headers=admin_headers, json={"title": "Updated Yoga"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated Yoga"

def test_update_training_not_found(client, admin_headers):
    resp = client.put("/api/trainings/999", headers=admin_headers, json={"title": "X"})
    assert resp.status_code == 404

def test_delete_training_admin(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc) + timedelta(days=1)
    res = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Yoga", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    t_id = res.json()["id"]
    resp = client.delete(f"/api/trainings/{t_id}", headers=admin_headers)
    assert resp.status_code == 204

def test_delete_training_trainer_forbidden(client, trainer_headers, sample_hall):
    # Удалять может только админ (по вашему коду)
    resp = client.delete("/api/trainings/1", headers=trainer_headers)
    assert resp.status_code == 403

def test_get_training_by_id(client, admin_headers, sample_hall):
    now = datetime.now(timezone.utc) + timedelta(days=1)
    res = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Find Me", "hall_id": sample_hall, "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 500, "training_type": "group"
    })
    t_id = res.json()["id"]
    resp = client.get(f"/api/trainings/{t_id}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Find Me"

def test_get_training_not_found(client):
    resp = client.get("/api/trainings/999")
    assert resp.status_code == 404