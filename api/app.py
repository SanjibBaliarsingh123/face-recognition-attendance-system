from fastapi import (
    FastAPI,
    Depends,
    UploadFile,
    File,
    Form,
)

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel

from src.register.register import register_employee
from src.attendance.attendance import verify_employee
from src.security.auth import verify_api_key

from src.database.employee import (
    get_all_employees,
    get_total_employees,
    update_employee,
    delete_employee,
)

from src.database.attendance_log import (
    get_attendance_history,
    get_today_present,
    get_today_absent,
)

from src.reports.export_excel import export_attendance_excel


# =====================================================
# FastAPI Application
# =====================================================

app = FastAPI(
    title="Face Recognition AI API",
    version="1.0.0",
    description="AI Service for Face Registration and Verification",
)


# =====================================================
# Frontend
# =====================================================

app.mount(
    "/frontend",
    StaticFiles(
        directory="frontend",
        html=True
    ),
    name="frontend"
)


# =====================================================
# Request Models
# =====================================================

class RegisterRequest(BaseModel):

    employee_id: str
    name: str
    email: str


class UpdateEmployeeRequest(BaseModel):

    name: str
    email: str


# =====================================================
# Home
# =====================================================

@app.get("/")
def home():

    return {
        "message": "Face Recognition AI API Running",
        "version": "1.0.0",
    }


# =====================================================
# Health Check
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
    _: None = Depends(verify_api_key),
):

    return register_employee(
        employee_id=request.employee_id,
        name=request.name,
        email=request.email,
    )


# =====================================================
# Verify Employee
# =====================================================

@app.post("/verify")
async def verify(
    employee_id: str = Form(...),
    image: UploadFile = File(...),
    _: None = Depends(verify_api_key),
):

    # -------------------------------------------------
    # Read live camera image
    # -------------------------------------------------

    image_bytes = await image.read()

    if not image_bytes:

        return {
            "success": False,
            "code": "EMPTY_IMAGE",
            "message": "No image was uploaded",
        }

    # -------------------------------------------------
    # Face Recognition
    # -------------------------------------------------

    return verify_employee(
        employee_id=employee_id,
        image_bytes=image_bytes,
    )


# =====================================================
# Employee List
# =====================================================

@app.get("/employees")
def employees(
    _: None = Depends(verify_api_key),
):

    return get_all_employees()

# =====================================================
# Export Attendance
# =====================================================

@app.get("/attendance/export")
def export(
    _: None = Depends(verify_api_key),
):

    file_path = export_attendance_excel()

    return FileResponse(
        path=file_path,
        filename="Attendance_Report.xlsx",
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
    )


# =====================================================
# Attendance History
# =====================================================

@app.get("/attendance/{employee_id}")
def attendance_history(
    employee_id: str,
    _: None = Depends(verify_api_key),
):

    return get_attendance_history(employee_id)


# =====================================================
# Dashboard
# =====================================================

@app.get("/dashboard")
def dashboard(
    _: None = Depends(verify_api_key),
):

    return {
        "total_employees": get_total_employees(),
        "today_present": get_today_present(),
        "today_absent": get_today_absent(),
    }


# =====================================================
# Update Employee
# =====================================================

@app.put("/employee/{employee_id}")
def update(
    employee_id: str,
    request: UpdateEmployeeRequest,
    _: None = Depends(verify_api_key),
):

    success = update_employee(
        employee_id,
        request.name,
        request.email,
    )

    if not success:

        return {
            "success": False,
            "message": "Employee Not Found",
        }

    return {
        "success": True,
        "message": "Employee Updated Successfully",
    }


# =====================================================
# Delete Employee
# =====================================================

@app.delete("/employee/{employee_id}")
def delete(
    employee_id: str,
    _: None = Depends(verify_api_key),
):

    success = delete_employee(employee_id)

    if not success:

        return {
            "success": False,
            "message": "Employee Not Found",
        }

    return {
        "success": True,
        "message": "Employee Deleted Successfully",
    }


