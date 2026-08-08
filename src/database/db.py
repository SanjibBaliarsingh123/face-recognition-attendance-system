from psycopg2.pool import SimpleConnectionPool

DATABASE_CONFIG = {
    "host": "localhost",
    "database": "face_recognition_db",
    "user": "postgres",
    "password": "Sanjib@123",
    "port": 5432,
}

connection_pool = SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    **DATABASE_CONFIG
)


def get_connection():
    return connection_pool.getconn()


def release_connection(connection):
    connection_pool.putconn(connection)