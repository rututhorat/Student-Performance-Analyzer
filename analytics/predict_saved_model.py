
import joblib
import pandas as pd

from pathlib import Path


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = (
    BASE_DIR
    / "models"
    / "student_performance_model.pkl"
)


def load_model():

    if not MODEL_FILE.exists():
        print("Saved model not found!")
        print("Please complete Step 15 first.")
        return None

    try:
        model = joblib.load(MODEL_FILE)

        print("Saved Machine Learning model loaded successfully!")

        return model

    except Exception as error:
        print("Error loading model:", error)
        return None


def get_student_marks():

    marks = []

    print("\nEnter student subject marks:")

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


    return marks


def predict_performance(model):

    marks = get_student_marks()

    input_data = pd.DataFrame(
        [marks],
        columns=SUBJECTS
    )

    prediction = model.predict(input_data)[0]

    prediction = max(0, min(100, prediction))

    actual_percentage = sum(marks) / len(marks)

    print("\n========== PREDICTION RESULT ==========")

    print(
        "Predicted Percentage:",
        round(prediction, 2), "%"
    )

    print(
        "Calculated Percentage:",
        round(actual_percentage, 2), "%"
    )

    print("\nPrediction completed successfully!")

    print(
        "\nNote: This is an educational model. "
        "It estimates the percentage from subject marks "
        "and does not forecast future academic performance."
    )


def main():

    print("\nSTUDENT PERFORMANCE PREDICTION")
    print("================================")

    model = load_model()

    if model is None:
        return

    predict_performance(model)


if __name__ == "__main__":
    main()
