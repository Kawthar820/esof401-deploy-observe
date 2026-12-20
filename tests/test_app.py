from app.main import app


def client():
    return app.test_client()


def test_health():
    r = client().get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_create_and_get_note():
    c = client()
    r = c.post("/notes", json={"text": "hello"})
    assert r.status_code == 201
    note_id = r.get_json()["id"]
    assert c.get(f"/notes/{note_id}").get_json()["text"] == "hello"


def test_empty_note_rejected():
    assert client().post("/notes", json={"text": ""}).status_code == 400


def test_missing_note_404():
    assert client().get("/notes/nope").status_code == 404


def test_metrics_exposed():
    client().get("/health")
    r = client().get("/metrics")
    assert b"http_requests_total" in r.data
