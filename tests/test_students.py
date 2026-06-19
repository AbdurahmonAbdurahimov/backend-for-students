def test_create_student(client, auth_headers):
    response = client.post(
        "/api/students",
        json={
            "full_name": "Test Student",
            "email": "teststudent@example.com",
            "phone": "+998901234567",
            "age": 22,
            "group_name": "Backend-101",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["data"]["full_name"] == "Test Student"


def test_list_students(client, auth_headers):
    response = client.get("/api/students", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert "items" in body["data"]
    assert "total" in body["data"]


def test_get_student(client, auth_headers):
    create_resp = client.post(
        "/api/students",
        json={"full_name": "Get Student", "email": "getstudent@example.com"},
        headers=auth_headers,
    )
    student_id = create_resp.json()["data"]["id"]
    response = client.get(f"/api/students/{student_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["data"]["id"] == student_id


def test_get_student_not_found(client, auth_headers):
    response = client.get("/api/students/99999", headers=auth_headers)
    assert response.status_code == 404


def test_patch_student(client, auth_headers):
    create_resp = client.post(
        "/api/students",
        json={"full_name": "Patch Me", "email": "patchme@example.com"},
        headers=auth_headers,
    )
    student_id = create_resp.json()["data"]["id"]
    response = client.patch(
        f"/api/students/{student_id}",
        json={"group_name": "Frontend-101"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["data"]["group_name"] == "Frontend-101"


def test_delete_student(client, auth_headers):
    create_resp = client.post(
        "/api/students",
        json={"full_name": "Delete Me", "email": "deleteme@example.com"},
        headers=auth_headers,
    )
    student_id = create_resp.json()["data"]["id"]
    response = client.delete(f"/api/students/{student_id}", headers=auth_headers)
    assert response.status_code == 200
    get_resp = client.get(f"/api/students/{student_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_search_students(client, auth_headers):
    client.post(
        "/api/students",
        json={"full_name": "Searchable Ali", "email": "searchali@example.com"},
        headers=auth_headers,
    )
    response = client.get("/api/students?search=Searchable", headers=auth_headers)
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert any("Searchable" in s["full_name"] for s in items)


def test_invalid_age(client, auth_headers):
    response = client.post(
        "/api/students",
        json={"full_name": "Invalid Age", "email": "invalidage@example.com", "age": 5},
        headers=auth_headers,
    )
    assert response.status_code == 422
