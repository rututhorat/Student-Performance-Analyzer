
# ==========================================
# STUDENT PERFORMANCE ANALYZER
# Step 5: File Handling and Exception Handling
# ==========================================

import csv
from pathlib import Path

# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent
FILE_PATH = BASE_DIR / "data" / "students.csv"

students = []

subjects = (
    "English",
    "Mathematics",
    "Science",
    "Computer",
    "Social Science"
)

# CSV column names
fieldnames = [
    "student_id", "name", "class",
    "english", "mathematics", "science",
    "computer", "social_science",
    "total", "percentage", "grade", "status"
]


# 1. Create CSV file if it does not exist
def initialize_file():

    try:
        FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

        if not FILE_PATH.exists() or FILE_PATH.stat().st_size == 0:
            with open(FILE_PATH, "w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()

        print("Student database file is ready.")

    except OSError as error:
        print("File creation error:", error)


# 2. Load existing student records
def load_students():

    global students
    students = []

    try:
        with open(FILE_PATH, "r", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                student = {
                    "id": row["student_id"],
                    "name": row["name"],
                    "class": row["class"],
                    "marks": [
                        float(row["english"]),
                        float(row["mathematics"]),
                        float(row["science"]),
                        float(row["computer"]),
                        float(row["social_science"])
                    ]
                }

                students.append(student)

    except FileNotFoundError:
        initialize_file()

    except (OSError, KeyError, ValueError) as error:
        print("Error loading student records:", error)


# 3. Calculate student performance
def calculate_performance(marks):

    total = sum(marks)
    percentage = (total / 500) * 100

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

    if all(mark >= 35 for mark in marks):
        status = "PASS"
    else:
        status = "FAIL"

    return total, percentage, grade, status


# 4. Save student record to CSV
def save_student(student):

    try:
        total, percentage, grade, status = (
            calculate_performance(student["marks"])
        )

        record = {
            "student_id": student["id"],
            "name": student["name"],
            "class": student["class"],
            "english": student["marks"][0],
            "mathematics": student["marks"][1],
            "science": student["marks"][2],
            "computer": student["marks"][3],
            "social_science": student["marks"][4],
            "total": total,
            "percentage": round(percentage, 2),
            "grade": grade,
            "status": status
        }

        with open(FILE_PATH, "a", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writerow(record)

        return True

    except OSError as error:
        print("Error saving student:", error)
        return False


# 5. Add student
def add_student():

    print("\n--- Add Student ---")

    student_id = input("Enter Student ID: ").strip()

    if not student_id:
        print("Student ID cannot be empty.")
        return

    if any(s["id"] == student_id for s in students):
        print("Student ID already exists.")
        return

    name = input("Enter Student Name: ").strip()
    student_class = input("Enter Class: ").strip()

    if not name or not student_class:
        print("Name and class cannot be empty.")
        return

    marks = []

    for subject in subjects:

        while True:
            try:
                mark = float(input(f"Enter {subject} marks: "))

                if 0 <= mark <= 100:
                    marks.append(mark)
                    break

                print("Marks must be between 0 and 100.")

            except ValueError:
                print("Invalid input! Enter numeric marks.")

    student = {
        "id": student_id,
        "name": name,
        "class": student_class,
        "marks": marks
    }

    if save_student(student):
        students.append(student)
        print("\nStudent saved successfully!")


# 6. Display students
def display_students():

    if not students:
        print("\nNo student records found.")
        return

    print("\n--- All Student Records ---")

    for student in students:

        total, percentage, grade, status = (
            calculate_performance(student["marks"])
        )

        print("\nStudent ID:", student["id"])
        print("Name:", student["name"])
        print("Class:", student["class"])
        print("Marks:", student["marks"])
        print("Total:", total, "/ 500")
        print("Percentage:", round(percentage, 2), "%")
        print("Grade:", grade)
        print("Result:", status)


# 7. Search student
def search_student():

    search_id = input("\nEnter Student ID: ").strip()

    for student in students:

        if student["id"] == search_id:

            print("\nStudent Found!")
            print("Name:", student["name"])
            print("Class:", student["class"])
            print("Marks:", student["marks"])
            return

    print("Student not found.")


# 8. Main menu
def main():

    initialize_file()
    load_students()

    while True:

        print("\n==============================")
        print(" STUDENT PERFORMANCE ANALYZER")
        print("==============================")

        print("1. Add Student")
        print("2. Display Students")
        print("3. Search Student")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_student()

        elif choice == "2":
            display_students()

        elif choice == "3":
            search_student()

        elif choice == "4":
            print("Thank you for using Student Performance Analyzer!")
            break

        else:
            print("Invalid choice. Try again.")


# Program execution
if __name__ == "__main__":
    main()
