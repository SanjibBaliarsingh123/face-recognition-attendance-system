from openpyxl import Workbook
from openpyxl.styles import Font

from src.database.db import (
    get_connection,
    release_connection
)


def export_attendance_excel():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                employee_id,
                attendance_date,
                check_in,
                check_out,
                similarity,
                status
            FROM attendance_logs
            ORDER BY attendance_date DESC
            """
        )

        rows = cursor.fetchall()

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Attendance Report"

        headers = [
            "Employee ID",
            "Date",
            "Check In",
            "Check Out",
            "Similarity",
            "Status"
        ]

        for col, header in enumerate(headers, start=1):
            cell = sheet.cell(row=1, column=col)
            cell.value = header
            cell.font = Font(bold=True)

        row_number = 2

        for row in rows:

            sheet.cell(row=row_number, column=1).value = row[0]
            sheet.cell(row=row_number, column=2).value = row[1]
            sheet.cell(row=row_number, column=3).value = row[2]
            sheet.cell(row=row_number, column=4).value = row[3]
            sheet.cell(row=row_number, column=5).value = row[4]
            sheet.cell(row=row_number, column=6).value = row[5]

            row_number += 1

        file_path = "Attendance_Report.xlsx"

        workbook.save(file_path)

        return file_path

    finally:

        cursor.close()
        release_connection(connection)