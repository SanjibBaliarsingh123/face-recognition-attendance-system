from src.database.db import (
    get_connection,
    release_connection
)


def save_unknown(employee_id, image_path, similarity):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO unknown_visitors
            (
                employee_id,
                image_path,
                similarity
            )
            VALUES
            (
                %s,
                %s,
                %s
            )
            """,
            (
                employee_id,
                image_path,
                similarity
            )
        )

        connection.commit()

    finally:

        cursor.close()
        release_connection(connection)