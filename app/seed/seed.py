"""
Seed the database with demo data.

Run inside the container:
    python -m app.seed.seed
"""

import random
from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.student import Student
from app.models.course import Course
from app.models.enrollment import Enrollment

COURSES = [
    ("JavaScript", "Master the language of the web — variables, DOM, async, ES2024.", 8),
    ("React", "Build modern SPAs with React hooks, context, and React Router.", 10),
    ("Vue", "Develop reactive frontends with Vue 3 Composition API.", 8),
    ("TypeScript", "Add static typing to JavaScript and catch bugs at compile time.", 6),
    ("Python", "Learn Python from basics to OOP and standard library.", 8),
    ("Django", "Full-stack web development with Django ORM and templates.", 10),
    ("FastAPI", "Build high-performance REST APIs with FastAPI and Pydantic.", 6),
    ("PostgreSQL", "Relational databases — queries, indexes, joins, and optimization.", 6),
    ("Git", "Version control workflows — branching, merging, rebasing.", 4),
    ("Docker", "Containerise applications with Docker and Docker Compose.", 4),
]

GROUPS = ["Frontend-101", "Frontend-102", "Backend-101", "Backend-102", "Fullstack-101"]

FIRST_NAMES = [
    "Ali", "Bobur", "Jasur", "Dilnoza", "Malika",
    "Sarvar", "Nodira", "Kamol", "Zulfiya", "Eldor",
    "Umid", "Shahlo", "Ravshan", "Feruza", "Jahongir",
    "Nilufar", "Otabek", "Yulduz", "Sanjar", "Hulkar",
]

LAST_NAMES = [
    "Karimov", "Rahimov", "Umarov", "Toshmatov", "Nazarov",
    "Yusupov", "Hamidov", "Sultanov", "Mirzaev", "Xoliqov",
    "Ergashev", "Norqoʻziev", "Baxtiyorov", "Ismoilov", "Fayzullayev",
]


def seed(db: Session) -> None:
    print("🌱  Starting seed...")

    # ── Users ────────────────────────────────────────────────────────────────
    if not db.query(User).filter(User.email == "admin@example.com").first():
        db.add(User(
            full_name="Admin User",
            email="admin@example.com",
            hashed_password=hash_password("admin123"),
            role="admin",
        ))
        print("  ✓ Admin created")

    teacher_emails = [f"teacher{i}@example.com" for i in range(1, 6)]
    for i, email in enumerate(teacher_emails, 1):
        if not db.query(User).filter(User.email == email).first():
            db.add(User(
                full_name=f"Teacher {i}",
                email=email,
                hashed_password=hash_password("teacher123"),
                role="teacher",
            ))
    print("  ✓ Teachers created")

    for i in range(1, 21):
        email = f"student_user{i}@example.com"
        if not db.query(User).filter(User.email == email).first():
            db.add(User(
                full_name=f"Student User {i}",
                email=email,
                hashed_password=hash_password("student123"),
                role="student",
            ))
    print("  ✓ Student users created")

    db.commit()

    # ── Courses ──────────────────────────────────────────────────────────────
    course_objs = []
    for name, description, weeks in COURSES:
        existing = db.query(Course).filter(Course.name == name).first()
        if existing:
            course_objs.append(existing)
        else:
            c = Course(name=name, description=description, duration_weeks=weeks)
            db.add(c)
            db.flush()
            course_objs.append(c)
    db.commit()
    print(f"  ✓ {len(course_objs)} courses created")

    # ── Students ─────────────────────────────────────────────────────────────
    student_objs = []
    for i in range(1, 21):
        email = f"student{i}@example.com"
        existing = db.query(Student).filter(Student.email == email).first()
        if existing:
            student_objs.append(existing)
            continue
        first = FIRST_NAMES[(i - 1) % len(FIRST_NAMES)]
        last = LAST_NAMES[(i - 1) % len(LAST_NAMES)]
        s = Student(
            full_name=f"{first} {last}",
            email=email,
            phone=f"+99890{random.randint(1000000, 9999999)}",
            age=random.randint(17, 30),
            group_name=random.choice(GROUPS),
        )
        db.add(s)
        db.flush()
        student_objs.append(s)
    db.commit()
    print(f"  ✓ {len(student_objs)} students created")

    # ── Enrollments ──────────────────────────────────────────────────────────
    enrollment_count = 0
    for student in student_objs:
        sample_courses = random.sample(course_objs, k=random.randint(2, 5))
        for course in sample_courses:
            exists = (
                db.query(Enrollment)
                .filter(Enrollment.student_id == student.id, Enrollment.course_id == course.id)
                .first()
            )
            if not exists:
                db.add(Enrollment(student_id=student.id, course_id=course.id))
                enrollment_count += 1
    db.commit()
    print(f"  ✓ {enrollment_count} enrollments created")

    print("\n✅  Seed complete!")
    print("   Admin:   admin@example.com   / admin123")
    print("   Teacher: teacher1@example.com / teacher123")
    print("   Student: student_user1@example.com / student123")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
