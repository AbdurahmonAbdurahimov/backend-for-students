from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentResponse,
    StudentCoursesResponse,
    CourseStudentsResponse,
)
from app.schemas.course import CourseResponse
from app.schemas.student import StudentResponse


class EnrollmentService:
    def __init__(self, db: Session):
        self.repo = EnrollmentRepository(db)
        self.student_repo = StudentRepository(db)
        self.course_repo = CourseRepository(db)

    def enroll(self, data: EnrollmentCreate) -> EnrollmentResponse:
        student = self.student_repo.get_by_id(data.student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

        course = self.course_repo.get_by_id(data.course_id)
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

        if self.repo.exists(data.student_id, data.course_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Student is already enrolled in this course",
            )

        enrollment = self.repo.create(data.student_id, data.course_id)
        return EnrollmentResponse.model_validate(enrollment)

    def get_student_courses(self, student_id: int) -> StudentCoursesResponse:
        student = self.student_repo.get_by_id(student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

        courses = self.repo.get_courses_for_student(student_id)
        return StudentCoursesResponse(
            student_id=student_id,
            courses=[CourseResponse.model_validate(c) for c in courses],
        )

    def get_course_students(self, course_id: int) -> CourseStudentsResponse:
        course = self.course_repo.get_by_id(course_id)
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

        students = self.repo.get_students_for_course(course_id)
        return CourseStudentsResponse(
            course_id=course_id,
            students=[StudentResponse.model_validate(s) for s in students],
        )

    def delete_enrollment(self, enrollment_id: int) -> None:
        enrollment = self.repo.get_by_id(enrollment_id)
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Enrollment not found"
            )
        self.repo.delete(enrollment)
