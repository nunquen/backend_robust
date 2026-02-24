def test_health_status(client):
    response = client.get("/status/healthcheck")

    assert response.status_code == 204
    assert response.content == b""


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
