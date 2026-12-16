import pandas as pd
from sklearn.neighbors import NearestNeighbors
from database import get_connection


def train_model():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    virtual_user_id,
                    product_id,
                    SUM(
                        CASE
                            WHEN interaction_type = 'view' THEN 1
                            WHEN interaction_type = 'favorite' THEN 3
                            WHEN interaction_type = 'cart' THEN 5
                            ELSE 0
                        END
                    ) AS score
                FROM training_interactions
                GROUP BY virtual_user_id, product_id
            """)

            rows = cursor.fetchall()

    df = pd.DataFrame(
        rows,
        columns=["user_id", "product_id", "score"]
    )

    matrix = df.pivot_table(
        index="user_id",
        columns="product_id",
        values="score",
        fill_value=0
    )

    model = NearestNeighbors(
        n_neighbors=5,
        metric="cosine",
        algorithm="brute"
    )

    model.fit(matrix)

    print("AI Model trained successfully!")
    print("Users:", matrix.shape[0])
    print("Products:", matrix.shape[1])
    print(matrix.head())

    return model, matrix


def recommend_products(user_id):

    model, matrix = train_model()

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT product_id,
                    SUM(
                        CASE
                            WHEN interaction_type = 'view' THEN 1
                            WHEN interaction_type = 'favorite' THEN 3
                            WHEN interaction_type = 'cart' THEN 5
                            ELSE 0
                        END
                    )
                FROM interactions
                WHERE user_id = %s
                GROUP BY product_id
            """, (user_id,))

            rows = cursor.fetchall()

    user_vector = pd.DataFrame(
        0.0,
        index=[0],
        columns=matrix.columns
    )

    for product_id, score in rows:
        if product_id in matrix.columns:
            user_vector.loc[0, product_id] = float(score)

    if user_vector.to_numpy().sum() == 0:
        return matrix.mean().nlargest(3)

    distances, indices = model.kneighbors(user_vector)

    neighbors = matrix.iloc[indices[0]]

    similarities = 1 - distances[0]

    scores = neighbors.mul(
        similarities, axis=0
    ).sum(axis=0)

    seen_products = [row[0] for row in rows]

    scores = scores.clip(lower=0)

    new_products = scores[
        ~scores.index.isin(seen_products)
    ].sort_values(ascending=False)

    previous_products = scores[
        scores.index.isin(seen_products)
    ].sort_values(ascending=False)

    recommendations = pd.concat([
        new_products,
        previous_products
    ]).head(3)

    return recommendations


def save_recommendations(user_id):

    results = recommend_products(user_id)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM recommendations
                WHERE user_id = %s
            """, (user_id,))

            for product_id, score in results.items():

                cursor.execute("""
                    INSERT INTO recommendations
                    (user_id, product_id, score)
                    VALUES (%s, %s, %s)
                """, (
                    user_id,
                    int(product_id),
                    float(score)
                ))

    print("Recommendations saved successfully!")
    return results


if __name__ == "__main__":

    results = save_recommendations(1)

    print("\nAI Recommendations:")
    print(results)