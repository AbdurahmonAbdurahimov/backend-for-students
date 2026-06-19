from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.services.student_service import StudentService
from app.schemas.student import StudentCreate, StudentUpdate
from app.schemas.common import success_response
from app.models.user import User

router = APIRouter(prefix="/students", tags=["Students"])


@router.get(
    "",
    summary="List students",
    description=(
        "Returns a paginated list of students. "
        "Supports search by name/email, filtering by group_name, age, or course_id, "
        "and sorting by any field."
    ),
)
def list_students(
    search: Optional[str] = Query(None, description="Search by full_name or email"),
    group_name: Optional[str] = Query(None, description="Filter by group name"),
    age: Optional[int] = Query(None, description="Filter by exact age"),
    course_id: Optional[int] = Query(None, description="Filter by enrolled course ID"),
    sort_by: str = Query("created_at", description="Sort field: full_name, email, age, group_name, created_at"),
    order: str = Query("desc", description="Sort order: asc or desc"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    result = service.list_students(
        search=search,
        group_name=group_name,
        age=age,
        course_id=course_id,
        sort_by=sort_by,
        order=order,
        page=page,
        page_size=page_size,
    )
    return success_response("Students retrieved successfully", result.model_dump())


@router.get(
    "/{student_id}",
    summary="Get a student",
    description="Returns a single student by ID.",
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    student = service.get_student(student_id)
    return success_response("Student retrieved successfully", student.model_dump())


@router.post(
    "",
    summary="Create a student",
    description="Creates a new student record. Requires authentication.",
    status_code=201,
)
def create_student(
    data: StudentCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    student = service.create_student(data)
    return success_response("Student created successfully", student.model_dump())


@router.put(
    "/{student_id}",
    summary="Update a student (full)",
    description="Fully replaces a student record. All fields must be provided.",
)
def update_student(
    student_id: int,
    data: StudentCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    from app.schemas.student import StudentUpdate
    update_data = StudentUpdate(**data.model_dump())
    student = service.update_student(student_id, update_data)
    return success_response("Student updated successfully", student.model_dump())


@router.patch(
    "/{student_id}",
    summary="Partially update a student",
    description="Updates only the provided fields on a student record.",
)
def patch_student(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    student = service.update_student(student_id, data)
    return success_response("Student updated successfully", student.model_dump())


@router.delete(
    "/{student_id}",
    summary="Delete a student",
    description="Permanently deletes a student and all their enrollments.",
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = StudentService(db)
    service.delete_student(student_id)
    return success_response("Student deleted successfully")
