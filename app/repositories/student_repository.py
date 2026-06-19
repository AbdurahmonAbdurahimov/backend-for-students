from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from typing import Optional, Tuple, List
from app.models.student import Student
from app.models.enrollment import Enrollment


class StudentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, student_id: int) -> Optional[Student]:
        return self.db.get(Student, student_id)

    def get_by_email(self, email: str) -> Optional[Student]:
        stmt = select(Student).where(Student.email == email)
        return self.db.scalars(stmt).first()

    def email_exists(self, email: str, exclude_id: Optional[int] = None) -> bool:
        stmt = select(Student.id).where(Student.email == email)
        if exclude_id is not None:
            stmt = stmt.where(Student.id != exclude_id)
        return self.db.scalars(stmt).first() is not None

    def list(
        self,
        search: Optional[str] = None,
        group_name: Optional[str] = None,
        age: Optional[int] = None,
        course_id: Optional[int] = None,
        sort_by: str = "created_at",
        order: str = "desc",
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Student], int]:
        stmt = select(Student)

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Student.full_name.ilike(pattern),
                    Student.email.ilike(pattern),
                )
            )

        if group_name:
            stmt = stmt.where(Student.group_name == group_name)

        if age is not None:
            stmt = stmt.where(Student.age == age)

        if course_id is not None:
            stmt = stmt.join(Enrollment, Student.id == Enrollment.student_id).where(
                Enrollment.course_id == course_id
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(count_stmt) or 0

        allowed_sort = {"full_name", "email", "age", "group_name", "created_at", "updated_at"}
        sort_col = sort_by if sort_by in allowed_sort else "created_at"
        col = getattr(Student, sort_col)
        stmt = stmt.order_by(col.asc() if order == "asc" else col.desc())

        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        students = list(self.db.scalars(stmt).all())
        return students, total

    def create(self, **kwargs) -> Student:
        student = Student(**kwargs)
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        return student

    def update(self, student: Student, **kwargs) -> Student:
        for key, value in kwargs.items():
            if value is not None:
                setattr(student, key, value)
        self.db.commit()
        self.db.refresh(student)
        return student

    def delete(self, student: Student) -> None:
        self.db.delete(student)
        self.db.commit()
