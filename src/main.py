from src.register.register import register_employee
from src.attendance.attendance import verify_employee


employee = register_employee(
    employee_id="EMP001",
    name="Sanjib",
    email="sanjib@gmail.com"
)

print("Registration Done")

result = verify_employee(
    employee["embedding"]
)

print(result)