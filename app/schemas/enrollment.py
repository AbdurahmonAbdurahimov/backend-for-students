from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.schemas.course import CourseResponse
from app.schemas.student import StudentResponse


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int

    model_config = {
        "json_schema_extra": {
            "examples": [{"student_id": 1, "course_id": 3}]
        }
    }


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime

    model_config = {"from_attributes": True}


class StudentCoursesResponse(BaseModel):
    student_id: int
    courses: List[CourseResponse]


class CourseStudentsResponse(BaseModel):
    course_id: int
    students: List[StudentResponse]
