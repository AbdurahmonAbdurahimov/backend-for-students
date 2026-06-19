from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from typing import Optional, List
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.models.course import Course


class EnrollmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, enrollment_id: int) -> Optional[Enrollment]:
        return self.db.get(Enrollment, enrollment_id)

    def exists(self, student_id: int, course_id: int) -> bool:
        stmt = select(Enrollment.id).where(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
        )
        return self.db.scalars(stmt).first() is not None

    def create(self, student_id: int, course_id: int) -> Enrollment:
        enrollment = Enrollment(student_id=student_id, course_id=course_id)
        self.db.add(enrollment)
        self.db.commit()
        self.db.refresh(enrollment)
        return enrollment

    def get_courses_for_student(self, student_id: int) -> List[Course]:
        stmt = (
            select(Course)
            .join(Enrollment, Course.id == Enrollment.course_id)
            .where(Enrollment.student_id == student_id)
            .order_by(Course.name)
        )
        return list(self.db.scalars(stmt).all())

    def get_students_for_course(self, course_id: int) -> List[Student]:
        stmt = (
            select(Student)
            .join(Enrollment, Student.id == Enrollment.student_id)
            .where(Enrollment.course_id == course_id)
            .order_by(Student.full_name)
        )
        return list(self.db.scalars(stmt).all())

    def delete(self, enrollment: Enrollment) -> None:
        self.db.delete(enrollment)
        self.db.commit()
