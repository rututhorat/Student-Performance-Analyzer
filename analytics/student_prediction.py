
import pandas as pd
import joblib

from pathlib import Path
from config.database import create_connection


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

MODEL_FILE = MODEL_DIR / "student_performance_model.pkl"


def fetch_student_data():

    connection = create_connection()

    if connection is None:
        return pd.DataFrame()

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            student_id,
            name,
            english,
            mathematics,
            science,
            computer,
            social_studies,
            percentage
        FROM students
        """

        cursor.execute(query)

        return pd.DataFrame(cursor.fetchall())

    except Exception as error:
        print("Database error:", error)
        return pd.DataFrame()

    finally:
        cursor.close()
        connection.close()


def prepare_data(df):

    for column in SUBJECTS + ["percentage"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df.dropna(
        subset=SUBJECTS + ["percentage"]
    ).copy()


def train_and_save_model(df):

    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_absolute_error, r2_score

    X = df[SUBJECTS]
    y = df["percentage"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = LinearRegression()

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    joblib.dump(model, MODEL_FILE)

    print("\n========== MODEL TRAINING ==========")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Mean Absolute Error:", round(mae, 2))
    print("R2 Score:", round(r2, 4))

    print("\nModel saved successfully!")
    print("Model location:", MODEL_FILE)

    return model


def predict_student(model):

    print("\n========== STUDENT PREDICTION ==========")

    marks = []

    for subject in SUBJECTS:

        while True:
            try:
                mark = float(
                    input(f"Enter {subject} marks (0-100): ")
                )

                if 0 <= mark <= 100:
                    marks.append(mark)
                    break

                print("Marks must be between 0 and 100.")

            except ValueError:
                print("Please enter a valid number.")

    input_data = pd.DataFrame(
        [marks],
        columns=SUBJECTS
    )

    prediction = model.predict(input_data)[0]

    prediction = max(0, min(100, prediction))

    print("\nPredicted Percentage:", round(prediction, 2), "%")


def main():

    print("\nSTUDENT PERFORMANCE ANALYZER")
    print("================================")

    df = fetch_student_data()

    if df.empty:
        print("No student records available.")
        return

    df = prepare_data(df)

    print("Valid student records:", len(df))

    if len(df) < 10:
        print("At least 10 records are required.")
        return

    model = train_and_save_model(df)

    predict_student(model)


if __name__ == "__main__":
    main()
