from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.services.course_service import CourseService
from app.schemas.course import CourseCreate, CourseUpdate
from app.schemas.common import success_response
from app.models.user import User

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.get(
    "",
    summary="List courses",
    description="Returns a paginated list of all courses.",
)
def list_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = CourseService(db)
    result = service.list_courses(page=page, page_size=page_size)
    return success_response("Courses retrieved successfully", result.model_dump())


@router.get(
    "/{course_id}",
    summary="Get a course",
    description="Returns a single course by ID.",
)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = CourseService(db)
    course = service.get_course(course_id)
    return success_response("Course retrieved successfully", course.model_dump())


@router.post(
    "",
    summary="Create a course",
    description="Creates a new course.",
    status_code=201,
)
def create_course(
    data: CourseCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = CourseService(db)
    course = service.create_course(data)
    return success_response("Course created successfully", course.model_dump())


@router.put(
    "/{course_id}",
    summary="Update a course (full)",
    description="Fully replaces a course record.",
)
def update_course(
    course_id: int,
    data: CourseCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = CourseService(db)
    update_data = CourseUpdate(**data.model_dump())
    course = service.update_course(course_id, update_data)
    return success_response("Course updated successfully", course.model_dump())


@router.delete(
    "/{course_id}",
    summary="Delete a course",
    description="Permanently deletes a course and all its enrollments.",
)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = CourseService(db)
    service.delete_course(course_id)
    return success_response("Course deleted successfully")
