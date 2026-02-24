def test_create_user(client):

    body = """{
      \"name\": \"test\",
      \"email\": \"my-test@test.com\",
      \"password\": \"asdfasdfasdfasd\",
      \"address\": {
        \"street\": \"c/test, n 1\",
        \"city\": \"Test City\",
        \"postal_code\": \"01001\"
      }
    }"""

    response = client.post("/user", content=body)

    assert response.status_code == 200
    json_response = response.json()

    assert json_response["user_id"] is not None
