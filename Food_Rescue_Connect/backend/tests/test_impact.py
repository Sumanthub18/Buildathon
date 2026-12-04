from app import app


def test_impact_endpoint_exists():
    client = app.test_client()
    response = client.get("/api/impact")

    assert response.status_code in [200, 500]


def test_impact_endpoint_returns_json():
    client = app.test_client()
    response = client.get("/api/impact")

    assert response.is_json
