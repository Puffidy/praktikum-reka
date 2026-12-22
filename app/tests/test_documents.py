def test_create_and_get_document(client):
    created = client.post("/documents", json={"title": "Prvi", "content": "Docker i Kubernetes"})
    assert created.status_code == 201
    doc_id = created.json()["id"]

    response = client.get(f"/documents/{doc_id}")
    assert response.status_code == 200
    assert response.json()["content"] == "Docker i Kubernetes"


def test_get_missing_document_returns_404(client):
    response = client.get("/documents/999")
    assert response.status_code == 404


def test_search_finds_document_case_insensitive(client):
    client.post("/documents", json={"title": "Prvi", "content": "Docker i Kubernetes"})
    response = client.get("/search", params={"q": "DOCKER"})
    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_search_second_call_is_cached(client):
    client.post("/documents", json={"title": "Prvi", "content": "Docker"})
    first = client.get("/search", params={"q": "docker"})
    second = client.get("/search", params={"q": "docker"})
    assert first.json()["cached"] is False
    assert second.json()["cached"] is True


def test_search_works_when_redis_down(client, redis_server):
    client.post("/documents", json={"title": "Prvi", "content": "Docker"})
    redis_server.connected = False
    response = client.get("/search", params={"q": "docker"})
    assert response.status_code == 200
    assert response.json()["count"] == 1
