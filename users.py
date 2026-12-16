from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


def register_user(full_name, email, password):

    email = email.strip().lower()

    if not full_name.strip() or not email or len(password) < 8:
        return False

    password_hash = generate_password_hash(password)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO users (full_name, email, password_hash)
                VALUES (%s, %s, %s)
                ON CONFLICT (email) DO NOTHING
                RETURNING id
            """, (full_name.strip(), email, password_hash))

            return cursor.fetchone() is not None

def login_user(email, password):

    email = email.strip().lower()

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT id, full_name, email, password_hash
                FROM users
                WHERE email = %s
            """, (email,))

            user = cursor.fetchone()

            if user and check_password_hash(user[3], password):
                return {
                    "id": user[0],
                    "full_name": user[1],
                    "email": user[2]
                }

            return None         