from fastapi import FastAPI, Depends
from pydantic import BaseModel

from src.register.register import register_employee
from src.attendance.attendance import verify_employee
from src.security.auth import verify_api_key
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from src.reports.export_excel import export_attendance_excel
from src.attendance.auto_attendance import auto_verify_employee

from src.database.employee import (
    get_all_employees,
    get_total_employees,
    update_employee,
    delete_employee
)

from src.database.attendance_log import (
    get_attendance_history,
    get_today_present,
    get_today_absent
)

app = FastAPI(
    title="Face Recognition AI API",
    version="1.0.0",
    description="AI Service for Face Registration and Verification"
)


# =====================================================
# Request Models
# =====================================================

class RegisterRequest(BaseModel):
    employee_id: str
    name: str
    email: str


class VerifyRequest(BaseModel):
    employee_id: str


class UpdateEmployeeRequest(BaseModel):
    name: str
    email: str

# =====================================================
# Home
# =====================================================

@app.get("/")
def home():

    return {
        "message": "Face Recognition AI API Running"
    }


# =====================================================
# Health
# =====================================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# =====================================================
# Register Employee
# =====================================================

@app.post("/register")
def register(
    request: RegisterRequest,
    _: None = Depends(verify_api_key)
):

    return register_employee(
        employee_id=request.employee_id,
        name=request.name,
        email=request.email
    )


# =====================================================
# Verify Employee
# =====================================================

@app.post("/verify")
def verify(
    request: VerifyRequest,
    _: None = Depends(verify_api_key)
):

    return verify_employee(
        request.employee_id
    )


# =====================================================
# Employee List
# =====================================================

@app.get("/employees")
def employees(
    _: None = Depends(verify_api_key)
):

    return get_all_employees()


# =====================================================
# Attendance History
# =====================================================

@app.get("/attendance/{employee_id}")
def attendance_history(
    employee_id: str,
    _: None = Depends(verify_api_key)
):

    return get_attendance_history(employee_id)


# =====================================================
# Dashboard
# =====================================================

@app.get("/dashboard")
def dashboard(
    _: None = Depends(verify_api_key)
):

    return {
        "total_employees": get_total_employees(),
        "today_present": get_today_present(),
        "today_absent": get_today_absent()
    }
@app.put("/employee/{employee_id}")
def update(
    employee_id: str,
    request: UpdateEmployeeRequest,
    _: None = Depends(verify_api_key)
):

    success = update_employee(
        employee_id,
        request.name,
        request.email
    )

    if not success:
        return {
            "success": False,
            "message": "Employee Not Found"
        }

    return {
        "success": True,
        "message": "Employee Updated Successfully"
    }

@app.delete("/employee/{employee_id}")
def delete(
    employee_id: str,
    _: None = Depends(verify_api_key)
):

    success = delete_employee(employee_id)

    if not success:
        return {
            "success": False,
            "message": "Employee Not Found"
        }

    return {
        "success": True,
        "message": "Employee Deleted Successfully"
    }
@app.get("/attendance/export")

def export(
    _: None = Depends(verify_api_key)
):

    file_path = export_attendance_excel()

    return FileResponse(
        path=file_path,
        filename="Attendance_Report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
@app.post("/auto-attendance")
def auto_attendance(
    _: None = Depends(verify_api_key)
):
    return auto_verify_employee()