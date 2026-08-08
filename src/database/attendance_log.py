from src.database.db import (
    get_connection,
    release_connection
)


# ======================================================
# Mark Attendance
# ======================================================

def mark_attendance(employee_id, similarity):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                id,
                check_in,
                check_out
            FROM attendance_logs
            WHERE employee_id=%s
            AND attendance_date=CURRENT_DATE
            """,
            (employee_id,)
        )

        row = cursor.fetchone()

        # ---------------------------
        # First Attendance (Check In)
        # ---------------------------

        if row is None:

            cursor.execute(
                """
                INSERT INTO attendance_logs
                (
                    employee_id,
                    attendance_date,
                    check_in,
                    similarity,
                    status
                )
                VALUES
                (
                    %s,
                    CURRENT_DATE,
                    NOW(),
                    %s,
                    'Present'
                )
                """,
                (
                    employee_id,
                    similarity
                )
            )

            connection.commit()

            return "CHECK_IN"

        # ---------------------------
        # Check Out
        # ---------------------------

        elif row[2] is None:

            cursor.execute(
                """
                UPDATE attendance_logs
                SET
                    check_out=NOW(),
                    similarity=%s
                WHERE id=%s
                """,
                (
                    similarity,
                    row[0]
                )
            )

            connection.commit()

            return "CHECK_OUT"

        # ---------------------------
        # Already Completed
        # ---------------------------

        else:

            return "ALREADY_COMPLETED"

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        release_connection(connection)


# ======================================================
# Attendance History
# ======================================================

def get_attendance_history(employee_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                attendance_date,
                check_in,
                check_out,
                similarity,
                status
            FROM attendance_logs
            WHERE employee_id=%s
            ORDER BY attendance_date DESC
            """,
            (employee_id,)
        )

        rows = cursor.fetchall()

        history = []

        for row in rows:

            history.append({

                "attendance_date": row[0],
                "check_in": row[1],
                "check_out": row[2],
                "similarity": row[3],
                "status": row[4]

            })

        return history

    finally:

        cursor.close()
        release_connection(connection)


# ======================================================
# Today's Present Count
# ======================================================

def get_today_present():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM attendance_logs
            WHERE attendance_date=CURRENT_DATE
            """
        )

        return cursor.fetchone()[0]

    finally:

        cursor.close()
        release_connection(connection)


# ======================================================
# Today's Absent Count
# ======================================================

def get_today_absent():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                (
                    SELECT COUNT(*)
                    FROM employees
                )
                -
                (
                    SELECT COUNT(*)
                    FROM attendance_logs
                    WHERE attendance_date=CURRENT_DATE
                )
            """
        )

        return cursor.fetchone()[0]

    finally:

        cursor.close()
        release_connection(connection)