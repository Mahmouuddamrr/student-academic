from database import SessionLocal
import models
from auth import hash_password

FIRST_NAMES = [
    "Ahmed", "Mohamed", "Omar", "Youssef", "Mahmoud",
    "Ali", "Hassan", "Mostafa", "Amr", "Khaled",
    "Ibrahim", "Tarek", "Mina", "Peter", "Andrew",
    "Karim", "Ziad", "Adel", "Samir", "Fady"
]

LAST_NAMES = [
    "Mohamed", "Hassan", "Ali", "Ibrahim", "Mahmoud",
    "Samir", "Ahmed", "Khalil", "Mostafa", "Tarek"
]

db = SessionLocal()

try:
    courses = db.query(models.Course).all()

    if not courses:
        print("No courses found. Add courses first.")
    else:
        password_hash = hash_password("123")
        added = 0

        for i in range(200):
            student_code = str(700000001 + i)
            phone = "011" + str(i + 1).zfill(8)
            email = f"student{student_code}@example.com"

            student = db.query(models.Student).filter(
                models.Student.student_code == student_code
            ).first()

            if not student:
                first_name = FIRST_NAMES[i // 10]
                last_name = LAST_NAMES[i % 10]

                student = models.Student(
                    full_name=f"{first_name} {last_name}",
                    student_code=student_code,
                    email=email,
                    phone=phone,
                    password=password_hash
                )

                db.add(student)
                db.flush()
                added += 1

            for course in courses:
                enrollment = db.query(models.StudentCourse).filter(
                    models.StudentCourse.student_id == student.id,
                    models.StudentCourse.course_id == course.id
                ).first()

                if not enrollment:
                    db.add(models.StudentCourse(
                        student_id=student.id,
                        course_id=course.id
                    ))

        db.commit()

        print("Process completed!")
        print(f"New students added: {added}")
        print(f"Courses per student: {len(courses)}")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()