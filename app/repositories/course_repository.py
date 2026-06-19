from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import Optional, Tuple, List
from app.models.course import Course


class CourseRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, course_id: int) -> Optional[Course]:
        return self.db.get(Course, course_id)

    def get_by_name(self, name: str) -> Optional[Course]:
        stmt = select(Course).where(Course.name == name)
        return self.db.scalars(stmt).first()

    def name_exists(self, name: str, exclude_id: Optional[int] = None) -> bool:
        stmt = select(Course.id).where(Course.name == name)
        if exclude_id is not None:
            stmt = stmt.where(Course.id != exclude_id)
        return self.db.scalars(stmt).first() is not None

    def list(
        self,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Course], int]:
        stmt = select(Course)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(count_stmt) or 0

        stmt = stmt.order_by(Course.created_at.desc())
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        courses = list(self.db.scalars(stmt).all())
        return courses, total

    def create(self, **kwargs) -> Course:
        course = Course(**kwargs)
        self.db.add(course)
        self.db.commit()
        self.db.refresh(course)
        return course

    def update(self, course: Course, **kwargs) -> Course:
        for key, value in kwargs.items():
            if value is not None:
                setattr(course, key, value)
        self.db.commit()
        self.db.refresh(course)
        return course

    def delete(self, course: Course) -> None:
        self.db.delete(course)
        self.db.commit()
