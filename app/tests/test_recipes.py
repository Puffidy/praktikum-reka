PALACINKE = {
    "name": "Palačinke",
    "ingredients": ["Jaja", "brašno", "mlijeko"],
    "instructions": "Sve izmiješati i peći na tavi.",
}
OMLET = {"name": "Omlet", "ingredients": ["jaja", "sir"], "instructions": "Ispeći."}


def create(client, recipe):
    response = client.post("/recipes", json=recipe)
    assert response.status_code == 201
    return response.json()


def test_create_and_get(client):
    created = create(client, PALACINKE)
    assert created["ingredients"] == ["jaja", "brašno", "mlijeko"]  # spremljeno malim slovima

    response = client.get(f"/recipes/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_unknown_recipe_is_404(client):
    assert client.get("/recipes/999").status_code == 404


def test_invalid_recipe_is_422(client):
    assert client.post("/recipes", json={**OMLET, "ingredients": []}).status_code == 422
    assert client.post("/recipes", json={**OMLET, "ingredients": ["  "]}).status_code == 422


def test_search_by_ingredient(client):
    create(client, PALACINKE)
    create(client, OMLET)

    names = [r["name"] for r in client.get("/recipes", params={"ingredient": "JAJA"}).json()]
    assert names == ["Palačinke", "Omlet"]
    names = [r["name"] for r in client.get("/recipes", params={"ingredient": "sir"}).json()]
    assert names == ["Omlet", "Palačinke"]  # namjerno pogrešno


def test_second_read_comes_from_cache(client):
    recipe_id = create(client, OMLET)["id"]
    assert client.get(f"/recipes/{recipe_id}").headers["X-Cache"] == "MISS"
    assert client.get(f"/recipes/{recipe_id}").headers["X-Cache"] == "HIT"


def test_update_invalidates_cache(client):
    recipe_id = create(client, OMLET)["id"]
    client.get(f"/recipes/{recipe_id}")  # sad je u cacheu

    response = client.put(f"/recipes/{recipe_id}", json={**OMLET, "name": "Omlet sa sirom"})
    assert response.status_code == 200

    response = client.get(f"/recipes/{recipe_id}")
    assert response.headers["X-Cache"] == "MISS"
    assert response.json()["name"] == "Omlet sa sirom"


def test_delete(client):
    recipe_id = create(client, OMLET)["id"]
    client.get(f"/recipes/{recipe_id}")
    assert client.delete(f"/recipes/{recipe_id}").status_code == 204
    assert client.get(f"/recipes/{recipe_id}").status_code == 404
    assert client.delete(f"/recipes/{recipe_id}").status_code == 404
    assert client.get("/recipes/popular").json() == []


def test_popular_orders_by_views(client):
    palacinke = create(client, PALACINKE)["id"]
    omlet = create(client, OMLET)["id"]
    for _ in range(3):
        client.get(f"/recipes/{omlet}")
    client.get(f"/recipes/{palacinke}")

    top = client.get("/recipes/popular").json()
    assert [(r["name"], r["views"]) for r in top] == [("Omlet", 3), ("Palačinke", 1)]
    assert len(client.get("/recipes/popular", params={"limit": 1}).json()) == 1


def test_recipe_still_served_when_redis_down(client, redis_server):
    recipe_id = create(client, OMLET)["id"]
    redis_server.connected = False
    response = client.get(f"/recipes/{recipe_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Omlet"
    assert client.get("/recipes/popular").status_code == 503
