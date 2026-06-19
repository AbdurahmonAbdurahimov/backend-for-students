import math
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.student_repository import StudentRepository
from app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    StudentListResponse,
)


class StudentService:
    def __init__(self, db: Session):
        self.repo = StudentRepository(db)

    def list_students(
        self,
        search=None,
        group_name=None,
        age=None,
        course_id=None,
        sort_by="created_at",
        order="desc",
        page=1,
        page_size=10,
    ) -> StudentListResponse:
        students, total = self.repo.list(
            search=search,
            group_name=group_name,
            age=age,
            course_id=course_id,
            sort_by=sort_by,
            order=order,
            page=page,
            page_size=page_size,
        )
        total_pages = math.ceil(total / page_size) if total > 0 else 1
        return StudentListResponse(
            items=[StudentResponse.model_validate(s) for s in students],
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        )

    def get_student(self, student_id: int) -> StudentResponse:
        student = self.repo.get_by_id(student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
        return StudentResponse.model_validate(student)

    def create_student(self, data: StudentCreate) -> StudentResponse:
        if self.repo.email_exists(data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists",
            )
        student = self.repo.create(
            full_name=data.full_name,
            email=data.email,
            phone=data.phone,
            age=data.age,
            group_name=data.group_name,
        )
        return StudentResponse.model_validate(student)

    def update_student(self, student_id: int, data: StudentUpdate) -> StudentResponse:
        student = self.repo.get_by_id(student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
        if data.email and self.repo.email_exists(data.email, exclude_id=student_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists",
            )
        updated = self.repo.update(student, **data.model_dump(exclude_unset=True))
        return StudentResponse.model_validate(updated)

    def delete_student(self, student_id: int) -> None:
        student = self.repo.get_by_id(student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
        self.repo.delete(student)
