from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.services.enrollment_service import EnrollmentService
from app.schemas.enrollment import EnrollmentCreate
from app.schemas.common import success_response
from app.models.user import User

router = APIRouter(tags=["Enrollments"])


@router.post(
    "/enrollments",
    summary="Enroll a student in a course",
    description="Creates a new enrollment linking a student to a course.",
    status_code=201,
)
def enroll(
    data: EnrollmentCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = EnrollmentService(db)
    enrollment = service.enroll(data)
    return success_response("Student enrolled successfully", enrollment.model_dump())


@router.get(
    "/students/{student_id}/courses",
    summary="Get courses for a student",
    description="Returns all courses that a specific student is enrolled in.",
)
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = EnrollmentService(db)
    result = service.get_student_courses(student_id)
    return success_response("Student courses retrieved successfully", result.model_dump())


@router.get(
    "/courses/{course_id}/students",
    summary="Get students in a course",
    description="Returns all students enrolled in a specific course.",
)
def get_course_students(
    course_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = EnrollmentService(db)
    result = service.get_course_students(course_id)
    return success_response("Course students retrieved successfully", result.model_dump())


@router.delete(
    "/enrollments/{enrollment_id}",
    summary="Delete an enrollment",
    description="Removes a student from a course by enrollment ID.",
)
def delete_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = EnrollmentService(db)
    service.delete_enrollment(enrollment_id)
    return success_response("Enrollment deleted successfully")
