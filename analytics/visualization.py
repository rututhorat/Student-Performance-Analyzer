
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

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
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")


# 1. FETCH DATA FROM MYSQL
def fetch_student_data():

    connection = create_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            student_id,
            name,
            class_name,
            english,
            mathematics,
            science,
            computer,
            social_studies,
            percentage,
            grade,
            status
        FROM students
        """

        cursor.execute(query)
        records = cursor.fetchall()

        return pd.DataFrame(records)

    except Exception as error:
        print("Database error:", error)
        return None

    finally:
        cursor.close()
        connection.close()


# 2. SUBJECT-WISE AVERAGE CHART
def subject_average_chart(df):

    subject_averages = df[SUBJECTS].mean()

    plt.figure(figsize=(10, 6))

    sns.barplot(
        x=subject_averages.index,
        y=subject_averages.values
    )

    plt.title("Subject-wise Average Marks")
    plt.xlabel("Subjects")
    plt.ylabel("Average Marks")

    plt.xticks(rotation=20)
    plt.ylim(0, 100)

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "subject_average.png")
    plt.show()
    plt.close()


# 3. STUDENT PERFORMANCE CHART
def student_performance_chart(df):

    plt.figure(figsize=(10, 6))

    sns.barplot(
        data=df,
        x="name",
        y="percentage"
    )

    plt.title("Student Performance Comparison")
    plt.xlabel("Student Name")
    plt.ylabel("Percentage")

    plt.xticks(rotation=20)
    plt.ylim(0, 100)

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "student_performance.png")
    plt.show()
    plt.close()


# 4. GRADE DISTRIBUTION CHART
def grade_distribution_chart(df):

    grade_counts = df["grade"].value_counts()

    plt.figure(figsize=(7, 7))

    plt.pie(
        grade_counts.values,
        labels=grade_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Student Grade Distribution")

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "grade_distribution.png")
    plt.show()
    plt.close()


# 5. PASS AND FAIL CHART
def pass_fail_chart(df):

    statuses = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    pass_count = (statuses == "PASS").sum()
    fail_count = (statuses == "FAIL").sum()

    unknown_count = len(df) - pass_count - fail_count

    labels = ["Passed", "Failed"]
    values = [pass_count, fail_count]

    if unknown_count > 0:
        labels.append("Unclassified")
        values.append(unknown_count)

    plt.figure(figsize=(7, 7))

    plt.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Student Pass/Fail Analysis")

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "pass_fail.png")
    plt.show()
    plt.close()


# 6. MAIN FUNCTION
def main():

    print("Fetching student records...")

    df = fetch_student_data()

    if df is None or df.empty:
        print("No student records available.")
        return

    df[SUBJECTS] = df[SUBJECTS].apply(
        pd.to_numeric,
        errors="coerce"
    )

    df["percentage"] = pd.to_numeric(
        df["percentage"],
        errors="coerce"
    )

    df["grade"] = df["grade"].astype(str)

    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    df = df.dropna(subset=SUBJECTS + ["percentage"])

    if df.empty:
        print("No valid student data available.")
        return

    print("Student records loaded:", len(df))

    print("\nGenerating visualizations...")

    subject_average_chart(df)
    student_performance_chart(df)
    grade_distribution_chart(df)
    pass_fail_chart(df)

    print("\nAll charts generated successfully!")
    print("Charts saved in:", REPORT_DIR)


if __name__ == "__main__":
    main()
