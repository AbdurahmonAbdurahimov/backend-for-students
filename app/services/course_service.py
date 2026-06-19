import math
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.course_repository import CourseRepository
from app.schemas.course import (
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    CourseListResponse,
)


class CourseService:
    def __init__(self, db: Session):
        self.repo = CourseRepository(db)

    def list_courses(self, page: int = 1, page_size: int = 10) -> CourseListResponse:
        courses, total = self.repo.list(page=page, page_size=page_size)
        total_pages = math.ceil(total / page_size) if total > 0 else 1
        return CourseListResponse(
            items=[CourseResponse.model_validate(c) for c in courses],
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        )

    def get_course(self, course_id: int) -> CourseResponse:
        course = self.repo.get_by_id(course_id)
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        return CourseResponse.model_validate(course)

    def create_course(self, data: CourseCreate) -> CourseResponse:
        if self.repo.name_exists(data.name):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A course with this name already exists",
            )
        course = self.repo.create(
            name=data.name,
            description=data.description,
            duration_weeks=data.duration_weeks,
        )
        return CourseResponse.model_validate(course)

    def update_course(self, course_id: int, data: CourseUpdate) -> CourseResponse:
        course = self.repo.get_by_id(course_id)
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        if data.name and self.repo.name_exists(data.name, exclude_id=course_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A course with this name already exists",
            )
        updated = self.repo.update(course, **data.model_dump(exclude_unset=True))
        return CourseResponse.model_validate(updated)

    def delete_course(self, course_id: int) -> None:
        course = self.repo.get_by_id(course_id)
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        self.repo.delete(course)
