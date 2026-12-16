import random
from datetime import datetime, timedelta, timezone
from database import get_connection

random.seed(42)

profiles = [
    [1, 2, 4, 5],
    [2, 3, 6, 8],
    [3, 5, 7, 8],
    [1, 4, 5, 7]
]

with get_connection() as connection:
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT id FROM products ORDER BY id
        """)

        products = [row[0] for row in cursor.fetchall()]

        cursor.execute("""
            SELECT COUNT(*) FROM training_interactions
        """)

        if cursor.fetchone()[0] > 0:
            print("Training data already exists.")
            raise SystemExit

        records = []
        now = datetime.now(timezone.utc)

        for user_id in range(1, 501):

            profile = random.choice(profiles)

            selected = random.sample(profile, 3)

            others = [
                p for p in products if p not in selected
            ]

            selected.append(random.choice(others))
            random.shuffle(selected)

            for index, product_id in enumerate(selected):

                date = now - timedelta(days=30-index*6)

                records.append((
                    user_id,
                    product_id,
                    "view",
                    date
                ))

                if random.random() < 0.6:
                    records.append((
                        user_id,
                        product_id,
                        "favorite",
                        date + timedelta(hours=1)
                    ))

                if random.random() < 0.4:
                    records.append((
                        user_id,
                        product_id,
                        "cart",
                        date + timedelta(hours=2)
                    ))

        cursor.executemany("""
            INSERT INTO training_interactions
            (virtual_user_id, product_id,
             interaction_type, created_at)
            VALUES (%s, %s, %s, %s)
        """, records)

print("Training data generated successfully!")
print("Users: 500")
print("Interactions:", len(records))