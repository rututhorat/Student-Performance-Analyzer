
import pandas as pd
import numpy as np

from config.database import create_connection


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]


# 1. FETCH STUDENT DATA FROM MYSQL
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
            total,
            percentage,
            grade,
            status
        FROM students
        """

        cursor.execute(query)

        records = cursor.fetchall()

        df = pd.DataFrame(records)

        return df

    except Exception as error:
        print("Error fetching student data:", error)
        return None

    finally:
        cursor.close()
        connection.close()


# 2. ANALYZE STUDENT PERFORMANCE
def analyze_performance(df):

    if df is None or df.empty:
        print("\nNo student records available.")
        return

    # Convert subject marks into numeric values
    df[SUBJECTS] = df[SUBJECTS].apply(
        pd.to_numeric,
        errors="coerce"
    )

    df["percentage"] = pd.to_numeric(
        df["percentage"],
        errors="coerce"
    )

    # Standardize status values
    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    print("\n========== STUDENT PERFORMANCE ANALYSIS ==========")

    # 1. Total students
    total_students = len(df)

    print("\n1. Total Students:", total_students)

    # 2. Average percentage
    average_percentage = np.mean(df["percentage"])

    print(
        "2. Average Percentage:",
        round(average_percentage, 2), "%"
    )

    # 3. Highest performing student
    highest = df.loc[df["percentage"].idxmax()]

    print("\n3. Highest Performing Student")
    print("Name:", highest["name"])
    print("Percentage:", highest["percentage"], "%")
    print("Grade:", highest["grade"])

    # 4. Lowest performing student
    lowest = df.loc[df["percentage"].idxmin()]

    print("\n4. Lowest Performing Student")
    print("Name:", lowest["name"])
    print("Percentage:", lowest["percentage"], "%")
    print("Grade:", lowest["grade"])

    # 5. Subject-wise average marks
    subject_averages = df[SUBJECTS].mean()

    print("\n5. Subject-wise Average Marks")
    print(subject_averages.round(2))

    # 6. Identify weak subjects
    weak_subjects = subject_averages[
        subject_averages < 50
    ]

    print("\n6. Subjects with Average Below 50")

    if weak_subjects.empty:
        print("No weak subjects identified.")
    else:
        print(weak_subjects.round(2))

    # 7. Pass and fail analysis
    pass_count = (df["status"] == "PASS").sum()
    fail_count = (df["status"] == "FAIL").sum()

    unknown_count = total_students - pass_count - fail_count

    print("\n7. Pass and Fail Analysis")
    print("Passed Students:", pass_count)
    print("Failed Students:", fail_count)
    print("Unclassified Records:", unknown_count)

    pass_percentage = (
        pass_count / total_students
    ) * 100

    print(
        "Pass Percentage:",
        round(pass_percentage, 2), "%"
    )

    # 8. Grade distribution
    print("\n8. Grade Distribution")

    grade_distribution = df["grade"].value_counts().sort_index()

    print(grade_distribution)


# 3. MAIN FUNCTION
def main():

    print("Connecting to Student Performance Database...")

    df = fetch_student_data()

    if df is not None:
        analyze_performance(df)


# 4. PROGRAM EXECUTION
if __name__ == "__main__":
    main()
