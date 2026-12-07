
import hashlib
import secrets
import getpass

from config.database import create_connection


ITERATIONS = 600000


def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2_sha256${ITERATIONS}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def create_admin():

    print("\nCREATE ADMIN ACCOUNT")
    print("====================")

    username = input("Enter admin username: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    password = getpass.getpass("Enter admin password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    password_hash = hash_password(password)

    connection = create_connection()

    if connection is None:
        print("Database connection failed.")
        return

    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'admin'"
        )

        admin_count = cursor.fetchone()[0]

        if admin_count > 0:
            print("An admin account already exists.")
            return

        query = """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (username, password_hash, "admin")
        )

        connection.commit()

        print("\nAdmin account created successfully!")
        print("Username:", username)
        print("Role: admin")

    except Exception as error:

        connection.rollback()
        print("Unable to create admin account:", error)

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_admin()
