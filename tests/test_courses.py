def test_create_course(client, auth_headers):
    response = client.post(
        "/api/courses",
        json={"name": "Test Course", "description": "A test course", "duration_weeks": 4},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["data"]["name"] == "Test Course"


def test_list_courses(client, auth_headers):
    response = client.get("/api/courses", headers=auth_headers)
    assert response.status_code == 200
    assert "items" in response.json()["data"]


def test_get_course_not_found(client, auth_headers):
    response = client.get("/api/courses/99999", headers=auth_headers)
    assert response.status_code == 404


def test_delete_course(client, auth_headers):
    create_resp = client.post(
        "/api/courses",
        json={"name": "To Delete Course", "duration_weeks": 2},
        headers=auth_headers,
    )
    course_id = create_resp.json()["data"]["id"]
    response = client.delete(f"/api/courses/{course_id}", headers=auth_headers)
    assert response.status_code == 200
