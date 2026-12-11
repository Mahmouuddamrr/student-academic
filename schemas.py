from pydantic import BaseModel, EmailStr


class StudentRegister(BaseModel):
    full_name: str
    student_code: str
    email: EmailStr
    phone: str
    password: str


class StudentLogin(BaseModel):
    student_code: str
    password: str
class ChangePassword(BaseModel):
    student_code: str
    old_password: str
    new_password: str