
import pandas as pd

from config.database import create_connection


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

        return pd.DataFrame(records)

    except Exception as error:
        print("Database error:", error)
        return pd.DataFrame()

    finally:
        cursor.close()
        connection.close()


def search_student(df):

    search_value = input(
        "Enter student name or ID: "
    ).strip()

    if search_value.isdigit():

        result = df[
            df["student_id"] == int(search_value)
        ]

    else:

        result = df[
            df["name"].str.contains(
                search_value,
                case=False,
                na=False
            )
        ]

    display_results(result)


def filter_by_grade(df):

    grade = input(
        "Enter grade (A+, A, B, C, D, E, F): "
    ).strip().upper()

    result = df[
        df["grade"].astype(str).str.upper() == grade
    ]

    display_results(result)


def filter_by_status(df):

    status = input(
        "Enter status (PASS/FAIL): "
    ).strip().upper()

    if status not in ["PASS", "FAIL"]:
        print("Invalid status. Enter PASS or FAIL.")
        return

    result = df[
        df["status"].astype(str).str.strip().str.upper()
        == status
    ]

    display_results(result)


def filter_by_percentage(df):

    try:
        minimum = float(
            input("Enter minimum percentage: ")
        )

        result = df[
            pd.to_numeric(
                df["percentage"],
                errors="coerce"
            ) >= minimum
        ]

        display_results(result)

    except ValueError:
        print("Please enter a valid number.")


def sort_students(df):

    result = df.sort_values(
        by="percentage",
        ascending=False
    )

    print("\nStudents sorted by highest percentage:")
    display_results(result)


def display_results(result):

    if result.empty:
        print("\nNo matching student records found.")
        return

    columns = [
        "student_id",
        "name",
        "class_name",
        "percentage",
        "grade",
        "status"
    ]

    print("\n========== STUDENT RECORDS ==========")
    print(result[columns].to_string(index=False))


def main():

    print("\nLoading student records...")

    df = fetch_student_data()

    if df.empty:
        print("No student records available.")
        return

    df["percentage"] = pd.to_numeric(
        df["percentage"],
        errors="coerce"
    )

    print("\nTotal students:", len(df))

    while True:

        print("\n========== STUDENT SEARCH AND FILTER ==========")
        print("1. Search student by name or ID")
        print("2. Filter students by grade")
        print("3. Filter students by PASS/FAIL")
        print("4. Filter students by minimum percentage")
        print("5. Sort students by percentage")
        print("6. Display all students")
        print("7. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            search_student(df)

        elif choice == "2":
            filter_by_grade(df)

        elif choice == "3":
            filter_by_status(df)

        elif choice == "4":
            filter_by_percentage(df)

        elif choice == "5":
            sort_students(df)

        elif choice == "6":
            display_results(df)

        elif choice == "7":
            print("Exiting student search and filter.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
