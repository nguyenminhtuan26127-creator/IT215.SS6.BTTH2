from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field, EmailStr

app = FastAPI(title="Student Management API")

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    email: EmailStr
    age: int = Field(..., gt=0)


# GET ALL + SEARCH + FILTER
@app.get("/students", tags=["Students"])
def get_students(
    keyword: str | None = Query(default=None),
    min_age: int | None = Query(default=None, ge=0),
    max_age: int | None = Query(default=None, ge=0)
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            student for student in result
            if keyword in student["name"].lower()
            or keyword in student["code"].lower()
            or keyword in student["email"].lower()
        ]

    if min_age is not None:
        result = [
            student for student in result
            if student["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            student for student in result
            if student["age"] <= max_age
        ]

    return {
        "status": "success",
        "message": "Lấy danh sách học viên thành công",
        "data": result
    }


# GET BY ID
@app.get("/students/{student_id}", tags=["Students"])
def get_student(student_id: int):

    for student in students:
        if student["id"] == student_id:
            return {
                "status": "success",
                "message": "Lấy học viên thành công",
                "data": student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# CREATE
@app.post("/students", status_code=status.HTTP_201_CREATED, tags=["Students"])
def create_student(student: Student):

    for s in students:
        if s["code"] == student.code:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    new_id = max((student["id"] for student in students), default=0) + 1

    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "status": "success",
        "message": "Thêm học viên thành công",
        "data": new_student
    }


# UPDATE
@app.put("/students/{student_id}", tags=["Students"])
def update_student(student_id: int, student: Student):

    for s in students:
        if s["code"] == student.code and s["id"] != student_id:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    for s in students:
        if s["id"] == student_id:

            s.update({
                "code": student.code,
                "name": student.name,
                "email": student.email,
                "age": student.age
            })

            return {
                "status": "success",
                "message": "Cập nhật học viên thành công",
                "data": s
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# DELETE
@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):

    for student in students:
        if student["id"] == student_id:
            students.remove(student)

            return {
                "status": "success",
                "message": "Xóa học viên thành công"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )