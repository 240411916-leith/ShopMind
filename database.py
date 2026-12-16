import psycopg
from getpass import getpass

password = getpass("PostgreSQL password: ")

def get_connection():
    return psycopg.connect(
        host="localhost",
        dbname="shopmind",
        user="postgres",
        password=password,
        port=5433
    )

if __name__ == "__main__":
    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT products.name,
                       products.price,
                       categories.name
                FROM products
                JOIN categories
                ON products.category_id = categories.id
                ORDER BY products.id;
            """)

            products = cursor.fetchall()

            for product in products:
                print(product)