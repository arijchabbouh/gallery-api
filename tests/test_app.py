import pytest

from app.main import app, galleries, visits


@pytest.fixture
def client():
    galleries.clear()
    visits.clear()
    return app.test_client() 

def new_gallery(client, artist="arij"):
    body = {"name": "Pixel Dreams", "theme": "retro", "artist": artist}
    return client.post("/galleries", json=body).json["id"]

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}

def test_first_visit_gives_points(client):
    gid = new_gallery(client)
    response = client.post("/visits", json={"visitor": "nour", "gallery_id": gid})
    assert response.status_code == 201
    assert response.json["points"] == 10

def test_create_gallery(client):
    response = client.post("/galleries", json={"name": "Pixel Dreams", "theme": "retro", "artist": "arij"})
    assert response.status_code == 201
    assert response.json["name"] == "Pixel Dreams"
    assert response.json["theme"] == "retro"
    assert response.json["artist"] == "arij"

def test_create_gallery_missing_field(client):
    response = client.post("/galleries", json={"name": "Pixel Dreams", "theme": "retro"})
    assert response.status_code == 400
    assert "error" in response.json

def test_get_unkown_gallery(client):
    response = client.get("/galleries/unknown")
    assert response.status_code == 404
    assert "error" in response.json

def test_artist_galleries(client):
    new_gallery(client, artist="arij")
    new_gallery(client, artist="arij")
    new_gallery(client, artist="nour")
    response = client.get("/artists/arij/galleries")
    assert response.status_code == 200
    assert len(response.json) == 2

def test_repeat_visit_gives_no_points(client):
    gid=new_gallery(client)
    client.post("/visits", json={"visitor": "nour", "gallery_id": gid})
    response = client.post("/visits" ,json={"visitor": "nour", "gallery_id":gid})
    assert response.status_code == 201
    assert response.json["points"] == 0

def test_self_visit_gives_no_points(client):
    gid=new_gallery(client, artist="nour")
    response = client.post("/visits" ,json={"visitor": "nour", "gallery_id":gid})
    assert response.status_code == 201
    assert response.json["points"] == 0

def test_bronze_badge(client):
    gid=new_gallery(client, artist="nour")
    for i in range(3):
        client.post("/visits", json={"visitor": f"visitor{i}", "gallery_id": gid})
    response = client.get("/artists/nour")
    assert response.status_code == 200
    assert response.json["badge"] == "bronze"

def test_leaderboard_order(client):
    gid1=new_gallery(client, artist="arij")
    gid2=new_gallery(client, artist="nour")
    client.post("/visits", json={"visitor": "visitor1", "gallery_id": gid1})
    client.post("/visits", json={"visitor": "visitor2", "gallery_id": gid1})
    client.post("/visits", json={"visitor": "visitor3", "gallery_id": gid2})
    response = client.get("/leaderboard")
    assert response.status_code == 200
    assert response.json[0]["artist"] == "arij"
    assert response.json[1]["artist"] == "nour"

def test_visit_metric(client):
    gid = new_gallery(client)
    client.post("/visits", json={"visitor": "nour", "gallery_id": gid})
    body = client.get("/metrics").data.decode()
    assert 'gallery_visits_total{gallery="Pixel Dreams"}' in body

