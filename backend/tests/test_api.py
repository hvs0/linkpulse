"""API tests run against a throwaway SQLite database."""
import os
import tempfile

# Point the app at a temporary database before it is imported.
_db_dir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_db_dir, 'test.db')}"
os.environ["BASE_URL"] = "http://testserver"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_create_link_returns_short_url() -> None:
    with TestClient(app) as client:
        response = client.post("/api/links", json={"url": "https://example.com/docs"})
        assert response.status_code == 201
        body = response.json()
        assert body["target_url"] == "https://example.com/docs"
        assert body["short_url"] == f"http://testserver/s/{body['code']}"
        assert body["clicks"] == 0


def test_rejects_non_http_scheme() -> None:
    with TestClient(app) as client:
        response = client.post("/api/links", json={"url": "javascript:alert(1)"})
        assert response.status_code == 422


def test_redirect_increments_clicks() -> None:
    with TestClient(app) as client:
        created = client.post("/api/links", json={"url": "https://example.com/a"}).json()
        code = created["code"]

        response = client.get(f"/s/{code}", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "https://example.com/a"

        client.get(f"/s/{code}", follow_redirects=False)
        stats = client.get(f"/api/links/{code}").json()
        assert stats["clicks"] == 2


def test_unknown_code_is_404() -> None:
    with TestClient(app) as client:
        assert client.get("/s/doesnotexist").status_code == 404
        assert client.get("/api/links/doesnotexist").status_code == 404


def test_list_returns_newest_first() -> None:
    with TestClient(app) as client:
        first = client.post("/api/links", json={"url": "https://example.com/first"}).json()
        second = client.post("/api/links", json={"url": "https://example.com/second"}).json()
        items = client.get("/api/links?limit=2").json()
        assert [item["code"] for item in items] == [second["code"], first["code"]]
