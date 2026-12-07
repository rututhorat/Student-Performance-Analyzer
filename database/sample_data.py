
from config.database import create_connection


def insert_sample_students():

    students = [
        ("Aarav", "10th", 78, 85, 82, 90, 75),
        ("Priya", "10th", 88, 92, 86, 95, 89),
        ("Rahul", "10th", 45, 55, 60, 58, 50),
        ("Sneha", "10th", 92, 95, 90, 96, 94),
        ("Aditya", "10th", 65, 70, 68, 75, 72),
        ("Neha", "10th", 35, 42, 38, 50, 45),
        ("Karan", "10th", 80, 76, 84, 88, 79),
        ("Pooja", "10th", 55, 60, 52, 65, 58),
        ("Vikram", "10th", 30, 45, 40, 38, 42),
        ("Ananya", "10th", 95, 98, 93, 97, 96),
        ("Rohan", "10th", 72, 68, 75, 80, 70),
        ("Meera", "10th", 85, 88, 82, 90, 87)
    ]

    connection = create_connection()

    if connection is None:
        print("Database connection failed.")
        return

    cursor = connection.cursor()

    try:

        query = """
        INSERT INTO students
        (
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
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for student in students:

            name, class_name, *marks = student

            total = sum(marks)
            percentage = total / len(marks)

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

            status = (
                "PASS"
                if all(mark >= 35 for mark in marks)
                else "FAIL"
            )

            values = (
                name,
                class_name,
                *marks,
                total,
                percentage,
                grade,
                status
            )

            cursor.execute(query, values)

        connection.commit()

        print("Sample student records inserted successfully!")
        print("New records added:", len(students))

    except Exception as error:

        connection.rollback()
        print("Error inserting records:", error)

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    insert_sample_students()
