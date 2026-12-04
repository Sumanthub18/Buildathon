from app import app


def test_delivery_cannot_be_marked_delivered_without_otp():
    client = app.test_client()

    response = client.patch(
        "/api/tracking/test-request/status",
        json={"status": "Delivered"}
    )

    assert response.status_code == 400
    assert response.get_json()["message"] == "Invalid delivery status"


def test_pickup_cannot_be_marked_picked_up_without_otp():
    client = app.test_client()

    response = client.patch(
        "/api/tracking/test-request/status",
        json={"status": "Picked Up"}
    )

    assert response.status_code == 400
    assert response.get_json()["message"] == "Invalid delivery status"
