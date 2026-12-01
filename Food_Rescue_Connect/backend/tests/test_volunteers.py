from app import app


def test_register_volunteer_rejects_missing_fields():
    client = app.test_client()
    response = client.post(
        "/api/volunteers",
        json={"name": "Test Volunteer"}
    )
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_register_volunteer_rejects_empty_fields():
    client = app.test_client()
    response = client.post(
        "/api/volunteers",
        json={
            "volunteer_id": "",
            "name": "Test Volunteer",
            "phone": "9876543210"
        }
    )
    assert response.status_code == 400


def test_assign_volunteer_rejects_missing_fields():
    client = app.test_client()
    response = client.post(
        "/api/volunteers/assign",
        json={"volunteer_id": "VOL001"}
    )
    assert response.status_code == 400


def test_update_availability_rejects_invalid_value():
    client = app.test_client()
    response = client.patch(
        "/api/volunteers/VOL001/availability",
        json={"is_available": "yes"}
    )
    assert response.status_code == 400
