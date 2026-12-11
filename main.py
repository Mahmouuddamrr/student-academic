from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
from database import engine, Base, get_db
from auth import hash_password, verify_password
from schemas import StudentRegister, StudentLogin, ChangePassword

app = FastAPI(
    title="Benha University - Student Academy",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Benha University Student Academy",
        "status": "Online"
    }


@app.post("/register")
def register(student: StudentRegister, db: Session = Depends(get_db)):

    existing_email = db.query(models.Student).filter(
        models.Student.email == student.email
    ).first()

    existing_code = db.query(models.Student).filter(
        models.Student.student_code == student.student_code
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    if existing_code:
        raise HTTPException(
            status_code=400,
            detail="Student Code already registered"
        )

    new_student = models.Student(
        full_name=student.full_name,
        student_code=student.student_code,
        email=student.email,
        phone=student.phone,
        password=hash_password(student.password)
    )

    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return {
            "message": "Registration successful",
            "student_id": new_student.id,
            "full_name": new_student.full_name
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )
@app.post("/login")
def login(data: StudentLogin, db: Session = Depends(get_db)):

    student = db.query(models.Student).filter(
        models.Student.student_code == data.student_code
    ).first()

    if not student or not verify_password(data.password, student.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Student Code or Password"
        )

    return {
    "message": "Login successful",
    "student_id": student.id,
    "full_name": student.full_name,
    "student_code": student.student_code,
    "email": student.email,
    "phone": student.phone
}
@app.post("/change-password")
def change_password(
    data: ChangePassword,
    db: Session = Depends(get_db)
):

    student = db.query(models.Student).filter(
        models.Student.student_code == data.student_code
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if not verify_password(data.old_password, student.password):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )

    if len(data.new_password) < 8:
        raise HTTPException(
            status_code=400,
            detail="New password must be at least 8 characters"
        )

    if data.old_password == data.new_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different"
        )

    student.password = hash_password(data.new_password)

    db.commit()

    return {
        "message": "Password changed successfully"
    }
@app.post("/courses")
def add_course(
    course_name: str,
    credit_hours: int,
    db: Session = Depends(get_db)
):
    existing_course = db.query(models.Course).filter(
        models.Course.course_name == course_name
    ).first()

    if existing_course:
        raise HTTPException(
            status_code=400,
            detail="Course already exists"
        )

    course = models.Course(
        course_name=course_name,
        credit_hours=credit_hours
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return {
        "message": "Course added successfully",
        "course_id": course.id,
        "course_name": course.course_name,
        "credit_hours": course.credit_hours
    }
@app.get("/courses")
def get_courses(db: Session = Depends(get_db)):

    courses = db.query(models.Course).all()

    return [
        {
            "id": course.id,
            "course_name": course.course_name,
            "credit_hours": course.credit_hours
        }
        for course in courses
    ]
@app.post("/enroll-course")
def enroll_course(
    student_id: int,
    course_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    course = db.query(models.Course).filter(
        models.Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    existing = db.query(models.StudentCourse).filter(
        models.StudentCourse.student_id == student_id,
        models.StudentCourse.course_id == course_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled in this course"
        )

    enrollment = models.StudentCourse(
        student_id=student_id,
        course_id=course_id
    )

    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)

    return {
        "message": "Student enrolled successfully",
        "student_id": student_id,
        "course_id": course_id
    }
    @app.get("/students/{student_id}/courses")
    def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db)
):
     student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    enrollments = db.query(models.StudentCourse).filter(
        models.StudentCourse.student_id == student_id
    ).all()

    return [
        {
            "course_id": enrollment.course.id,
            "course_name": enrollment.course.course_name,
            "credit_hours": enrollment.course.credit_hours,
            "grade": enrollment.grade
        }
        for enrollment in enrollments
    ]
@app.get("/students/{student_id}/courses")
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    enrollments = db.query(models.StudentCourse).filter(
        models.StudentCourse.student_id == student_id
    ).all()

    return [
        {
            "course_id": enrollment.course.id,
            "course_name": enrollment.course.course_name,
            "credit_hours": enrollment.course.credit_hours,
            "grade": enrollment.grade
        }
        for enrollment in enrollments
    ]
@app.get("/enrollments")
def get_all_enrollments(db: Session = Depends(get_db)):

    enrollments = db.query(models.StudentCourse).all()

    return [
        {
            "enrollment_id": enrollment.id,
            "student_id": enrollment.student.id,
            "student_code": enrollment.student.student_code,
            "full_name": enrollment.student.full_name,
            "course_id": enrollment.course.id,
            "course_name": enrollment.course.course_name,
            "credit_hours": enrollment.course.credit_hours,
            "grade": enrollment.grade
        }
        for enrollment in enrollments
    ]
@app.post("/enroll-course")
def enroll_course(
    student_id: int,
    course_id: int,
    db: Session = Depends(get_db)
):

    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    course = db.query(models.Course).filter(
        models.Course.id == course_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    existing_enrollment = db.query(models.StudentCourse).filter(
        models.StudentCourse.student_id == student_id,
        models.StudentCourse.course_id == course_id
    ).first()

    if existing_enrollment:
        raise HTTPException(
            status_code=400,
            detail="You are already enrolled in this course"
        )

    enrollment = models.StudentCourse(
        student_id=student_id,
        course_id=course_id
    )

    db.add(enrollment)
    db.commit()

    return {
        "message": "Course enrollment successful",
        "course_name": course.course_name
    }