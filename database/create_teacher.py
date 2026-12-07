
import getpass

from config.database import create_connection
from database.authentication import hash_password


def create_teacher():

    print("\nCREATE TEACHER ACCOUNT")
    print("======================")

    username = input("Enter teacher username: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    password = getpass.getpass("Enter teacher password: ")
    confirm = getpass.getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm:
        print("Passwords do not match.")
        return

    connection = create_connection()

    if connection is None:
        print("Database connection failed.")
        return

    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'admin'"
        )

        if cursor.fetchone()[0] == 0:
            print("Create an admin account first.")
            return

        password_hash = hash_password(password)

        query = """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (username, password_hash, "teacher")
        )

        connection.commit()

        print("\nTeacher account created successfully!")
        print("Username:", username)
        print("Role: teacher")

    except Exception as error:

        connection.rollback()
        print("Unable to create teacher:", error)

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_teacher()
