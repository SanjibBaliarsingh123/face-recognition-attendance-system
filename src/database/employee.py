from psycopg2.extras import Json
import os

from src.database.db import (
    get_connection,
    release_connection
)


# ===========================
# Save Employee
# ===========================

def save_employee(employee_data):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO employees
            (
                employee_id,
                name,
                email,
                image_path,
                embedding
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                employee_data["employee_id"],
                employee_data["name"],
                employee_data["email"],
                employee_data["image_path"],
                Json(employee_data["embedding"])
            )
        )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Get One Employee
# ===========================

def get_employee(employee_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                employee_id,
                name,
                email,
                image_path,
                embedding
            FROM employees
            WHERE employee_id=%s
            """,
            (employee_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return {
            "employee_id": row[0],
            "name": row[1],
            "email": row[2],
            "image_path": row[3],
            "embedding": row[4]
        }

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Get All Employees
# ===========================

def get_all_employees():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                employee_id,
                name,
                email,
                image_path
            FROM employees
            ORDER BY employee_id
            """
        )

        rows = cursor.fetchall()

        employees = []

        for row in rows:

            employees.append({

                "employee_id": row[0],
                "name": row[1],
                "email": row[2],
                "image_path": row[3]

            })

        return employees

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Check Employee Exists
# ===========================

def employee_exists(employee_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT EXISTS
            (
                SELECT 1
                FROM employees
                WHERE employee_id=%s
            )
            """,
            (employee_id,)
        )

        return cursor.fetchone()[0]

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Check Email Exists
# ===========================

def email_exists(email):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT EXISTS
            (
                SELECT 1
                FROM employees
                WHERE email=%s
            )
            """,
            (email,)
        )

        return cursor.fetchone()[0]

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Update Employee
# ===========================

def update_employee(employee_id, employee_data):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            UPDATE employees
            SET
                name=%s,
                email=%s,
                image_path=%s,
                embedding=%s
            WHERE employee_id=%s
            """,
            (
                employee_data["name"],
                employee_data["email"],
                employee_data["image_path"],
                Json(employee_data["embedding"]),
                employee_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Delete Employee
# ===========================

def delete_employee(employee_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        employee = get_employee(employee_id)

        if employee is None:
            return False

        image_path = employee["image_path"]

        cursor.execute(
            """
            DELETE FROM employees
            WHERE employee_id=%s
            """,
            (employee_id,)
        )

        connection.commit()

        if image_path and os.path.exists(image_path):
            os.remove(image_path)

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        release_connection(connection)


# ===========================
# Total Employees
# ===========================

def get_total_employees():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM employees
            """
        )

        return cursor.fetchone()[0]
    

    finally:

        cursor.close()
        release_connection(connection)



def update_employee(employee_id, name, email):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            UPDATE employees
            SET
                name=%s,
                email=%s
            WHERE employee_id=%s
            """,
            (
                name,
                email,
                employee_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        release_connection(connection)   

from psycopg2.extras import RealDictCursor

def get_all_embeddings():

    connection = get_connection()
    cursor = connection.cursor(cursor_factory=RealDictCursor)

    try:

        cursor.execute(
            """
            SELECT
                employee_id,
                name,
                email,
                embedding
            FROM employees
            """
        )

        return cursor.fetchall()

    finally:

        cursor.close()
        release_connection(connection)             