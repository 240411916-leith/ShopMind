from database import get_connection


def add_to_cart(user_id, product_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO cart (user_id, product_id, quantity)
                VALUES (%s, %s, 1)
                ON CONFLICT (user_id, product_id)
                DO UPDATE SET quantity = cart.quantity + 1
            """, (user_id, product_id))


def get_cart(user_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT product_id, quantity
                FROM cart
                WHERE user_id = %s
                ORDER BY product_id
            """, (user_id,))

            return cursor.fetchall()


def remove_from_cart(user_id, product_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM cart
                WHERE user_id = %s
                AND product_id = %s
                AND quantity = 1
            """, (user_id, product_id))

            if cursor.rowcount == 0:
                cursor.execute("""
                    UPDATE cart
                    SET quantity = quantity - 1
                    WHERE user_id = %s
                    AND product_id = %s
                    AND quantity > 1
                """, (user_id, product_id))