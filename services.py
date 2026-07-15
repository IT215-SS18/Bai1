from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import Student, Course, Enrollment


def create_enrollment(data, db: Session):

    student = db.query(Student).filter(
        Student.id == data.student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Student is inactive"
        )

    course = db.query(Course).filter(
        Course.id == data.course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    if course.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Course is closed"
        )

    existed = db.query(Enrollment).filter(
        Enrollment.student_id == data.student_id,
        Enrollment.course_id == data.course_id
    ).first()

    if existed:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled"
        )

    total = db.query(Enrollment).filter(
        Enrollment.course_id == data.course_id
    ).count()

    if total >= course.max_students:
        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )

    enrollment = Enrollment(
        student_id=data.student_id,
        course_id=data.course_id
    )

    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)

    return enrollment


def get_student_courses(student_id: int, db: Session):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    courses = []

    for enrollment in student.enrollments:
        courses.append({
            "id": enrollment.course.id,
            "name": enrollment.course.name
        })

    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses
    }