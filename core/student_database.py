
from config.database import create_connection


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]


def calculate_performance(marks):
    total = sum(marks)
    percentage = total / 5

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    elif percentage >= 35:
        grade = "E"
    else:
        grade = "F"

    status = "PASS" if all(mark >= 35 for mark in marks) else "FAIL"

    return total, percentage, grade, status


def get_marks():
    marks = []

    for subject in SUBJECTS:
        while True:
            try:
                mark = float(input(f"Enter {subject} marks: "))

                if 0 <= mark <= 100:
                    marks.append(mark)
                    break
                else:
                    print("Marks must be between 0 and 100.")

            except ValueError:
                print("Please enter a valid number.")

    return marks


# 1. ADD STUDENT
def add_student():
    print("\n--- Add Student ---")

    name = input("Enter student name: ").strip()
    class_name = input("Enter class/course: ").strip()

    if not name or not class_name:
        print("Name and class cannot be empty.")
        return

    marks = get_marks()
    total, percentage, grade, status = calculate_performance(marks)

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO students
        (name, class_name, english, mathematics, science,
         computer, social_studies, total, percentage, grade, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            name, class_name,
            *marks,
            total, percentage, grade, status
        )

        cursor.execute(query, values)
        connection.commit()

        print("\nStudent added successfully!")
        print("Generated Student ID:", cursor.lastrowid)
        print("Total:", total)
        print("Percentage:", percentage, "%")
        print("Grade:", grade)
        print("Result:", status)

    except Exception as error:
        connection.rollback()
        print("Error adding student:", error)

    finally:
        cursor.close()
        connection.close()


# 2. DISPLAY ALL STUDENTS
def display_students():
    print("\n--- All Student Records ---")

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM students ORDER BY student_id")
        students = cursor.fetchall()

        if not students:
            print("No student records found.")
            return

        for student in students:
            print("\n-----------------------------")
            print("Student ID:", student["student_id"])
            print("Name:", student["name"])
            print("Class:", student["class_name"])
            print("Total:", student["total"])
            print("Percentage:", student["percentage"], "%")
            print("Grade:", student["grade"])
            print("Status:", student["status"])

    except Exception as error:
        print("Error displaying students:", error)

    finally:
        cursor.close()
        connection.close()


# 3. SEARCH STUDENT
def search_student():
    print("\n--- Search Student ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM students WHERE student_id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if student:
            print("\nStudent Found!")
            for key, value in student.items():
                print(f"{key}: {value}")
        else:
            print("Student not found.")

    except Exception as error:
        print("Error searching student:", error)

    finally:
        cursor.close()
        connection.close()


# 4. UPDATE STUDENT MARKS
def update_student():
    print("\n--- Update Student Marks ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = %s",
            (student_id,)
        )

        if cursor.fetchone() is None:
            print("Student not found.")
            return

        print("Enter the updated marks:")
        marks = get_marks()

        total, percentage, grade, status = calculate_performance(marks)

        query = """
        UPDATE students
        SET english = %s,
            mathematics = %s,
            science = %s,
            computer = %s,
            social_studies = %s,
            total = %s,
            percentage = %s,
            grade = %s,
            status = %s
        WHERE student_id = %s
        """

        values = (*marks, total, percentage, grade, status, student_id)

        cursor.execute(query, values)
        connection.commit()

        print("Student marks updated successfully!")
        print("New Total:", total)
        print("New Percentage:", percentage, "%")
        print("New Grade:", grade)
        print("New Result:", status)

    except Exception as error:
        connection.rollback()
        print("Error updating student:", error)

    finally:
        cursor.close()
        connection.close()


# 5. DELETE STUDENT
def delete_student():
    print("\n--- Delete Student ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT name FROM students WHERE student_id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if student is None:
            print("Student not found.")
            return

        confirmation = input(
            f"Delete student {student[0]}? (yes/no): "
        ).strip().lower()

        if confirmation == "yes":
            cursor.execute(
                "DELETE FROM students WHERE student_id = %s",
                (student_id,)
            )

            connection.commit()
            print("Student deleted successfully!")
        else:
            print("Delete operation cancelled.")

    except Exception as error:
        connection.rollback()
        print("Error deleting student:", error)

    finally:
        cursor.close()
        connection.close()


# MAIN MENU
def main():
    while True:
        print("\n================================")
        print(" STUDENT PERFORMANCE ANALYZER")
        print("================================")
        print("1. Add Student")
        print("2. Display All Students")
        print("3. Search Student")
        print("4. Update Student Marks")
        print("5. Delete Student")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_student()

        elif choice == "2":
            display_students()

        elif choice == "3":
            search_student()

        elif choice == "4":
            update_student()

        elif choice == "5":
            delete_student()

        elif choice == "6":
            print("Thank you for using Student Performance Analyzer!")
            break

        else:
            print("Invalid choice. Please select 1 to 6.")


if __name__ == "__main__":
    main()
