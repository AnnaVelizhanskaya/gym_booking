import pytest
from datetime import datetime, timezone, timedelta

def test_create_subscription_monthly(client, auth_headers):
    resp = client.post("/api/subscriptions", headers=auth_headers, json={"type": "monthly"})
    assert resp.status_code == 201
    assert resp.json()["type"] == "monthly"

def test_create_subscription_single_no_visits(client, auth_headers):
    resp = client.post("/api/subscriptions", headers=auth_headers, json={"type": "single"})
    assert resp.status_code == 400

def test_create_subscription_single_with_visits(client, auth_headers):
    resp = client.post("/api/subscriptions", headers=auth_headers, json={"type": "single", "visits": 5})
    assert resp.status_code == 201
    assert resp.json()["visits_left"] == 5

def test_get_my_subscriptions(client, auth_headers):
    client.post("/api/subscriptions", headers=auth_headers, json={"type": "monthly"})
    resp = client.get("/api/subscriptions/my", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

def test_subscription_covers_booking(client, auth_headers, admin_headers):
    # Оформляем абонемент
    client.post("/api/subscriptions", headers=auth_headers, json={"type": "monthly"})
    
    # Создаем платную тренировку
    hall = client.post("/api/halls", headers=admin_headers, json={"name": "Sub Hall", "capacity": 10}).json()
    now = datetime.now(timezone.utc) + timedelta(days=1)
    t_id = client.post("/api/trainings", headers=admin_headers, json={
        "title": "Paid", "hall_id": hall["id"], "start_time": now.isoformat(),
        "end_time": (now + timedelta(hours=1)).isoformat(), "max_participants": 10, "price": 1000, "training_type": "group"
    }).json()["id"]
    
    # Бронируем
    resp = client.post("/api/bookings", headers=auth_headers, json={"training_id": t_id})
    assert resp.status_code == 201
    assert resp.json()["payment_status"] == "covered_by_subscription"