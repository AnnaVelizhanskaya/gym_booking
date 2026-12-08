def test_get_halls_empty(client):
    resp = client.get("/api/halls")
    assert resp.status_code == 200
    assert resp.json() == []

def test_create_hall_admin(client, admin_headers):
    resp = client.post("/api/halls", headers=admin_headers, json={"name": "Hall 1", "capacity": 20})
    assert resp.status_code == 201
    assert resp.json()["name"] == "Hall 1"

def test_create_hall_client_forbidden(client, auth_headers):
    resp = client.post("/api/halls", headers=auth_headers, json={"name": "Hall 2", "capacity": 20})
    assert resp.status_code == 403

def test_get_hall_by_id(client, admin_headers):
    res = client.post("/api/halls", headers=admin_headers, json={"name": "Hall 3", "capacity": 20})
    hall_id = res.json()["id"]
    resp = client.get(f"/api/halls/{hall_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Hall 3"

def test_get_hall_not_found(client):
    resp = client.get("/api/halls/999")
    assert resp.status_code == 404

def test_update_hall(client, admin_headers):
    res = client.post("/api/halls", headers=admin_headers, json={"name": "Hall 4", "capacity": 20})
    hall_id = res.json()["id"]
    resp = client.put(f"/api/halls/{hall_id}", headers=admin_headers, json={"name": "Updated Hall"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated Hall"

def test_delete_hall(client, admin_headers):
    res = client.post("/api/halls", headers=admin_headers, json={"name": "Hall 5", "capacity": 20})
    hall_id = res.json()["id"]
    resp = client.delete(f"/api/halls/{hall_id}", headers=admin_headers)
    assert resp.status_code == 204
    assert client.get(f"/api/halls/{hall_id}").status_code == 404