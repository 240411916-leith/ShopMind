from database import get_connection


def add_favorite(user_id, product_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO favorites (user_id, product_id)
                VALUES (%s, %s)
                ON CONFLICT (user_id, product_id)
                DO NOTHING
            """, (user_id, product_id))


def remove_favorite(user_id, product_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM favorites
                WHERE user_id = %s
                AND product_id = %s
            """, (user_id, product_id))


def get_favorites(user_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT product_id
                FROM favorites
                WHERE user_id = %s
            """, (user_id,))

            return [row[0] for row in cursor.fetchall()]