def test_register_success(client):
    resp = client.post("/api/auth/register", json={"username": "user1", "email": "u1@test.com", "password": "password123"})
    assert resp.status_code == 201

def test_register_duplicate_username(client):
    client.post("/api/auth/register", json={"username": "user2", "email": "u2@test.com", "password": "password123"})
    resp = client.post("/api/auth/register", json={"username": "user2", "email": "u3@test.com", "password": "password123"})
    assert resp.status_code == 400

def test_login_success(client):
    client.post("/api/auth/register", json={"username": "user3", "email": "u3@test.com", "password": "password123"})
    resp = client.post("/api/auth/login", json={"username": "user3", "password": "password123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()

def test_login_wrong_password(client):
    client.post("/api/auth/register", json={"username": "user4", "email": "u4@test.com", "password": "password123"})
    resp = client.post("/api/auth/login", json={"username": "user4", "password": "wrong"})
    assert resp.status_code == 401

def test_refresh_token_success(client):
    client.post("/api/auth/register", json={"username": "user5", "email": "u5@test.com", "password": "password123"})
    login_resp = client.post("/api/auth/login", json={"username": "user5", "password": "password123"})
    refresh_token = login_resp.json()["refresh_token"]
    resp = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()

def test_refresh_token_invalid(client):
    resp = client.post("/api/auth/refresh", json={"refresh_token": "invalid"})
    assert resp.status_code == 401