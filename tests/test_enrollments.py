def test_enroll_and_list(client, auth_headers):
    student_resp = client.post(
        "/api/students",
        json={"full_name": "Enroll Student", "email": "enrollstudent@example.com"},
        headers=auth_headers,
    )
    student_id = student_resp.json()["data"]["id"]

    course_resp = client.post(
        "/api/courses",
        json={"name": "Enroll Course", "duration_weeks": 4},
        headers=auth_headers,
    )
    course_id = course_resp.json()["data"]["id"]

    enroll_resp = client.post(
        "/api/enrollments",
        json={"student_id": student_id, "course_id": course_id},
        headers=auth_headers,
    )
    assert enroll_resp.status_code == 201

    courses_resp = client.get(f"/api/students/{student_id}/courses", headers=auth_headers)
    assert courses_resp.status_code == 200
    courses = courses_resp.json()["data"]["courses"]
    assert any(c["id"] == course_id for c in courses)


def test_duplicate_enrollment(client, auth_headers):
    student_resp = client.post(
        "/api/students",
        json={"full_name": "Dup Student", "email": "dupstudent@example.com"},
        headers=auth_headers,
    )
    student_id = student_resp.json()["data"]["id"]

    course_resp = client.post(
        "/api/courses",
        json={"name": "Dup Course", "duration_weeks": 4},
        headers=auth_headers,
    )
    course_id = course_resp.json()["data"]["id"]

    client.post(
        "/api/enrollments",
        json={"student_id": student_id, "course_id": course_id},
        headers=auth_headers,
    )
    resp2 = client.post(
        "/api/enrollments",
        json={"student_id": student_id, "course_id": course_id},
        headers=auth_headers,
    )
    assert resp2.status_code == 409
