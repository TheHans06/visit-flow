import pytest
from backend import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "t.db"), "test-secret").test_client()


@pytest.fixture
def h(client):
    t = client.post("/api/auth/login", json={"username": "rina", "password": "rina123"}).get_json()["token"]
    return {"Authorization": f"Bearer {t}"}


def test_requires_auth(client):
    assert client.get("/api/activities").status_code == 401
    assert client.get("/api/activities", headers={"Authorization": "Bearer x"}).status_code == 401


def test_login_wrong_password(client):
    assert client.post("/api/auth/login", json={"username": "rina", "password": "salah"}).status_code == 401


def test_combined_filters(client, h):
    r = client.get("/api/activities?segment=B2G&status=VISITED&search=melati", headers=h).get_json()
    assert [d["entityName"] for d in r["data"]] == ["Kantor Layanan Melati"]


def test_date_range_is_inclusive(client, h):
    r = client.get("/api/activities?from=2026-03-01&to=2026-03-31", headers=h).get_json()
    dates = [d["visitDate"] for d in r["data"]]
    assert "2026-03-01" in dates and "2026-03-31" in dates and len(dates) == 4


def test_summary_matches_list(client, h):
    r = client.get("/api/activities?segment=B2B", headers=h).get_json()
    assert r["summary"]["total"] == len(r["data"])
    assert r["summary"]["VISITED"] + r["summary"]["NOT_VISITED"] == len(r["data"])


def test_invalid_range_and_empty(client, h):
    assert client.get("/api/activities?from=2026-05-01&to=2026-04-01", headers=h).status_code == 400
    assert client.get("/api/activities?search=zzz", headers=h).get_json()["data"] == []


def test_create_validation(client, h):
    r = client.post("/api/activities", json={}, headers=h)
    assert r.status_code == 422 and {"entityId", "segment", "visitDate"} <= set(r.get_json()["fields"])
    r = client.post("/api/activities", json={"entityId": "ent-001", "segment": "B2B", "visitDate": "2026-03-15"}, headers=h)
    assert r.status_code == 422 and "segment" in r.get_json()["fields"]


def test_create_records_sales_name(client, h):
    r = client.post("/api/activities", json={"entityId": "ent-001", "segment": "B2G", "visitDate": "2026-03-15"}, headers=h)
    assert r.status_code == 201
    body = r.get_json()
    assert body["salesName"] == "Rina Sales" and body["status"] == "NOT_VISITED"


def test_patch_status_persists(client, h):
    assert client.patch("/api/activities/2", json={"status": "VISITED"}, headers=h).get_json()["status"] == "VISITED"
    rows = client.get("/api/activities?status=VISITED", headers=h).get_json()["data"]
    assert 2 in [d["id"] for d in rows]
    assert client.patch("/api/activities/2", json={"status": "X"}, headers=h).status_code == 422
    assert client.patch("/api/activities/999", json={"status": "VISITED"}, headers=h).status_code == 404


def test_entities_distinguish_same_name_by_type(client, h):
    d = client.get("/api/entities?search=Kantor Layanan Melati", headers=h).get_json()["data"]
    assert sorted(e["type"] for e in d) == ["Instansi", "Perusahaan"]


def test_entities_history_fallback(client, h):
    r = client.get("/api/entities?search=Teratai", headers=h).get_json()
    assert r["source"] == "history" and r["data"][0]["id"] == "hist-001"
    ok = client.post("/api/activities", json={"entityId": "hist-001", "segment": "B2G", "visitDate": "2026-05-01"}, headers=h)
    assert ok.status_code == 201
