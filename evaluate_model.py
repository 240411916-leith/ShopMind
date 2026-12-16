import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.model_selection import train_test_split
from database import get_connection


def evaluate_model():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    virtual_user_id,
                    product_id,
                    interaction_type,
                    created_at
                FROM training_interactions
                ORDER BY created_at, id
            """)

            rows = cursor.fetchall()

    df = pd.DataFrame(
        rows,
        columns=[
            "user_id",
            "product_id",
            "interaction_type",
            "created_at"
        ]
    )

    weights = {
        "view": 1,
        "favorite": 3,
        "cart": 5
    }

    df["score"] = df["interaction_type"].map(weights)

    users = sorted(df["user_id"].unique())

    train_users, test_users = train_test_split(
        users,
        test_size=0.2,
        random_state=42
    )

    train_data = df[df["user_id"].isin(train_users)]

    matrix = train_data.pivot_table(
        index="user_id",
        columns="product_id",
        values="score",
        aggfunc="sum",
        fill_value=0
    ).astype(float)

    model = NearestNeighbors(
        n_neighbors=5,
        metric="cosine",
        algorithm="brute"
    )

    model.fit(matrix)

    hits = 0
    popularity_hits = 0
    total = 0

    for user_id in test_users:

        user_data = df[df["user_id"] == user_id]

        if user_data["product_id"].nunique() < 2:
            continue

        target = user_data.iloc[-1]["product_id"]

        cutoff = user_data.loc[
            user_data["product_id"] == target,
            "created_at"
        ].min()

        history = user_data[
            user_data["created_at"] < cutoff
        ]

        if history.empty:
            continue

        user_scores = history.groupby(
            "product_id"
        )["score"].sum()

        user_vector = pd.DataFrame(
            0.0,
            index=[0],
            columns=matrix.columns
        )

        for product_id, score in user_scores.items():
            if product_id in matrix.columns:
                user_vector.loc[0, product_id] = float(score)

        distances, indices = model.kneighbors(user_vector)

        neighbors = matrix.iloc[indices[0]]

        similarities = 1 - distances[0]

        scores = neighbors.mul(
            similarities,
            axis=0
        ).sum(axis=0)

        scores = scores.drop(
            user_scores.index,
            errors="ignore"
        )

        recommended = scores.nlargest(3).index

        popular = matrix.mean().drop(
            user_scores.index,
            errors="ignore"
        ).nlargest(3).index

        if target in recommended:
            hits += 1

        if target in popular:
            popularity_hits += 1

        total += 1

    if total == 0:
        print("No valid test users.")
        return

    precision = hits / (total * 3)
    recall = hits / total

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0
    )

    print("\n===== SHOPMIND AI EVALUATION =====")
    print("Training Users:", len(train_users))
    print("Testing Users:", len(test_users))
    print("Evaluated Users:", total)
    print("Successful Predictions:", hits)
    print("----------------------------------")
    print(f"Precision@3: {precision:.2%}")
    print(f"Recall@3: {recall:.2%}")
    print(f"F1-Score@3: {f1:.2%}")
    print(f"Hit Rate@3: {recall:.2%}")
    print(f"Popularity Hit Rate@3: {popularity_hits / total:.2%}")
    print("==================================")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO model_evaluations (
                    model_name,
                    training_users,
                    testing_users,
                    evaluated_users,
                    successful_predictions,
                    precision_at_3,
                    recall_at_3,
                    f1_score,
                    hit_rate,
                    popularity_hit_rate
                )
                VALUES (%s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s)
            """, (
                "KNN Collaborative Filtering",
                len(train_users),
                len(test_users),
                total,
                hits,
                float(precision),
                float(recall),
                float(f1),
                float(recall),
                float(popularity_hits / total)
            ))

    print("Evaluation saved successfully!")
if __name__ == "__main__":
    evaluate_model()