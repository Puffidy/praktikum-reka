def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["checks"] == {"database": "ok", "redis": "ok"}


def test_health_503_when_redis_down(client, redis_server):
    redis_server.connected = False
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["checks"]["redis"] == "error"


def test_root_has_version(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "version" in response.json()


