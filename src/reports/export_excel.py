import os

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
            ORDER BY attendance_date DESC, check_in DESC
            """
        )

        rows = cursor.fetchall()
        print("EXPORT ROW COUNT:", len(rows))
        print("EXPORT ROWS:", rows)

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Attendance Report"

        # ==================================================
        # Headers
        # ==================================================

        headers = [
            "Employee ID",
            "Date",
            "Check In",
            "Check Out",
            "Similarity",
            "Status"
        ]

        for column, header in enumerate(headers, start=1):

            cell = sheet.cell(
                row=1,
                column=column
            )

            cell.value = header
            cell.font = Font(bold=True)

        # ==================================================
        # Attendance Data
        # ==================================================

        for row_number, row in enumerate(rows, start=2):

            sheet.cell(
                row=row_number,
                column=1
            ).value = row[0]

            sheet.cell(
                row=row_number,
                column=2
            ).value = row[1]

            sheet.cell(
                row=row_number,
                column=3
            ).value = row[2]

            sheet.cell(
                row=row_number,
                column=4
            ).value = row[3]

            sheet.cell(
                row=row_number,
                column=5
            ).value = row[4]

            sheet.cell(
                row=row_number,
                column=6
            ).value = row[5]

        # ==================================================
        # Column Width
        # ==================================================

        sheet.column_dimensions["A"].width = 18
        sheet.column_dimensions["B"].width = 18
        sheet.column_dimensions["C"].width = 25
        sheet.column_dimensions["D"].width = 25
        sheet.column_dimensions["E"].width = 15
        sheet.column_dimensions["F"].width = 15

        # ==================================================
        # Save Excel
        # ==================================================

        file_path = os.path.abspath(
            "Attendance_Report.xlsx"
        )

        workbook.save(file_path)

        return file_path

    finally:

        cursor.close()
        release_connection(connection)